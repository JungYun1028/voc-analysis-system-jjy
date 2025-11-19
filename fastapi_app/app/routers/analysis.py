from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import SessionLocal
from ..services.analysis import analyze_feedback

router = APIRouter(prefix="/analysis", tags=["analysis"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post(
    "/{feedback_id}",
    response_model=schemas.FeedbackAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="피드백 AI 분석 생성",
)
def analyze_feedback_entry(feedback_id: int, db: Session = Depends(get_db)):
    """
    특정 피드백을 분석하여 feedback_analysis 테이블에 저장합니다.
    이미 분석이 있으면 덮어씁니다.
    """
    # 피드백 존재 확인
    feedback = db.query(models.Feedback).filter(models.Feedback.feedback_id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="피드백을 찾을 수 없습니다.")
    
    if feedback.deleted_at:
        raise HTTPException(status_code=400, detail="삭제된 피드백은 분석할 수 없습니다.")

    # 분석 실행
    try:
        result = analyze_feedback(feedback.content)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"분석 중 오류가 발생했습니다: {str(exc)}",
        ) from exc

    # 기존 분석이 있는지 확인
    existing_analysis = (
        db.query(models.FeedbackAnalysis)
        .filter(models.FeedbackAnalysis.feedback_id == feedback_id)
        .first()
    )

    if existing_analysis:
        # 기존 분석 업데이트
        existing_analysis.sentiment = result["sentiment"]
        existing_analysis.summary = result["summary"]
        existing_analysis.keywords = result["keywords"]
        existing_analysis.category = result["category"]
        existing_analysis.improvement_suggestion = result["improvement_suggestion"]
        existing_analysis.severity = result["severity"]
        db.commit()
        db.refresh(existing_analysis)
        return existing_analysis
    else:
        # 새 분석 생성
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
        return analysis

