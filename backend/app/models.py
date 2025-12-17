"""
SQLAlchemy ORM models for Interview Insight AI.
Defines database schema for users, interviews, questions, and responses.
"""

from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON, Enum, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

Base = declarative_base()


class InterviewStatus(str, enum.Enum):
    """Interview lifecycle status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class User(Base):
    """User model for authentication and profile."""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    interviews = relationship("Interview", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.email}>"


class InterviewTemplate(Base):
    """Interview template configuration."""
    __tablename__ = "interview_templates"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)  # e.g., "HR", "Technical", "Managerial"
    description = Column(String, nullable=True)
    question_count = Column(Integer, default=5)
    total_time = Column(Integer, default=600)  # seconds
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    questions = relationship("Question", back_populates="template", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<InterviewTemplate {self.name}>"


class Question(Base):
    """Interview questions."""
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(Integer, ForeignKey("interview_templates.id"))
    category = Column(String, nullable=False)  # "HR", "Technical", etc.
    question_text = Column(Text, nullable=False)
    difficulty = Column(String, default="medium")  # easy, medium, hard
    order = Column(Integer, nullable=False)
    time_limit = Column(Integer, default=120)  # seconds
    follow_up_enabled = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    template = relationship("InterviewTemplate", back_populates="questions")
    responses = relationship("Response", back_populates="question", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Question {self.category}: {self.question_text[:50]}>"


class Interview(Base):
    """User interview sessions."""
    __tablename__ = "interviews"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    template_name = Column(String, nullable=False)
    status = Column(String, default=InterviewStatus.PENDING)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    total_score = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    fluency_score = Column(Float, nullable=True)
    relevance_score = Column(Float, nullable=True)
    expression_score = Column(Float, nullable=True)
    ai_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="interviews")
    responses = relationship("Response", back_populates="interview", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Interview {self.id} - {self.status}>"


class Response(Base):
    """User responses to interview questions."""
    __tablename__ = "responses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    interview_id = Column(String, ForeignKey("interviews.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    response_text = Column(Text, nullable=False)
    response_audio_path = Column(String, nullable=True)
    duration_seconds = Column(Float, default=0)
    
    # Scores
    confidence_score = Column(Float, nullable=True)
    fluency_score = Column(Float, nullable=True)
    relevance_score = Column(Float, nullable=True)
    
    # Expression metrics (JSON)
    expression_metrics = Column(JSON, nullable=True)  # {eye_contact: %, smiles: count, nervousness: score}
    
    # AI Analysis
    ai_feedback = Column(Text, nullable=True)
    sentiment_score = Column(Float, nullable=True)
    keywords_detected = Column(JSON, nullable=True)
    
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    interview = relationship("Interview", back_populates="responses")
    question = relationship("Question", back_populates="responses")
    
    def __repr__(self):
        return f"<Response {self.id}>"


class UserAnalytics(Base):
    """Aggregated user performance analytics."""
    __tablename__ = "user_analytics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False, unique=True)
    total_interviews = Column(Integer, default=0)
    average_confidence = Column(Float, default=0)
    average_fluency = Column(Float, default=0)
    average_relevance = Column(Float, default=0)
    average_expression = Column(Float, default=0)
    improvement_trend = Column(JSON, nullable=True)  # {month: score}
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UserAnalytics {self.user_id}>"
