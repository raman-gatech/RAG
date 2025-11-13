"""
Quick script to ingest the sample travel policy for testing
"""
import asyncio
import os
from datetime import date
from backend.core.database import AsyncSessionLocal
from backend.models.policy import Policy, PolicyVersion, Chunk, Job
from backend.ingestion.chunker import TextChunker
from backend.ingestion.embedder import EmbeddingGenerator

async def ingest_sample():
    # Read the sample policy
    with open("uploads/sample_travel_policy.txt", "r") as f:
        content = f.read()
    
    async with AsyncSessionLocal() as db:
        # Create policy
        policy = Policy(
            name="Travel and Expense Policy",
            description="Company policy for business travel and expense reimbursement"
        )
        db.add(policy)
        await db.commit()
        await db.refresh(policy)
        print(f"Created policy: {policy.name} (ID: {policy.id})")
        
        # Create policy version
        version = PolicyVersion(
            policy_id=policy.id,
            version="1.0",
            valid_from=date(2024, 1, 1),
            raw_text=content,
            has_images=False,
            has_tables=False,
            meta_data={"source": "sample", "format": "text"}
        )
        db.add(version)
        await db.commit()
        await db.refresh(version)
        print(f"Created policy version: {version.version} (ID: {version.id})")
        
        # Create job
        job = Job(
            job_type="ingest_policy",
            status="in_progress",
            policy_id=policy.id,
            policy_version_id=version.id,
            total_steps=3,
            current_step="Chunking text"
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        
        # Chunk the text
        chunker = TextChunker()
        chunks_data = chunker.chunk_text(content)
        print(f"Created {len(chunks_data)} chunks")
        
        # Update job
        job.current_step = "Generating embeddings"
        job.progress = 33
        await db.commit()
        
        # Generate embeddings
        embedder = EmbeddingGenerator()
        chunk_texts = [c["content"] for c in chunks_data]
        embeddings = await embedder.generate_embeddings_batch(chunk_texts)
        print(f"Generated {len(embeddings)} embeddings")
        
        # Update job
        job.current_step = "Storing in database"
        job.progress = 66
        await db.commit()
        
        # Store chunks with embeddings
        for idx, (chunk_data, embedding) in enumerate(zip(chunks_data, embeddings)):
            chunk = Chunk(
                policy_version_id=version.id,
                chunk_index=idx,
                content=chunk_data["content"],
                embedding=embedding,
                chunk_type="text",
                meta_data=chunk_data.get("metadata", {})
            )
            db.add(chunk)
        
        await db.commit()
        print(f"Stored all chunks in database")
        
        # Complete job
        job.status = "completed"
        job.progress = 100
        job.current_step = "Completed"
        await db.commit()
        
        print("\n✅ Sample policy ingested successfully!")
        print(f"   Policy ID: {policy.id}")
        print(f"   Version ID: {version.id}")
        print(f"   Chunks: {len(chunks_data)}")
        print("\nYou can now ask questions like:")
        print("  - What is the hotel rate limit?")
        print("  - How much can I spend on meals?")
        print("  - What is the mileage reimbursement rate?")

if __name__ == "__main__":
    asyncio.run(ingest_sample())
