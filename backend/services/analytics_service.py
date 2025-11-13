from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from datetime import datetime, timedelta, date
from typing import Dict, Any, List
from backend.models.policy import AnalyticsEvent, Policy, Chunk
import json


class AnalyticsService:
    """Track and analyze usage patterns for the compliance system"""
    
    async def log_query_event(
        self,
        db: AsyncSession,
        query: str,
        query_type: str,
        session_id: str,
        policy_ids: List[int],
        chunk_ids: List[int],
        response_time: float,
        success: bool = True,
        error_message: str = None
    ):
        """Log a query event for analytics"""
        event = AnalyticsEvent(
            event_type="query",
            session_id=session_id,
            query=query,
            query_type=query_type,
            policy_ids=json.dumps(policy_ids) if policy_ids else None,
            chunk_ids=json.dumps(chunk_ids) if chunk_ids else None,
            response_time=response_time,
            success=1 if success else 0,
            error_message=error_message
        )
        db.add(event)
        await db.commit()
    
    async def get_analytics_summary(
        self,
        db: AsyncSession,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get comprehensive analytics summary"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Total queries
        total_result = await db.execute(
            select(func.count(AnalyticsEvent.id))
            .where(
                and_(
                    AnalyticsEvent.event_type == "query",
                    AnalyticsEvent.created_at >= cutoff_date
                )
            )
        )
        total_queries = total_result.scalar() or 0
        
        # Query types distribution
        query_types_result = await db.execute(
            select(
                AnalyticsEvent.query_type,
                func.count(AnalyticsEvent.id).label("count")
            )
            .where(
                and_(
                    AnalyticsEvent.event_type == "query",
                    AnalyticsEvent.created_at >= cutoff_date
                )
            )
            .group_by(AnalyticsEvent.query_type)
        )
        query_types = {row.query_type: row.count for row in query_types_result.all()}
        
        # Average response time
        avg_time_result = await db.execute(
            select(func.avg(AnalyticsEvent.response_time))
            .where(
                and_(
                    AnalyticsEvent.event_type == "query",
                    AnalyticsEvent.created_at >= cutoff_date
                )
            )
        )
        avg_response_time = avg_time_result.scalar() or 0.0
        
        # Success rate
        success_result = await db.execute(
            select(func.avg(AnalyticsEvent.success))
            .where(
                and_(
                    AnalyticsEvent.event_type == "query",
                    AnalyticsEvent.created_at >= cutoff_date
                )
            )
        )
        success_rate = success_result.scalar() or 0.0
        
        # Top policies
        top_policies = await self._get_top_policies(db, cutoff_date)
        
        # Temporal patterns (queries by day)
        temporal_patterns = await self._get_temporal_patterns(db, cutoff_date)
        
        return {
            "total_queries": total_queries,
            "query_types": query_types,
            "average_response_time": round(avg_response_time, 3),
            "success_rate": round(success_rate * 100, 2),
            "top_policies": top_policies,
            "temporal_patterns": temporal_patterns
        }
    
    async def _get_top_policies(
        self,
        db: AsyncSession,
        cutoff_date: datetime,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get most frequently queried policies"""
        result = await db.execute(
            select(
                Policy.id,
                Policy.name,
                func.count(AnalyticsEvent.id).label("query_count")
            )
            .join(
                AnalyticsEvent,
                func.json_array_length(AnalyticsEvent.policy_ids) > 0,
                isouter=True
            )
            .where(AnalyticsEvent.created_at >= cutoff_date)
            .group_by(Policy.id, Policy.name)
            .order_by(desc("query_count"))
            .limit(limit)
        )
        
        return [
            {
                "policy_id": row.id,
                "policy_name": row.name,
                "query_count": row.query_count
            }
            for row in result.all()
        ]
    
    async def _get_temporal_patterns(
        self,
        db: AsyncSession,
        cutoff_date: datetime
    ) -> List[Dict[str, Any]]:
        """Get query patterns over time"""
        result = await db.execute(
            select(
                func.date(AnalyticsEvent.created_at).label("date"),
                func.count(AnalyticsEvent.id).label("count")
            )
            .where(
                and_(
                    AnalyticsEvent.event_type == "query",
                    AnalyticsEvent.created_at >= cutoff_date
                )
            )
            .group_by(func.date(AnalyticsEvent.created_at))
            .order_by("date")
        )
        
        return [
            {
                "date": row.date.isoformat() if isinstance(row.date, date) else str(row.date),
                "count": row.count
            }
            for row in result.all()
        ]
    
    async def get_query_heatmap(
        self,
        db: AsyncSession,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """Generate heatmap data showing most queried topics/chunks"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # This would ideally analyze which chunks are retrieved most often
        result = await db.execute(
            select(
                AnalyticsEvent.query,
                func.count(AnalyticsEvent.id).label("frequency")
            )
            .where(
                and_(
                    AnalyticsEvent.event_type == "query",
                    AnalyticsEvent.created_at >= cutoff_date
                )
            )
            .group_by(AnalyticsEvent.query)
            .order_by(desc("frequency"))
            .limit(20)
        )
        
        return [
            {
                "query": row.query,
                "frequency": row.frequency
            }
            for row in result.all()
        ]
