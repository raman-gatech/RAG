from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.database import get_db
from backend.schemas.policy import AnalyticsResponse
from backend.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db)
):
    """Get analytics summary for the specified time period"""
    analytics = AnalyticsService()
    summary = await analytics.get_analytics_summary(db, days=days)
    return summary


@router.get("/analytics/heatmap")
async def get_query_heatmap(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db)
):
    """Get query heatmap data"""
    analytics = AnalyticsService()
    heatmap = await analytics.get_query_heatmap(db, days=days)
    return {"heatmap": heatmap}
