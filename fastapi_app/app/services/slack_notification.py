"""
Slack 알림 서비스
severity='critical'인 피드백 분석 결과를 Slack으로 전송합니다.
"""
import json
from typing import Optional

import requests

from ..config import load_slack_webhook_url


def send_critical_feedback_notification(
    feedback_id: int,
    customer_id: str,
    channel: str,
    summary: str,
    sentiment: str,
    improvement_suggestion: str,
    response_message: Optional[str] = None,
) -> bool:
    """
    severity='critical'인 피드백 분석 결과를 Slack으로 전송합니다.
    
    Args:
        feedback_id: 피드백 ID
        customer_id: 고객 ID
        channel: 채널 (네이버, 쿠팡 등)
        summary: AI 요약 내용
        sentiment: 감정 (positive/negative/neutral)
        improvement_suggestion: 개선 제안
        response_message: 응대문 (선택사항)
    
    Returns:
        전송 성공 여부 (bool)
    """
    webhook_url = load_slack_webhook_url()
    
    if not webhook_url:
        print("[WARN] Slack Webhook URL이 설정되지 않았습니다. 알림을 전송하지 않습니다.")
        return False

    # 감정 한글 변환
    sentiment_kr = {
        "positive": "긍정적",
        "negative": "부정적",
        "neutral": "중립적",
    }.get(sentiment, sentiment)

    # Slack 메시지 포맷팅
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "🚨 Critical 피드백 알림",
                "emoji": True,
            },
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*피드백 ID:*\n#{feedback_id}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*고객 ID:*\n{customer_id}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*채널:*\n{channel}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*감정:*\n{sentiment_kr}",
                },
            ],
        },
        {
            "type": "divider",
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*📋 요약*\n{summary}",
            },
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*💡 개선 제안*\n{improvement_suggestion}",
            },
        },
    ]

    # 응대문이 있으면 추가
    if response_message:
        blocks.append(
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*📝 응대문*\n{response_message}",
                },
            }
        )

    # Slack 메시지 페이로드
    payload = {
        "text": f"Critical 피드백 알림 - 피드백 ID: {feedback_id}",
        "blocks": blocks,
    }

    try:
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5,
        )
        response.raise_for_status()
        print(f"[INFO] Slack 알림 전송 성공 - 피드백 ID: {feedback_id}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Slack 알림 전송 실패 - 피드백 ID: {feedback_id}, 오류: {e}")
        return False


def generate_response_message(content: str, sentiment: str) -> str:
    """
    피드백 내용과 감정을 기반으로 응대문을 생성합니다.
    간단한 템플릿 기반 응대문을 반환합니다.
    
    Args:
        content: 피드백 내용
        sentiment: 감정 (positive/negative/neutral)
    
    Returns:
        응대문 텍스트
    """
    if sentiment == "negative":
        return (
            "고객님의 소중한 의견 감사합니다. 불편을 드려 정말 죄송합니다. "
            "말씀해주신 내용을 즉시 검토하여 개선하겠습니다. "
            "추가 문의사항이 있으시면 언제든지 연락 주시기 바랍니다."
        )
    elif sentiment == "positive":
        return (
            "긍정적인 피드백 감사합니다. 고객님의 만족이 저희의 최우선 가치입니다. "
            "앞으로도 더 나은 서비스로 보답하겠습니다."
        )
    else:
        return (
            "고객님의 의견 감사합니다. 말씀해주신 내용을 검토하여 "
            "지속적으로 서비스를 개선해 나가겠습니다."
        )

