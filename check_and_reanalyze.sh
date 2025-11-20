#!/bin/bash
# 피드백 severity 확인 및 재분석 스크립트

API_BASE="http://127.0.0.1:8001"
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔍 피드백 분석 결과 확인${NC}"
echo "=================================="
echo ""

# 13번, 14번 피드백의 분석 결과 확인
echo -e "${GREEN}피드백 #13 분석 결과:${NC}"
sqlite3 AICC.db "SELECT feedback_id, severity, sentiment, category, SUBSTR(summary, 1, 100) as summary_preview FROM feedback_analysis WHERE feedback_id = 13;" 2>/dev/null || echo "분석 결과 없음"
echo ""

echo -e "${GREEN}피드백 #14 분석 결과:${NC}"
sqlite3 AICC.db "SELECT feedback_id, severity, sentiment, category, SUBSTR(summary, 1, 100) as summary_preview FROM feedback_analysis WHERE feedback_id = 14;" 2>/dev/null || echo "분석 결과 없음"
echo ""

# 원본 피드백 내용 확인
echo -e "${GREEN}피드백 #13 원본 내용:${NC}"
sqlite3 AICC.db "SELECT SUBSTR(content, 1, 200) FROM feedback WHERE feedback_id = 13;" 2>/dev/null
echo ""

echo -e "${GREEN}피드백 #14 원본 내용:${NC}"
sqlite3 AICC.db "SELECT SUBSTR(content, 1, 200) FROM feedback WHERE feedback_id = 14;" 2>/dev/null
echo ""

# 재분석 옵션
echo -e "${YELLOW}재분석을 원하시면 아래 명령어를 실행하세요:${NC}"
echo ""
echo "curl -X POST http://127.0.0.1:8001/analysis/13"
echo "curl -X POST http://127.0.0.1:8001/analysis/14"
echo ""

