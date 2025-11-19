import datetime as dt
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import SessionLocal
from ..services.analysis import analyze_feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post(
    "",
    response_model=schemas.FeedbackWithAnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    summary="신규 고객 피드백 등록 및 자동 분석",
)
def create_feedback(payload: schemas.FeedbackCreate, db: Session = Depends(get_db)):
    """
    피드백을 생성하고 자동으로 AI 분석을 실행하여 feedback_analysis 테이블에 저장합니다.
    네이버, 쿠팡 등 다양한 채널에서 입력된 피드백을 처리할 수 있습니다.
    응답에 피드백 정보와 분석 결과가 함께 포함됩니다.
    """
    # 피드백 생성
    feedback = models.Feedback(**payload.model_dump())
    db.add(feedback)
    db.flush()  # feedback_id를 얻기 위해 flush

    # 자동 분석 실행
    analysis_result = None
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
        db.flush()  # 분석도 flush하여 저장
        
        # 응답용 분석 결과 준비
        analysis_result = {
            "sentiment": result["sentiment"],
            "summary": result["summary"],
            "keywords": result["keywords"],
            "category": result["category"],
            "improvement_suggestion": result["improvement_suggestion"],
            "severity": result["severity"],
        }
    except Exception as exc:
        # 분석 실패해도 피드백은 저장되도록
        print(f"[WARN] Failed to analyze feedback {feedback.feedback_id}: {exc}")

    db.commit()
    db.refresh(feedback)
    
    # 피드백과 분석 결과를 함께 반환
    response_data = {
        "feedback_id": feedback.feedback_id,
        "customer_id": feedback.customer_id,
        "content": feedback.content,
        "channel": feedback.channel,
        "assignee_id": feedback.assignee_id,
        "created_at": feedback.created_at,
        "updated_at": feedback.updated_at,
        "deleted_at": feedback.deleted_at,
        "analysis": analysis_result,
    }
    return response_data


@router.get(
    "",
    response_model=List[schemas.FeedbackResponse],
    summary="피드백 목록 조회",
)
def list_feedbacks(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 개수"),
    channel: Optional[str] = Query(None, description="채널 필터 (예: 네이버, 쿠팡, 자사몰)"),
    customer_id: Optional[str] = Query(None, description="고객 ID 필터"),
    include_deleted: bool = Query(False, description="삭제된 항목 포함 여부"),
    db: Session = Depends(get_db),
):
    """
    피드백 목록을 조회합니다. 페이징 및 필터링을 지원합니다.
    """
    query = db.query(models.Feedback)

    # Soft delete 필터
    if not include_deleted:
        query = query.filter(models.Feedback.deleted_at.is_(None))

    # 채널 필터
    if channel:
        query = query.filter(models.Feedback.channel == channel)

    # 고객 ID 필터
    if customer_id:
        query = query.filter(models.Feedback.customer_id == customer_id)

    # 정렬 및 페이징
    feedbacks = query.order_by(models.Feedback.created_at.desc()).offset(skip).limit(limit).all()
    return feedbacks


@router.get(
    "/{feedback_id}",
    response_model=schemas.FeedbackResponse,
    summary="피드백 단일 조회",
)
def get_feedback(feedback_id: int, db: Session = Depends(get_db)):
    """
    특정 피드백을 조회합니다.
    """
    feedback = db.query(models.Feedback).filter(models.Feedback.feedback_id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="피드백을 찾을 수 없습니다.")
    if feedback.deleted_at:
        raise HTTPException(status_code=404, detail="삭제된 피드백입니다.")
    return feedback


@router.put(
    "/{feedback_id}",
    response_model=schemas.FeedbackResponse,
    summary="피드백 수정",
)
def update_feedback(
    feedback_id: int,
    payload: schemas.FeedbackUpdate,
    db: Session = Depends(get_db),
):
    """
    피드백을 수정합니다. 수정 후 자동으로 재분석이 실행됩니다.
    """
    feedback = db.query(models.Feedback).filter(models.Feedback.feedback_id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="피드백을 찾을 수 없습니다.")
    if feedback.deleted_at:
        raise HTTPException(status_code=400, detail="삭제된 피드백은 수정할 수 없습니다.")

    # 업데이트할 필드만 적용
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(feedback, field, value)
    feedback.updated_at = dt.datetime.utcnow()

    # content가 변경되었으면 재분석
    if "content" in update_data:
        try:
            result = analyze_feedback(feedback.content)
            # 기존 분석이 있으면 업데이트, 없으면 생성
            existing_analysis = (
                db.query(models.FeedbackAnalysis)
                .filter(models.FeedbackAnalysis.feedback_id == feedback_id)
                .first()
            )
            if existing_analysis:
                existing_analysis.sentiment = result["sentiment"]
                existing_analysis.summary = result["summary"]
                existing_analysis.keywords = result["keywords"]
                existing_analysis.category = result["category"]
                existing_analysis.improvement_suggestion = result["improvement_suggestion"]
                existing_analysis.severity = result["severity"]
            else:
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
        except Exception as exc:
            print(f"[WARN] Failed to re-analyze feedback {feedback_id}: {exc}")

    db.commit()
    db.refresh(feedback)
    return feedback


@router.delete(
    "/{feedback_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="피드백 삭제 (Soft Delete)",
)
def delete_feedback(feedback_id: int, db: Session = Depends(get_db)):
    """
    피드백을 삭제합니다. Soft Delete 방식으로 deleted_at에 타임스탬프를 기록합니다.
    """
    feedback = db.query(models.Feedback).filter(models.Feedback.feedback_id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="피드백을 찾을 수 없습니다.")
    if feedback.deleted_at:
        raise HTTPException(status_code=400, detail="이미 삭제된 피드백입니다.")

    feedback.deleted_at = dt.datetime.utcnow()
    feedback.updated_at = dt.datetime.utcnow()
    db.commit()
    return None

