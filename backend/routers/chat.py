from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.database import get_db
from backend.schemas.policy import ChatRequest, ChatResponse, Citation
from backend.retrieval.query_classifier import QueryClassifier
from backend.retrieval.vector_retriever import VectorRetriever
from backend.retrieval.prompt_builder import PromptBuilder
from backend.services.llm_client import LLMClient
from backend.decision_engine.validator import DecisionEngine
from backend.services.analytics_service import AnalyticsService
from backend.models.policy import Conversation, ConversationMessage
from sqlalchemy import select
import uuid
import time
from datetime import date as date_type

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Main chat endpoint implementing full RAG pipeline:
    1. Query classification
    2. Vector retrieval with temporal filtering
    3. Re-ranking (simplified)
    4. Prompt building
    5. LLM generation
    6. Decision engine validation
    7. Analytics logging
    """
    start_time = time.time()
    
    try:
        # Initialize components
        classifier = QueryClassifier()
        retriever = VectorRetriever()
        prompt_builder = PromptBuilder()
        llm_client = LLMClient()
        decision_engine = DecisionEngine()
        analytics = AnalyticsService()
        
        # Step 1: Classify query
        query_type = classifier.classify(request.query)
        strategy = classifier.get_search_strategy(query_type)
        
        # Step 2: Get or create conversation
        session_id = request.session_id or str(uuid.uuid4())
        conversation = await get_db.execute(
            select(Conversation).where(Conversation.session_id == session_id)
        )
        conversation = conversation.scalar_one_or_none()
        
        conversation_history = []
        if conversation:
            messages_result = await db.execute(
                select(ConversationMessage)
                .where(ConversationMessage.conversation_id == conversation.id)
                .order_by(ConversationMessage.created_at.desc())
                .limit(5)
            )
            messages = messages_result.scalars().all()
            conversation_history = [
                {"role": msg.role, "content": msg.content}
                for msg in reversed(messages)
            ]
        else:
            conversation = Conversation(
                session_id=session_id,
                title=request.query[:100]
            )
            db.add(conversation)
            await db.commit()
            await db.refresh(conversation)
        
        # Step 3: Vector retrieval with temporal filtering
        temporal_date = request.temporal_date or date_type.today()
        
        if strategy.get("temporal_filter") == "all_versions":
            retrieved_chunks = await retriever.retrieve_all_versions(
                request.query,
                db,
                top_k=strategy["top_k"],
                policy_ids=request.context_policy_ids
            )
        else:
            retrieved_chunks = await retriever.retrieve(
                request.query,
                db,
                top_k=strategy["top_k"],
                temporal_date=temporal_date,
                policy_ids=request.context_policy_ids
            )
        
        if not retrieved_chunks:
            raise HTTPException(
                status_code=404,
                detail="No relevant policy information found for your query"
            )
        
        # Step 4: Build prompt
        mode = request.mode or "standard"
        prompt, citations_data = prompt_builder.build_prompt(
            request.query,
            retrieved_chunks,
            query_type=query_type,
            mode=mode,
            conversation_history=conversation_history
        )
        
        # Step 5: Generate LLM response
        llm_response = await llm_client.generate(prompt)
        
        # Step 6: Validate with decision engine
        is_valid, errors, final_response = decision_engine.validate(
            llm_response,
            citations_data,
            query_type
        )
        
        conflicts = decision_engine.detect_policy_conflicts(citations_data)
        
        # Step 7: Save conversation
        user_message = ConversationMessage(
            conversation_id=conversation.id,
            role="user",
            content=request.query,
            query_type=query_type
        )
        assistant_message = ConversationMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=final_response,
            query_type=query_type,
            citations=citations_data,
            retrieval_debug={
                "is_valid": is_valid,
                "validation_errors": errors,
                "conflicts": conflicts,
                "num_chunks_retrieved": len(retrieved_chunks)
            }
        )
        db.add(user_message)
        db.add(assistant_message)
        await db.commit()
        
        # Step 8: Log analytics
        response_time = time.time() - start_time
        policy_ids = list(set([chunk[2].id for chunk in retrieved_chunks]))
        chunk_ids = [chunk[0].id for chunk in retrieved_chunks]
        
        await analytics.log_query_event(
            db=db,
            query=request.query,
            query_type=query_type,
            session_id=session_id,
            policy_ids=policy_ids,
            chunk_ids=chunk_ids,
            response_time=response_time,
            success=is_valid
        )
        
        # Build response
        citations = [
            Citation(
                chunk_id=c["chunk_id"],
                content=c["content"][:200],
                policy_name=c["policy_name"],
                policy_version=c["policy_version"],
                effective_date=c["effective_date"],
                page_number=c.get("page_number"),
                similarity_score=c["similarity_score"],
                chunk_type=c.get("chunk_type", "text")
            )
            for c in citations_data
        ]
        
        return ChatResponse(
            answer=final_response,
            citations=citations,
            query_type=query_type,
            session_id=session_id,
            retrieval_debug={
                "is_valid": is_valid,
                "validation_errors": errors,
                "conflicts": conflicts,
                "num_chunks": len(retrieved_chunks),
                "response_time": round(response_time, 3),
                "temporal_date": temporal_date.isoformat()
            },
            conversation_context={
                "history_length": len(conversation_history),
                "mode": mode
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
