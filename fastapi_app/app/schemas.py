from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    customer_id: str = Field(..., min_length=1, max_length=64)
    content: str = Field(..., min_length=1)
    channel: str = Field(..., min_length=1, max_length=30)
    assignee_id: Optional[str] = Field(default=None, max_length=64)


class FeedbackUpdate(BaseModel):
    customer_id: Optional[str] = Field(default=None, min_length=1, max_length=64)
    content: Optional[str] = Field(default=None, min_length=1)
    channel: Optional[str] = Field(default=None, min_length=1, max_length=30)
    assignee_id: Optional[str] = Field(default=None, max_length=64)


class FeedbackResponse(BaseModel):
    feedback_id: int
    customer_id: str
    content: str
    channel: str
    assignee_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]

    model_config = {"from_attributes": True}


class FeedbackAnalysisResult(BaseModel):
    sentiment: str
    summary: str
    keywords: str
    category: str
    improvement_suggestion: str
    severity: str
    response_template: Optional[str] = None  # LLM이 생성한 응대문 템플릿


class FeedbackAnalysisResponse(FeedbackAnalysisResult):
    analysis_id: int
    feedback_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class FeedbackWithAnalysisResponse(FeedbackResponse):
    """피드백과 분석 결과를 함께 반환하는 스키마"""
    analysis: Optional[FeedbackAnalysisResult] = None

    model_config = {"from_attributes": True}

