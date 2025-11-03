"""Celery task definitions."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy import select

from .app.db import async_session_factory
from .app.models import AgentEvent, AsyncJob, BomLine, CadJob, Comparison
from .app.services.pricing import compare_offers
from .app.vendors import get_vendor_registry
from .celery_app import celery_app


async def _record_agent_event(session, event_type: str, payload: Dict[str, Any]) -> None:
    session.add(AgentEvent(type=event_type, payload=payload))


async def _update_async_job(
    session, job_id: Optional[UUID], *, status: str, detail: Optional[str] = None, result=None
) -> None:
    if job_id is None:
        return
    job = await session.get(AsyncJob, job_id)
    if job is None:
        return
    job.status = status
    if detail:
        job.detail = detail
    if result is not None:
        job.result = result


@celery_app.task(name="bom.refresh_comparison")
def refresh_bom(bom_id: str, job_id: Optional[str] = None) -> None:
    """Celery task that recalculates BOM comparisons."""

    asyncio.run(_refresh_bom_async(UUID(bom_id), UUID(job_id) if job_id else None))


async def _refresh_bom_async(bom_id: UUID, job_id: Optional[UUID]) -> None:
    async with async_session_factory() as session:
        result = await session.execute(
            select(BomLine.mpn, BomLine.quantity).where(BomLine.bom_id == bom_id)
        )
        rows = result.all()
        if not rows:
            await _update_async_job(session, job_id, status="failed", detail="No BOM lines found")
            await session.commit()
            return
        await _update_async_job(session, job_id, status="running")
        registry = get_vendor_registry()
        compare_rows = []
        for mpn, quantity in rows:
            offers = await registry.fanout_offer(mpn, quantity)
            compare_rows.append(compare_offers(mpn, quantity, offers))

        comparison = Comparison(
            bom_id=bom_id,
            summary={"rows": [row.model_dump(by_alias=True) for row in compare_rows]},
        )
        session.add(comparison)
        await _record_agent_event(
            session,
            "bom_refreshed",
            {"bom_id": str(bom_id), "rows": len(compare_rows)},
        )
        await _update_async_job(
            session,
            job_id,
            status="completed",
            result={"rows": len(compare_rows)},
        )
        await session.commit()


@celery_app.task(name="cad.request_quote")
def request_quote(job_id: str, async_job_id: Optional[str] = None) -> None:
    """Celery task that submits CAD jobs to vendor adapters."""

    asyncio.run(
        _request_quote_async(UUID(job_id), UUID(async_job_id) if async_job_id else None)
    )


async def _request_quote_async(job_id: UUID, async_job_id: Optional[UUID]) -> None:
    async with async_session_factory() as session:
        result = await session.execute(select(CadJob).where(CadJob.id == job_id))
        job = result.scalar_one_or_none()
        if job is None:
            return
        await _update_async_job(session, async_job_id, status="running")

        registry = get_vendor_registry()
        adapter = registry.get(job.vendor)
        try:
            response = await adapter.quote(job.filename, job.material, job.process, job.quantity)
        except Exception as exc:  # noqa: BLE001
            job.status = "failed"
            job.last_error = str(exc)
            await _record_agent_event(
                session,
                "quote_failed",
                {"job_id": str(job.id), "vendor": job.vendor, "error": str(exc)},
            )
            await _update_async_job(
                session,
                async_job_id,
                status="failed",
                detail=str(exc),
            )
        else:
            job.status = "ready"
            job.quote_id = response.get("quote_id")
            job.quote_url = response.get("quote_url")
            job.total_price = response.get("total_price")
            job.currency = response.get("currency")
            job.lead_time_days = response.get("lead_time_days")
            job.delete_after = datetime.utcnow() + timedelta(days=2)
            await _record_agent_event(
                session,
                "quote_ready",
                {
                    "job_id": str(job.id),
                    "vendor": job.vendor,
                    "total_price": job.total_price,
                    "lead_time_days": job.lead_time_days,
                },
            )
            await _update_async_job(
                session,
                async_job_id,
                status="completed",
                result={
                    "quote_id": job.quote_id,
                    "total_price": job.total_price,
                },
            )
        await session.commit()


@celery_app.task(name="maintenance.cleanup_cad_storage")
def cleanup_cad_storage() -> None:
    """Periodic cleanup task to remove expired CAD files."""

    asyncio.run(_cleanup_storage())


async def _cleanup_storage() -> None:
    async with async_session_factory() as session:
        result = await session.execute(
            select(CadJob).where(
                CadJob.delete_after.is_not(None), CadJob.delete_after < datetime.utcnow()
            )
        )
        jobs = result.scalars().all()
        for job in jobs:
            try:
                Path(job.filename).unlink(missing_ok=True)  # type: ignore[arg-type]
            except Exception as exc:  # noqa: BLE001
                await _record_agent_event(
                    session,
                    "cleanup_error",
                    {"job_id": str(job.id), "error": str(exc)},
                )
            else:
                job.status = "archived"
        await session.commit()
