import textwrap

from openai import OpenAI

from ..config import load_api_key

client = OpenAI(api_key=load_api_key())

PROMPT = textwrap.dedent(
    """
    You are an analyst for a Korean customer-feedback system. Analyze the given feedback summary and return a JSON object
    with the following fields:
    - sentiment: one of positive, negative, neutral
    - summary: concise Korean summary (<= 2 sentences)
    - keywords: 3-5 comma-separated Korean keywords
    - category: choose one from ["제품", "배송", "서비스"]
    - improvement_suggestion: Korean actionable recommendation
    - severity: one of low, medium, high, critical
    - response_template: professional Korean customer service response template (2-3 sentences, polite and empathetic)
    
    Severity 판단 기준:
    - critical: 법적 분쟁 위험, 소비자고소원/공정거래위원회 신고 언급, 심각한 안전사고, 대량 환불 요청, 명시적 고소/소송 의사 표현
    - high: 강한 불만, 환불/교환 요청, 서비스 중단 위협, 부정적 리뷰 작성 의사 표현
    - medium: 보통 수준의 불만이나 개선 요청
    - low: 경미한 불편사항이나 건의사항
    
    response_template 작성 가이드:
    - 고객의 감정에 공감하고 사과의 마음을 표현
    - 구체적인 해결 방안이나 다음 단계를 제시
    - 전문적이고 정중한 톤 유지
    - 예: "고객님의 소중한 의견 감사합니다. 불편을 드려 정말 죄송합니다. 말씀해주신 내용을 즉시 검토하여 개선하겠습니다. 추가 문의사항이 있으시면 언제든지 연락 주시기 바랍니다."
    
    Ensure valid JSON without markdown.
    Feedback summary:
    {summary}
    """
)


def analyze_feedback(summary: str) -> dict:
    import json
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an analyst for a Korean customer-feedback system. Return only valid JSON without markdown."},
                {"role": "user", "content": PROMPT.format(summary=summary)}
            ],
            temperature=0.2,
        )
        content = response.choices[0].message.content.strip()
        # Remove markdown code blocks if present
        if content.startswith("```"):
            content = content.split("```", 2)[1]
            if content.startswith("json"):
                content = content[4:]
        return json.loads(content)
    except Exception as e:
        # Fallback to default values if analysis fails
        return {
            "sentiment": "neutral",
            "summary": summary[:100] + "..." if len(summary) > 100 else summary,
            "keywords": "분석실패",
            "category": "서비스",
            "improvement_suggestion": "분석을 다시 시도해주세요.",
            "severity": "medium",
            "response_template": "고객님의 의견 감사합니다. 말씀해주신 내용을 검토하여 지속적으로 서비스를 개선해 나가겠습니다."
        }

