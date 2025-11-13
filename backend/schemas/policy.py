from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional


class PolicyCreate(BaseModel):
    name: str
    description: Optional[str] = None


class PolicyResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PolicyVersionCreate(BaseModel):
    policy_id: int
    version: str
    valid_from: date
    valid_to: Optional[date] = None
    raw_text: Optional[str] = None


class PolicyVersionResponse(BaseModel):
    id: int
    policy_id: int
    version: str
    valid_from: date
    valid_to: Optional[date]
    has_images: int
    has_tables: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChunkResponse(BaseModel):
    id: int
    policy_version_id: int
    chunk_index: int
    content: str
    chunk_type: str
    page_number: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class Citation(BaseModel):
    chunk_id: int
    content: str
    policy_name: str
    policy_version: str
    effective_date: date
    page_number: Optional[int]
    similarity_score: float
    chunk_type: str = "text"


class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    temporal_date: Optional[date] = None
    mode: str = Field(default="standard", description="standard, eli5, comparative")
    context_policy_ids: Optional[list[int]] = None


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
    query_type: str
    session_id: str
    retrieval_debug: dict
    conversation_context: Optional[dict] = None


class UploadPolicyRequest(BaseModel):
    policy_name: str
    description: Optional[str] = None
    version: str
    valid_from: date
    valid_to: Optional[date] = None


class JobResponse(BaseModel):
    id: int
    job_type: str
    status: str
    progress: int
    total_steps: int
    current_step: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class AnalyticsResponse(BaseModel):
    total_queries: int
    query_types: dict[str, int]
    top_policies: list[dict]
    temporal_patterns: list[dict]
    average_response_time: float
    success_rate: float
