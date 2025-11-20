#!/bin/bash
# 응대문 확인 스크립트

BASE_URL="http://127.0.0.1:8001"
DB_FILE="AICC.db"

echo "=== 응대문 확인 ==="
echo ""

# 방법 1: API로 확인
echo "1️⃣ API로 응대문 확인"
echo "피드백 목록 조회 중..."
FEEDBACK_LIST=$(curl -s -X GET "${BASE_URL}/feedback?limit=5" | python3 -m json.tool)
echo "$FEEDBACK_LIST" | head -20
echo ""

read -p "확인할 feedback_id를 입력하세요 (Enter로 스킵): " FEEDBACK_ID

if [ ! -z "$FEEDBACK_ID" ]; then
    echo ""
    echo "피드백 #${FEEDBACK_ID}의 응대문:"
    curl -s -X GET "${BASE_URL}/feedback/${FEEDBACK_ID}" | python3 -c "
import sys, json
data = json.load(sys.stdin)
if 'analysis' in data and data['analysis']:
    template = data['analysis'].get('response_template', '없음')
    print(f\"응대문: {template}\")
    print(f\"심각도: {data['analysis'].get('severity', 'N/A')}\")
    print(f\"감정: {data['analysis'].get('sentiment', 'N/A')}\")
else:
    print('분석 결과가 없습니다.')
"
fi

echo ""
echo "2️⃣ 데이터베이스에서 직접 확인"
if [ -f "$DB_FILE" ]; then
    echo "응대문이 있는 피드백 목록:"
    sqlite3 "$DB_FILE" <<EOF
.mode column
.headers on
SELECT 
    feedback_id,
    substr(response_template, 1, 50) || '...' AS response_template_preview,
    severity,
    sentiment
FROM feedback_analysis
WHERE response_template IS NOT NULL
ORDER BY created_at DESC
LIMIT 5;
EOF
else
    echo "❌ $DB_FILE 파일을 찾을 수 없습니다."
fi

