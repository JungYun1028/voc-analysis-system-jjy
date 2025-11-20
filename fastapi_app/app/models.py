import datetime as dt

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class Feedback(Base):
    __tablename__ = "feedback"

    feedback_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(64), nullable=False, index=True)
    content = Column(Text, nullable=False)
    channel = Column(String(30), nullable=False)
    assignee_id = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime, nullable=False, default=dt.datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=dt.datetime.utcnow,
        onupdate=dt.datetime.utcnow,
    )
    deleted_at = Column(DateTime, nullable=True)

    analysis = relationship(
        "FeedbackAnalysis",
        back_populates="feedback",
        uselist=False,
        cascade="all, delete-orphan",
    )


class FeedbackAnalysis(Base):
    __tablename__ = "feedback_analysis"

    analysis_id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedback.feedback_id"), nullable=False, unique=True)
    sentiment = Column(String(20), nullable=False)
    summary = Column(Text, nullable=False)
    keywords = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)
    improvement_suggestion = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False)
    response_template = Column(Text, nullable=True)  # LLM이 생성한 응대문 템플릿
    created_at = Column(DateTime, nullable=False, default=dt.datetime.utcnow)

    feedback = relationship("Feedback", back_populates="analysis")

