#!/bin/bash
# 채팅 API 테스트 스크립트

API_URL="http://127.0.0.1:8001/api/chat"

echo "🧪 채팅 API 테스트"
echo "=================="
echo ""

# 첫 번째 메시지 (새 세션)
echo "1️⃣ 새 세션으로 첫 메시지 전송..."
curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "배송이 너무 늦어요!",
    "history": []
  }' \
  | python3 -m json.tool

echo ""
echo ""
echo "2️⃣ 같은 세션으로 두 번째 메시지 전송..."
SESSION_ID=$(curl -s -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "테스트",
    "history": []
  }' | python3 -c "import sys, json; print(json.load(sys.stdin)['session_id'])")

curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"주문번호 12345입니다\",
    \"session_id\": \"$SESSION_ID\",
    \"history\": [
      {\"role\": \"user\", \"content\": \"배송이 너무 늦어요!\"},
      {\"role\": \"assistant\", \"content\": \"죄송합니다. 주문번호를 알려주시면 확인해드리겠습니다.\"}
    ]
  }" \
  | python3 -m json.tool

echo ""
echo "✅ 테스트 완료!"

