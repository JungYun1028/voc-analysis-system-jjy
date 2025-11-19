#!/usr/bin/env python3
"""
모든 피드백을 자동으로 분석하는 스크립트
"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3
import requests
import json
from time import sleep

# FastAPI 서버 URL (로컬에서 실행 중이어야 함)
API_BASE_URL = "http://127.0.0.1:8001"


def get_all_feedback_ids():
    """AICC.db에서 분석되지 않은 피드백 ID 목록 가져오기"""
    conn = sqlite3.connect(PROJECT_ROOT / "AICC.db")
    cursor = conn.cursor()
    
    # 분석이 완료되지 않은 피드백만 조회
    cursor.execute("""
        SELECT f.feedback_id 
        FROM feedback f
        LEFT JOIN feedback_analysis a ON f.feedback_id = a.feedback_id
        WHERE a.analysis_id IS NULL
          AND f.deleted_at IS NULL
        ORDER BY f.feedback_id
    """)
    
    feedback_ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return feedback_ids


def analyze_feedback(feedback_id: int) -> dict:
    """특정 피드백을 분석하는 API 호출"""
    url = f"{API_BASE_URL}/analysis/{feedback_id}"
    try:
        response = requests.post(url, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ 피드백 {feedback_id} 분석 실패: {e}")
        return None


def main():
    print("🔍 분석할 피드백 찾는 중...")
    feedback_ids = get_all_feedback_ids()
    
    if not feedback_ids:
        print("✅ 분석할 피드백이 없습니다. 모든 피드백이 이미 분석되었습니다.")
        return
    
    print(f"📊 총 {len(feedback_ids)}개의 피드백을 분석합니다.\n")
    
    success_count = 0
    fail_count = 0
    
    for idx, feedback_id in enumerate(feedback_ids, 1):
        print(f"[{idx}/{len(feedback_ids)}] 피드백 #{feedback_id} 분석 중...", end=" ")
        
        result = analyze_feedback(feedback_id)
        
        if result:
            sentiment = result.get("sentiment", "N/A")
            severity = result.get("severity", "N/A")
            print(f"✅ 완료 (감정: {sentiment}, 심각도: {severity})")
            success_count += 1
        else:
            print("❌ 실패")
            fail_count += 1
        
        # API 부하 방지를 위한 짧은 대기
        sleep(0.5)
    
    print(f"\n📈 분석 완료!")
    print(f"   ✅ 성공: {success_count}개")
    print(f"   ❌ 실패: {fail_count}개")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  사용자에 의해 중단되었습니다.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        sys.exit(1)

