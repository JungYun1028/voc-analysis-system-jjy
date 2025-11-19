#!/bin/bash
# 피드백 CRUD API 테스트 스크립트

API_BASE="http://127.0.0.1:8001"
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 피드백 CRUD API 테스트${NC}"
echo "=================================="
echo ""

# 1. POST - 피드백 생성 (네이버 채널)
echo -e "${GREEN}1️⃣ 네이버 채널 피드백 생성...${NC}"
RESPONSE=$(curl -s -X POST "$API_BASE/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "naver_user_001",
    "content": "배송이 너무 늦어서 불만입니다. 환불 요청합니다.",
    "channel": "네이버",
    "assignee_id": "agent_01"
  }')

echo "$RESPONSE" | python3 -m json.tool
FEEDBACK_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['feedback_id'])" 2>/dev/null)
echo ""

# 2. POST - 피드백 생성 (쿠팡 채널)
echo -e "${GREEN}2️⃣ 쿠팡 채널 피드백 생성...${NC}"
curl -s -X POST "$API_BASE/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "coupang_user_002",
    "content": "상품이 망가져서 왔어요. 교환해주세요!",
    "channel": "쿠팡",
    "assignee_id": "agent_02"
  }' | python3 -m json.tool
echo ""

# 3. GET - 전체 목록 조회
echo -e "${GREEN}3️⃣ 피드백 목록 조회 (최근 5개)...${NC}"
curl -s "$API_BASE/feedback?skip=0&limit=5" | python3 -m json.tool
echo ""

# 4. GET - 채널별 필터링 (네이버)
echo -e "${GREEN}4️⃣ 네이버 채널 피드백만 조회...${NC}"
curl -s "$API_BASE/feedback?channel=네이버&limit=10" | python3 -m json.tool
echo ""

# 5. GET - 단일 피드백 조회
if [ ! -z "$FEEDBACK_ID" ]; then
  echo -e "${GREEN}5️⃣ 피드백 #$FEEDBACK_ID 상세 조회...${NC}"
  curl -s "$API_BASE/feedback/$FEEDBACK_ID" | python3 -m json.tool
  echo ""
fi

# 6. PUT - 피드백 수정
if [ ! -z "$FEEDBACK_ID" ]; then
  echo -e "${GREEN}6️⃣ 피드백 #$FEEDBACK_ID 수정 (자동 재분석)...${NC}"
  curl -s -X PUT "$API_BASE/feedback/$FEEDBACK_ID" \
    -H "Content-Type: application/json" \
    -d '{
      "content": "수정된 내용: 배송이 너무 늦어서 정말 불만입니다. 즉시 환불 요청합니다!",
      "assignee_id": "agent_99"
    }' | python3 -m json.tool
  echo ""
fi

# 7. GET - 분석 결과 확인 (analysis 엔드포인트)
if [ ! -z "$FEEDBACK_ID" ]; then
  echo -e "${GREEN}7️⃣ 피드백 #$FEEDBACK_ID 분석 결과 확인...${NC}"
  curl -s "$API_BASE/analysis/$FEEDBACK_ID" | python3 -m json.tool 2>/dev/null || echo "분석 결과를 찾을 수 없습니다."
  echo ""
fi

# 8. DB에서 직접 확인
echo -e "${YELLOW}8️⃣ 데이터베이스 직접 조회...${NC}"
echo "피드백 테이블:"
sqlite3 AICC.db "SELECT feedback_id, customer_id, channel, SUBSTR(content, 1, 50) as content_preview FROM feedback WHERE deleted_at IS NULL ORDER BY created_at DESC LIMIT 5;" 2>/dev/null || echo "DB 파일을 찾을 수 없습니다."
echo ""
echo "분석 결과 테이블:"
sqlite3 AICC.db "SELECT analysis_id, feedback_id, sentiment, severity, category FROM feedback_analysis ORDER BY created_at DESC LIMIT 5;" 2>/dev/null || echo "분석 결과가 없습니다."
echo ""

echo -e "${BLUE}✅ 테스트 완료!${NC}"

