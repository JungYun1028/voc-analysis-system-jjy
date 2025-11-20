#!/bin/bash
# Critical 피드백 테스트 스크립트

API_BASE="http://127.0.0.1:8001"
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🧪 Critical 피드백 테스트${NC}"
echo "=================================="
echo ""

# Critical이 나올 만한 피드백들
echo -e "${GREEN}1️⃣ 소비자고소원 신고 언급...${NC}"
curl -s -X POST "$API_BASE/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "test_critical_001",
    "content": "이건 정말 말이 안 됩니다. 소비자고소원에 신고하겠습니다. 당장 환불해주세요!",
    "channel": "네이버",
    "assignee_id": "agent_01"
  }' | python3 -m json.tool | grep -A 10 "analysis"
echo ""

echo -e "${GREEN}2️⃣ 법적 분쟁 위험...${NC}"
curl -s -X POST "$API_BASE/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "test_critical_002",
    "content": "이건 명백한 사기입니다. 변호사 선임하고 소송하겠습니다. 공정거래위원회에도 신고하겠어요.",
    "channel": "쿠팡",
    "assignee_id": "agent_02"
  }' | python3 -m json.tool | grep -A 10 "analysis"
echo ""

echo -e "${GREEN}3️⃣ 심각한 안전사고...${NC}"
curl -s -X POST "$API_BASE/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "test_critical_003",
    "content": "상품을 먹었는데 식중독 증상이 나타났습니다. 병원에 입원했어요. 이건 안전사고입니다. 당장 조치해주세요!",
    "channel": "자사몰",
    "assignee_id": "agent_03"
  }' | python3 -m json.tool | grep -A 10 "analysis"
echo ""

echo -e "${GREEN}4️⃣ 대량 환불 요청...${NC}"
curl -s -X POST "$API_BASE/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "test_critical_004",
    "content": "회사에서 100개 주문했는데 다 불량이에요. 전부 환불해주세요. 안 되면 소비자고소원에 신고하겠습니다.",
    "channel": "네이버",
    "assignee_id": "agent_04"
  }' | python3 -m json.tool | grep -A 10 "analysis"
echo ""

echo -e "${BLUE}✅ 테스트 완료!${NC}"
echo ""
echo "Slack 알림이 전송되었는지 확인하세요 (severity='critical'인 경우)"

