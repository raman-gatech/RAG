from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from backend.core.database import get_db
from backend.schemas.policy import JobResponse
from backend.models.policy import Job
from typing import List

router = APIRouter()


@router.get("/jobs", response_model=List[JobResponse])
async def get_jobs(
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Get recent jobs"""
    result = await db.execute(
        select(Job)
        .order_by(desc(Job.created_at))
        .limit(limit)
    )
    jobs = result.scalars().all()
    return jobs


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific job"""
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Job not found")
    return job
