from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from backend.core.database import get_db
from backend.schemas.policy import (
    PolicyCreate,
    PolicyResponse,
    PolicyVersionResponse,
    ChunkResponse,
    UploadPolicyRequest
)
from backend.models.policy import Policy, PolicyVersion, Chunk, Job
from backend.ingestion.pdf_processor import PDFProcessor
from backend.ingestion.chunker import TextChunker
from backend.ingestion.embedder import EmbeddingGenerator
from datetime import datetime, date
import os
import uuid
from typing import List

router = APIRouter()


@router.post("/upload_policy")
async def upload_policy(
    file: UploadFile = File(...),
    policy_name: str = None,
    description: str = None,
    version: str = "1.0",
    valid_from: str = None,
    valid_to: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a policy PDF and process it:
    1. Extract text, images, tables
    2. Chunk content
    3. Generate embeddings
    4. Store in database
    """
    try:
        # Create job
        job = Job(
            job_type="policy_ingestion",
            status="running",
            total_steps=5,
            current_step="Uploading file"
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        
        # Save uploaded file
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, f"{uuid.uuid4()}_{file.filename}")
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        job.progress = 1
        job.current_step = "Processing PDF"
        await db.commit()
        
        # Process PDF
        processor = PDFProcessor()
        pdf_content = await processor.process_pdf(file_path)
        
        job.progress = 2
        job.current_step = "Chunking content"
        await db.commit()
        
        # Chunk content
        chunker = TextChunker()
        chunks = chunker.chunk_multimodal_content(pdf_content)
        
        job.progress = 3
        job.current_step = "Generating embeddings"
        await db.commit()
        
        # Generate embeddings
        embedder = EmbeddingGenerator()
        chunk_texts = [c["content"] for c in chunks]
        embeddings = await embedder.generate_embeddings_batch(chunk_texts)
        
        job.progress = 4
        job.current_step = "Storing in database"
        await db.commit()
        
        # Create or get policy
        policy = Policy(
            name=policy_name or file.filename,
            description=description
        )
        db.add(policy)
        await db.commit()
        await db.refresh(policy)
        
        # Create policy version
        valid_from_date = datetime.strptime(valid_from, "%Y-%m-%d").date() if valid_from else date.today()
        valid_to_date = datetime.strptime(valid_to, "%Y-%m-%d").date() if valid_to else None
        
        policy_version = PolicyVersion(
            policy_id=policy.id,
            version=version,
            valid_from=valid_from_date,
            valid_to=valid_to_date,
            raw_text=processor.extract_text_only(file_path),
            file_path=file_path,
            has_images=1 if pdf_content["metadata"]["has_images"] else 0,
            has_tables=1 if pdf_content["metadata"]["has_tables"] else 0
        )
        db.add(policy_version)
        await db.commit()
        await db.refresh(policy_version)
        
        # Store chunks
        for idx, (chunk_data, embedding) in enumerate(zip(chunks, embeddings)):
            chunk = Chunk(
                policy_version_id=policy_version.id,
                chunk_index=idx,
                content=chunk_data["content"],
                embedding=embedding,
                chunk_type=chunk_data.get("type", "text"),
                page_number=chunk_data.get("metadata", {}).get("page"),
                metadata=chunk_data.get("metadata")
            )
            db.add(chunk)
        
        await db.commit()
        
        # Complete job
        job.status = "completed"
        job.progress = 5
        job.current_step = "Completed"
        job.completed_at = datetime.now()
        job.policy_id = policy.id
        job.policy_version_id = policy_version.id
        await db.commit()
        
        return {
            "message": "Policy uploaded successfully",
            "policy_id": policy.id,
            "policy_version_id": policy_version.id,
            "job_id": job.id,
            "chunks_created": len(chunks)
        }
        
    except Exception as e:
        if 'job' in locals():
            job.status = "failed"
            job.error_message = str(e)
            await db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/policies", response_model=List[PolicyResponse])
async def get_policies(db: AsyncSession = Depends(get_db)):
    """Get all policies"""
    result = await db.execute(select(Policy))
    policies = result.scalars().all()
    return policies


@router.get("/policies/{policy_id}", response_model=PolicyResponse)
async def get_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific policy"""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.get("/policy_versions/{policy_id}", response_model=List[PolicyVersionResponse])
async def get_policy_versions(policy_id: int, db: AsyncSession = Depends(get_db)):
    """Get all versions of a policy"""
    result = await db.execute(
        select(PolicyVersion)
        .where(PolicyVersion.policy_id == policy_id)
        .order_by(PolicyVersion.valid_from.desc())
    )
    versions = result.scalars().all()
    return versions


@router.get("/chunks/{policy_version_id}", response_model=List[ChunkResponse])
async def get_chunks(policy_version_id: int, limit: int = 10, db: AsyncSession = Depends(get_db)):
    """Get chunks for a policy version"""
    result = await db.execute(
        select(Chunk)
        .where(Chunk.policy_version_id == policy_version_id)
        .order_by(Chunk.chunk_index)
        .limit(limit)
    )
    chunks = result.scalars().all()
    return chunks
