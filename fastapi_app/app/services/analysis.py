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
            "severity": "medium"
        }

