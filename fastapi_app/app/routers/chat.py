import datetime as dt
from typing import List, Literal, Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, status
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, Field

from .. import models
from ..config import load_api_key
from ..database import SessionLocal
from ..services.analysis import analyze_feedback


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    session_id: Optional[str] = Field(default=None, max_length=64)
    message: str = Field(..., min_length=1)
    history: List[ChatMessage] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    sentiment: str
    summary: str
    keywords: str
    category: str
    improvement_suggestion: str
    severity: str


class ChatResponse(BaseModel):
    reply: str
    session_id: str


class EndSessionRequest(BaseModel):
    session_id: str


class EndSessionResponse(BaseModel):
    feedback_id: int
    analysis: AnalysisResult


router = APIRouter(prefix="/api", tags=["chat"])
client = OpenAI(api_key=load_api_key())


def _format_summary(history: List[ChatMessage], user_message: str, ai_message: str) -> str:
    transcript = []
    for item in history[-6:]:
        content = item.content.strip()
        if content:
            speaker = "고객" if item.role == "user" else "AI"
            transcript.append(f"{speaker}: {content}")
    transcript.append(f"고객: {user_message}")
    transcript.append(f"AI: {ai_message}")
    return "\n".join(transcript)


def _upsert_session_feedback(session_id: str, summary: str) -> int:
    """
    피드백을 저장합니다 (분석은 하지 않음).
    Returns: feedback_id
    """
    with SessionLocal() as db:
        existing = (
            db.query(models.Feedback)
                .filter(
                    models.Feedback.customer_id == session_id,
                    models.Feedback.channel == "채팅",
                )
                .first()
        )

        if existing:
            existing.content = summary
            existing.updated_at = dt.datetime.utcnow()
            feedback_id = existing.feedback_id
        else:
            entry = models.Feedback(
                customer_id=session_id,
                content=summary,
                channel="채팅",
            )
            db.add(entry)
            db.flush()  # Get the feedback_id
            feedback_id = entry.feedback_id

        db.commit()
        return feedback_id


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="AI 상담사와 대화",
)
def chat_with_ai(payload: ChatRequest):
    session_id = payload.session_id.strip() if payload.session_id else str(uuid4())
    user_message = payload.message.strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="message 값이 필요합니다.")

    messages = [{"role": "system", "content": "You are a helpful AI customer service agent."}]
    for item in payload.history[-6:]:
        content = item.content.strip()
        if content:
            messages.append({"role": item.role, "content": content})
    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"OpenAI API 호출에 실패했습니다: {exc}",
        ) from exc

    ai_message = response.choices[0].message.content

    summary = _format_summary(payload.history, user_message, ai_message)
    try:
        _upsert_session_feedback(session_id, summary)
    except Exception as exc:  # log-only; do not block chat
        print(f"[WARN] Failed to persist feedback for session {session_id}: {exc}")

    return {"reply": ai_message, "session_id": session_id}


@router.post(
    "/chat/end-session",
    response_model=EndSessionResponse,
    status_code=status.HTTP_200_OK,
    summary="세션 종료 및 피드백 분석",
)
def end_chat_session(payload: EndSessionRequest):
    """
    세션이 종료될 때 호출되는 엔드포인트.
    해당 세션의 피드백을 분석하고 결과를 반환합니다.
    """
    session_id = payload.session_id.strip()
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id가 필요합니다.")

    with SessionLocal() as db:
        # 세션에 해당하는 피드백 찾기
        feedback = (
            db.query(models.Feedback)
            .filter(
                models.Feedback.customer_id == session_id,
                models.Feedback.channel == "채팅",
            )
            .first()
        )

        if not feedback:
            raise HTTPException(status_code=404, detail="해당 세션의 피드백을 찾을 수 없습니다.")

        # 이미 분석이 되어 있는지 확인
        existing_analysis = (
            db.query(models.FeedbackAnalysis)
            .filter(models.FeedbackAnalysis.feedback_id == feedback.feedback_id)
            .first()
        )

        if existing_analysis:
            # 이미 분석이 있으면 그대로 반환
            return {
                "feedback_id": feedback.feedback_id,
                "analysis": {
                    "sentiment": existing_analysis.sentiment,
                    "summary": existing_analysis.summary,
                    "keywords": existing_analysis.keywords,
                    "category": existing_analysis.category,
                    "improvement_suggestion": existing_analysis.improvement_suggestion,
                    "severity": existing_analysis.severity,
                },
            }

        # 분석 실행
        try:
            result = analyze_feedback(feedback.content)
            analysis = models.FeedbackAnalysis(
                feedback_id=feedback.feedback_id,
                sentiment=result["sentiment"],
                summary=result["summary"],
                keywords=result["keywords"],
                category=result["category"],
                improvement_suggestion=result["improvement_suggestion"],
                severity=result["severity"],
            )
            db.add(analysis)
            db.commit()
            db.refresh(analysis)

            return {
                "feedback_id": feedback.feedback_id,
                "analysis": {
                    "sentiment": analysis.sentiment,
                    "summary": analysis.summary,
                    "keywords": analysis.keywords,
                    "category": analysis.category,
                    "improvement_suggestion": analysis.improvement_suggestion,
                    "severity": analysis.severity,
                },
            }
        except Exception as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"피드백 분석에 실패했습니다: {exc}",
            ) from exc

