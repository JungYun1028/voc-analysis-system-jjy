"""
피드백 분석 관련 공통 서비스 함수
"""
from typing import Dict, Optional, Tuple

from sqlalchemy.orm import Session

from .. import models
from ..services.analysis import analyze_feedback
from ..services.slack_notification import (
    generate_response_message,
    send_critical_feedback_notification,
)


def save_analysis_result(
    db: Session,
    feedback_id: int,
    analysis_result: Dict[str, str],
    commit: bool = True,
) -> models.FeedbackAnalysis:
    """
    분석 결과를 DB에 저장하거나 업데이트합니다.
    
    Args:
        db: 데이터베이스 세션
        feedback_id: 피드백 ID
        analysis_result: analyze_feedback() 함수의 반환값
        commit: DB 커밋 여부 (기본값: True)
    
    Returns:
        저장된 FeedbackAnalysis 객체
    """
    existing_analysis = (
        db.query(models.FeedbackAnalysis)
        .filter(models.FeedbackAnalysis.feedback_id == feedback_id)
        .first()
    )
    
    if existing_analysis:
        # 기존 분석 업데이트
        existing_analysis.sentiment = analysis_result["sentiment"]
        existing_analysis.summary = analysis_result["summary"]
        existing_analysis.keywords = analysis_result["keywords"]
        existing_analysis.category = analysis_result["category"]
        existing_analysis.improvement_suggestion = analysis_result["improvement_suggestion"]
        existing_analysis.severity = analysis_result["severity"]
        existing_analysis.response_template = analysis_result.get("response_template")
        if commit:
            db.commit()
            db.refresh(existing_analysis)
        return existing_analysis
    else:
        # 새 분석 생성
        analysis = models.FeedbackAnalysis(
            feedback_id=feedback_id,
            sentiment=analysis_result["sentiment"],
            summary=analysis_result["summary"],
            keywords=analysis_result["keywords"],
            category=analysis_result["category"],
            improvement_suggestion=analysis_result["improvement_suggestion"],
            severity=analysis_result["severity"],
            response_template=analysis_result.get("response_template"),
        )
        db.add(analysis)
        if commit:
            db.commit()
            db.refresh(analysis)
        return analysis


def handle_critical_notification(
    feedback: models.Feedback,
    analysis_result: Dict[str, str],
) -> bool:
    """
    severity='critical'인 경우 Slack 알림을 전송합니다.
    
    Args:
        feedback: Feedback 모델 객체
        analysis_result: analyze_feedback() 함수의 반환값
    
    Returns:
        알림 전송 성공 여부 (bool)
    """
    if analysis_result["severity"] != "critical":
        print(f"[DEBUG] severity가 '{analysis_result['severity']}'이므로 Slack 알림을 전송하지 않습니다.")
        return False
    
    print(f"[INFO] Critical 피드백 감지! 피드백 #{feedback.feedback_id} - Slack 알림 전송 시작")
    
    # LLM이 생성한 response_template 사용, 없으면 기본 응대문 생성
    response_msg = analysis_result.get("response_template") or generate_response_message(
        feedback.content, analysis_result["sentiment"]
    )
    
    success = send_critical_feedback_notification(
        feedback_id=feedback.feedback_id,
        customer_id=feedback.customer_id,
        channel=feedback.channel,
        summary=analysis_result["summary"],
        sentiment=analysis_result["sentiment"],
        improvement_suggestion=analysis_result["improvement_suggestion"],
        response_message=response_msg,
    )
    
    if success:
        print(f"[INFO] Slack 알림 전송 성공 - 피드백 #{feedback.feedback_id}")
    else:
        print(f"[WARN] Slack 알림 전송 실패 - 피드백 #{feedback.feedback_id}")
    
    return success


def create_analysis_dict(analysis: models.FeedbackAnalysis) -> Dict[str, Optional[str]]:
    """
    FeedbackAnalysis 모델 객체를 딕셔너리로 변환합니다.
    
    Args:
        analysis: FeedbackAnalysis 모델 객체
    
    Returns:
        분석 결과 딕셔너리
    """
    return {
        "sentiment": analysis.sentiment,
        "summary": analysis.summary,
        "keywords": analysis.keywords,
        "category": analysis.category,
        "improvement_suggestion": analysis.improvement_suggestion,
        "severity": analysis.severity,
        "response_template": analysis.response_template,
    }


def analyze_and_save_feedback(
    db: Session,
    feedback: models.Feedback,
    commit: bool = True,
    send_notification: bool = True,
) -> Tuple[models.FeedbackAnalysis, Dict[str, Optional[str]]]:
    """
    피드백을 분석하고 결과를 저장합니다.
    
    Args:
        db: 데이터베이스 세션
        feedback: Feedback 모델 객체
        commit: DB 커밋 여부 (기본값: True)
        send_notification: Critical 알림 전송 여부 (기본값: True)
    
    Returns:
        (저장된 FeedbackAnalysis 객체, 분석 결과 딕셔너리) 튜플
    """
    # 분석 실행
    result = analyze_feedback(feedback.content)
    
    # DB에 저장
    analysis = save_analysis_result(db, feedback.feedback_id, result, commit=commit)
    
    # Critical 알림 처리
    if send_notification:
        handle_critical_notification(feedback, result)
    
    # 딕셔너리 변환
    analysis_dict = create_analysis_dict(analysis)
    
    return analysis, analysis_dict

