"""Bill-of-materials upload and comparison endpoints."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..models import AsyncJob, Bom, BomLine as BomLineModel, Comparison
from ..schemas import BomLine, BomUploadResponse, CompareResult, JobStatus
from ..services.matching import parse_bom_csv
from ..services.pricing import build_compare_result, compare_offers
from ..vendors import get_vendor_registry

router = APIRouter(prefix="/bom", tags=["bom"])


@router.post("/upload", response_model=BomUploadResponse)
async def upload_bom(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
) -> BomUploadResponse:
    """Persist a BOM upload and return parsed lines."""

    lines = await parse_bom_csv(file)
    if not lines:
        raise HTTPException(status_code=400, detail="BOM file contained no valid rows")

    bom = Bom(filename=file.filename or "uploaded.csv", original_name=file.filename)
    session.add(bom)
    await session.flush()

    for line in lines:
        session.add(
            BomLineModel(
                bom_id=bom.id,
                line_no=line.line_no,
                mpn=line.mpn,
                quantity=line.quantity,
                reference=line.reference,
            )
        )

    return BomUploadResponse(bom_id=bom.id, lines=lines)


@router.get("/{bom_id}/compare", response_model=CompareResult)
async def compare_bom(
    bom_id: UUID, session: AsyncSession = Depends(get_session)
) -> CompareResult:
    """Run vendor comparison for each line in a stored BOM."""

    result = await session.execute(
        select(BomLineModel.mpn, BomLineModel.quantity).where(BomLineModel.bom_id == bom_id)
    )
    rows = result.all()
    if not rows:
        raise HTTPException(status_code=404, detail="BOM not found or has no lines")

    compare_rows = []
    registry = get_vendor_registry()
    for mpn, quantity in rows:
        offers = await registry.fanout_offer(mpn, quantity)
        compare_rows.append(compare_offers(mpn, quantity, offers))

    comparison = Comparison(
        bom_id=bom_id,
        summary={"rows": [row.model_dump(by_alias=True) for row in compare_rows]},
    )
    session.add(comparison)

    return build_compare_result(compare_rows)


@router.post("/{bom_id}/refresh", response_model=JobStatus)
async def queue_bom_refresh(
    bom_id: UUID, session: AsyncSession = Depends(get_session)
) -> JobStatus:
    """Enqueue a background refresh of vendor pricing for the given BOM."""

    job = AsyncJob(status="queued", detail=f"Refresh BOM {bom_id}")
    session.add(job)
    await session.flush()

    from ...tasks import refresh_bom as refresh_bom_task

    refresh_bom_task.delay(str(bom_id), job_id=str(job.id))
    return JobStatus(job_id=job.id, status=job.status, detail=job.detail)
