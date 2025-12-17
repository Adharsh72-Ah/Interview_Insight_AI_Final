"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============= Auth Schemas =============

class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123",
                "full_name": "John Doe"
            }
        }


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: str
    email: str
    full_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Schema for authentication token response."""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserResponse


# ============= Question Schemas =============

class QuestionCreate(BaseModel):
    """Schema for creating questions."""
    template_id: int
    category: str
    question_text: str
    difficulty: str = "medium"
    order: int
    time_limit: int = 120
    follow_up_enabled: bool = True


class QuestionUpdate(BaseModel):
    """Schema for updating questions."""
    question_text: Optional[str] = None
    difficulty: Optional[str] = None
    time_limit: Optional[int] = None
    is_active: Optional[bool] = None


class QuestionResponse(BaseModel):
    """Schema for question response."""
    id: int
    category: str
    question_text: str
    difficulty: str
    order: int
    time_limit: int
    follow_up_enabled: bool
    
    class Config:
        from_attributes = True


# ============= Interview Template Schemas =============

class InterviewTemplateCreate(BaseModel):
    """Schema for creating interview template."""
    name: str
    description: Optional[str] = None
    question_count: int = 5
    total_time: int = 600


class InterviewTemplateResponse(BaseModel):
    """Schema for interview template response."""
    id: int
    name: str
    description: Optional[str] = None
    question_count: int
    total_time: int
    is_active: bool = True
    
    class Config:
        from_attributes = True


# ============= Interview Schemas =============

class InterviewCreate(BaseModel):
    """Schema for starting a new interview."""
    template_name: str


class InterviewStatus(str, Enum):
    """Interview status enum."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class ExpressionMetrics(BaseModel):
    """Schema for expression metrics."""
    eye_contact_percentage: float = 0.0
    smile_count: int = 0
    nervousness_score: float = 0.0  # 0-1
    head_pose_score: float = 0.0
    blink_rate: float = 0.0


class ResponseCreate(BaseModel):
    """Schema for creating a response."""
    response_text: str
    duration_seconds: float
    expression_metrics: Optional[ExpressionMetrics] = None


class ResponseUpdate(BaseModel):
    """Schema for updating a response with scores."""
    confidence_score: Optional[float] = None
    fluency_score: Optional[float] = None
    relevance_score: Optional[float] = None
    ai_feedback: Optional[str] = None


class ResponseDetail(BaseModel):
    """Schema for detailed response with analysis."""
    id: str
    question_id: int
    response_text: str
    confidence_score: Optional[float]
    fluency_score: Optional[float]
    relevance_score: Optional[float]
    expression_metrics: Optional[Dict[str, Any]]
    ai_feedback: Optional[str]
    timestamp: datetime
    
    class Config:
        from_attributes = True


class InterviewResponse(BaseModel):
    """Schema for interview with responses."""
    id: str
    user_id: str
    template_name: str
    status: str
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    total_score: Optional[float]
    confidence_score: Optional[float]
    fluency_score: Optional[float]
    relevance_score: Optional[float]
    expression_score: Optional[float]
    ai_feedback: Optional[str]
    responses: List[ResponseDetail] = []
    created_at: datetime
    
    class Config:
        from_attributes = True


class InterviewSummary(BaseModel):
    """Schema for interview summary/list."""
    id: str
    template_name: str
    status: str
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    total_score: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Analytics Schemas =============

class PerformanceMetrics(BaseModel):
    """Schema for performance metrics."""
    confidence_score: float
    fluency_score: float
    relevance_score: float
    expression_score: float
    eye_contact_percentage: float
    smile_count: int
    nervousness_score: float
    overall_score: float


class InterviewFeedback(BaseModel):
    """Schema for AI-generated feedback."""
    overall_assessment: str
    strengths: List[str]
    areas_for_improvement: List[str]
    specific_feedback: Dict[str, str]
    recommendations: List[str]
    comparison_to_previous: Optional[str] = None


class AnalyticsResponse(BaseModel):
    """Schema for user analytics."""
    user_id: str
    total_interviews: int
    average_confidence: float
    average_fluency: float
    average_relevance: float
    average_expression: float
    improvement_trend: Optional[Dict[str, float]] = None
    
    class Config:
        from_attributes = True


# ============= Report Schemas =============

class ReportData(BaseModel):
    """Schema for report generation."""
    interview_id: str
    interview_summary: InterviewResponse
    performance_metrics: PerformanceMetrics
    feedback: InterviewFeedback
    download_format: str = "pdf"  # pdf, html, json


class PaginatedResponse(BaseModel):
    """Schema for paginated responses."""
    total: int
    page: int
    page_size: int
    data: List[Any]


# ============= Error Schemas =============

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ============= Bulk Import Schema =============

class BulkQuestionImport(BaseModel):
    """Schema for bulk question import."""
    template_id: int
    questions: List[QuestionCreate]


class ConfigResponse(BaseModel):
    """Schema for configuration response."""
    app_name: str
    version: str
    features: Dict[str, bool]
    settings: Dict[str, Any]
