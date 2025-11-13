from sqlalchemy import select, and_, or_, text
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from typing import List, Optional, Tuple
from backend.models.policy import Chunk, PolicyVersion, Policy
from backend.ingestion.embedder import EmbeddingGenerator


class VectorRetriever:
    """Retrieve relevant chunks using vector similarity search"""
    
    def __init__(self):
        self.embedder = EmbeddingGenerator()
    
    async def retrieve(
        self,
        query: str,
        db: AsyncSession,
        top_k: int = 10,
        temporal_date: Optional[date] = None,
        policy_ids: Optional[List[int]] = None
    ) -> List[Tuple[Chunk, PolicyVersion, Policy, float]]:
        """
        Retrieve relevant chunks using vector similarity
        Returns list of (chunk, policy_version, policy, similarity_score) tuples
        """
        # Generate query embedding
        query_embedding = await self.embedder.generate_embedding(query)
        
        # Build base query
        stmt = (
            select(
                Chunk,
                PolicyVersion,
                Policy,
                Chunk.embedding.cosine_distance(query_embedding).label("distance")
            )
            .join(PolicyVersion, Chunk.policy_version_id == PolicyVersion.id)
            .join(Policy, PolicyVersion.policy_id == Policy.id)
        )
        
        # Apply temporal filter
        if temporal_date:
            stmt = stmt.where(
                and_(
                    PolicyVersion.valid_from <= temporal_date,
                    or_(
                        PolicyVersion.valid_to >= temporal_date,
                        PolicyVersion.valid_to.is_(None)
                    )
                )
            )
        else:
            # Default: only get current (non-superseded) policies
            stmt = stmt.where(
                or_(
                    PolicyVersion.valid_to.is_(None),
                    PolicyVersion.valid_to >= date.today()
                )
            )
        
        # Filter by specific policies if requested
        if policy_ids:
            stmt = stmt.where(Policy.id.in_(policy_ids))
        
        # Order by similarity and limit
        stmt = stmt.order_by(text("distance")).limit(top_k)
        
        result = await db.execute(stmt)
        rows = result.all()
        
        # Convert distance to similarity score (1 - distance)
        return [
            (chunk, policy_version, policy, 1 - distance)
            for chunk, policy_version, policy, distance in rows
        ]
    
    async def retrieve_all_versions(
        self,
        query: str,
        db: AsyncSession,
        top_k: int = 20,
        policy_ids: Optional[List[int]] = None
    ) -> List[Tuple[Chunk, PolicyVersion, Policy, float]]:
        """
        Retrieve chunks from ALL policy versions (for comparative analysis)
        """
        query_embedding = await self.embedder.generate_embedding(query)
        
        stmt = (
            select(
                Chunk,
                PolicyVersion,
                Policy,
                Chunk.embedding.cosine_distance(query_embedding).label("distance")
            )
            .join(PolicyVersion, Chunk.policy_version_id == PolicyVersion.id)
            .join(Policy, PolicyVersion.policy_id == Policy.id)
        )
        
        if policy_ids:
            stmt = stmt.where(Policy.id.in_(policy_ids))
        
        stmt = stmt.order_by(text("distance")).limit(top_k)
        
        result = await db.execute(stmt)
        rows = result.all()
        
        return [
            (chunk, policy_version, policy, 1 - distance)
            for chunk, policy_version, policy, distance in rows
        ]
