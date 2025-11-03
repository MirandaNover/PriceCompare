"""Async job status endpoints."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..models import AsyncJob
from ..schemas import JobStatus

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("/", response_model=List[JobStatus])
async def list_jobs(session: AsyncSession = Depends(get_session)) -> List[JobStatus]:
    """Return recently created async jobs, ordered by recency."""

    result = await session.execute(select(AsyncJob).order_by(AsyncJob.created_at.desc()).limit(50))
    jobs = result.scalars().all()
    return [
        JobStatus(job_id=job.id, status=job.status, detail=job.detail, result=job.result) for job in jobs
    ]


@router.get("/{job_id}", response_model=JobStatus)
async def job_status(job_id: UUID, session: AsyncSession = Depends(get_session)) -> JobStatus:
    """Return the current status for an async job."""

    result = await session.execute(select(AsyncJob).where(AsyncJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatus(
        job_id=job.id,
        status=job.status,
        detail=job.detail,
        result=job.result,
    )
