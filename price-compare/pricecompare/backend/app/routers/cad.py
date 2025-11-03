"""CAD quoting endpoints."""

from __future__ import annotations

from pathlib import Path
from typing import List
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..db import get_session
from ..models import CadJob
from ..schemas import CadJobRead, CadJobUploadResponse
from ..vendors import list_cad_vendors

router = APIRouter(prefix="/cad", tags=["cad"])

ALLOWED_EXTENSIONS = {".step", ".stp", ".stl", ".iges", ".igs", ".obj", ".zip"}


class CadQuoteRequest(BaseModel):
    job_id: UUID


def _validate_extension(filename: str) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file extension: {ext}")


def _ensure_size_limit(size: int) -> None:
    max_bytes = settings.cad_max_file_size_mb * 1024 * 1024
    if size > max_bytes:
        raise HTTPException(status_code=400, detail="File exceeds maximum allowed size")


@router.get("/vendors")
async def list_vendors() -> List[dict]:
    """Return CAD-capable vendors and supported metadata."""

    return [
        {
            "name": vendor.name,
            "supportsCad": vendor.supports_cad,
            "materials": ["Aluminum", "Steel", "ABS"],
            "processes": ["CNC", "Sheet Metal", "3D Printing"],
        }
        for vendor in list_cad_vendors()
    ]


@router.post("/upload", response_model=CadJobUploadResponse)
async def upload_cad_file(
    file: UploadFile = File(...),
    vendor: str = Form(...),
    material: str = Form(...),
    process: str = Form(...),
    quantity: int = Form(..., ge=1),
    session: AsyncSession = Depends(get_session),
) -> CadJobUploadResponse:
    """Store CAD file to disk, create job record, and enqueue quote request."""

    _validate_extension(file.filename)
    file_bytes = await file.read()
    _ensure_size_limit(len(file_bytes))

    vendor_names = {v.name for v in list_cad_vendors()}
    if vendor not in vendor_names:
        raise HTTPException(status_code=400, detail=f"Vendor '{vendor}' is not supported")

    dest_name = f"{uuid4()}_{Path(file.filename).name}"
    dest_path = settings.cad_storage_path / dest_name
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    with dest_path.open("wb") as buffer:
        buffer.write(file_bytes)

    job = CadJob(
        filename=str(dest_path),
        vendor=vendor,
        material=material,
        process=process,
        quantity=quantity,
        status="pending",
    )
    session.add(job)
    await session.flush()

    _queue_quote(job.id)

    return CadJobUploadResponse(job_id=job.id, status=job.status)


@router.post("/quote", response_model=CadJobUploadResponse)
async def enqueue_quote_from_body(
    payload: CadQuoteRequest, session: AsyncSession = Depends(get_session)
) -> CadJobUploadResponse:
    """Re-enqueue quote collection via JSON payload."""

    return await enqueue_quote(payload.job_id, session)


@router.post("/quote/{job_id}", response_model=CadJobUploadResponse)
async def enqueue_quote(job_id: UUID, session: AsyncSession = Depends(get_session)) -> CadJobUploadResponse:
    """Re-enqueue quote collection for an existing job."""

    result = await session.execute(select(CadJob).where(CadJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="CAD job not found")

    _queue_quote(job.id)
    return CadJobUploadResponse(job_id=job.id, status=job.status)


@router.get("/{job_id}", response_model=CadJobRead)
async def get_cad_job(job_id: UUID, session: AsyncSession = Depends(get_session)) -> CadJobRead:
    """Return the current status and quote summary for a CAD job."""

    result = await session.execute(select(CadJob).where(CadJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="CAD job not found")
    return _serialize_job(job)


def _serialize_job(job: CadJob) -> CadJobRead:
    """Normalize SQLAlchemy model to Pydantic output."""

    return CadJobRead(
        id=job.id,
        filename=Path(job.filename).name,
        vendor=job.vendor,
        material=job.material,
        process=job.process,
        quantity=job.quantity,
        status=job.status,
        quote_id=job.quote_id,
        quote_url=job.quote_url,
        total_price=float(job.total_price) if job.total_price is not None else None,
        currency=job.currency,
        lead_time_days=job.lead_time_days,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def _queue_quote(job_id: UUID) -> None:
    """Push a CAD quote job to Celery."""

    from ...tasks import request_quote

    request_quote.delay(str(job_id))
