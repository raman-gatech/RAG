from sqlalchemy import Column, Integer, String, Text, DateTime, Date, ForeignKey, JSON, Float, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, date
from backend.core.database import Base
from pgvector.sqlalchemy import Vector


class Policy(Base):
    __tablename__ = "policies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    versions = relationship("PolicyVersion", back_populates="policy", cascade="all, delete-orphan")


class PolicyVersion(Base):
    __tablename__ = "policy_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id", ondelete="CASCADE"), nullable=False)
    version = Column(String(50), nullable=False)
    valid_from = Column(Date, nullable=False, index=True)
    valid_to = Column(Date, nullable=True, index=True)
    raw_text = Column(Text)
    file_path = Column(String(500))
    has_images = Column(Integer, default=0)
    has_tables = Column(Integer, default=0)
    meta_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    policy = relationship("Policy", back_populates="versions")
    chunks = relationship("Chunk", back_populates="policy_version", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_valid_date_range", "valid_from", "valid_to"),
    )


class Chunk(Base):
    __tablename__ = "chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_version_id = Column(Integer, ForeignKey("policy_versions.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1536))
    chunk_type = Column(String(50), default="text")
    page_number = Column(Integer)
    meta_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    policy_version = relationship("PolicyVersion", back_populates="chunks")
    
    __table_args__ = (
        Index("idx_policy_version_chunk", "policy_version_id", "chunk_index"),
        Index("idx_embedding_vector", "embedding", postgresql_using="ivfflat", postgresql_with={"lists": 100}),
    )


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    user_id = Column(String(100), index=True)
    title = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan", order_by="ConversationMessage.created_at")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    query_type = Column(String(50))
    citations = Column(JSON)
    retrieval_debug = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    conversation = relationship("Conversation", back_populates="messages")


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    session_id = Column(String(100), index=True)
    user_id = Column(String(100), index=True)
    query = Column(Text)
    query_type = Column(String(50))
    policy_ids = Column(JSON)
    chunk_ids = Column(JSON)
    response_time = Column(Float)
    success = Column(Integer, default=1)
    error_message = Column(Text)
    meta_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    __table_args__ = (
        Index("idx_analytics_time_type", "created_at", "event_type"),
    )


class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_type = Column(String(50), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="pending", index=True)
    policy_id = Column(Integer, ForeignKey("policies.id", ondelete="SET NULL"))
    policy_version_id = Column(Integer, ForeignKey("policy_versions.id", ondelete="SET NULL"))
    progress = Column(Integer, default=0)
    total_steps = Column(Integer, default=0)
    current_step = Column(String(100))
    error_message = Column(Text)
    details = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    __table_args__ = (
        Index("idx_job_status_type", "status", "job_type"),
    )
