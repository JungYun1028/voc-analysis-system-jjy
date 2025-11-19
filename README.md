# voc-analysis-system-jjy

## AICC 단일 웹앱 실행 방법

1. 의존성 설치
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. `secret.json` 준비 (프로젝트 루트)
   ```json
   {
     "openai_api_key": "YOUR_OPENAI_KEY"
   }
   ```
   > 이미 `.gitignore` 대상이므로 커밋되지 않습니다.

3. FastAPI 서버 실행
   ```bash
   cd fastapi_app
   uvicorn main:app --reload
   ```
   - 기본 URL: `http://127.0.0.1:8000`
   - 포트가 사용 중이면 `--port 8001` 등으로 변경하세요.

4. 브라우저 사용
   - 고객이 보는 화면에는 **AI 상담 채팅**만 노출됩니다.
   - `/feedback` 엔드포인트는 내부(백오피스)에서만 호출하여 VOC를 적재하도록 설계했습니다.
   - 채팅 세션마다 대화가 요약되어 `feedback` 테이블에 1건씩 저장됩니다(`channel=채팅`, `customer_id=세션ID`).
   - 채팅 시 자동으로 AI 분석이 실행되어 `feedback_analysis` 테이블에 저장되고, JSON 응답에도 포함됩니다.

### API 테스트 방법

**1. 브라우저 개발자 도구**
   - `http://127.0.0.1:8001` 접속
   - F12 (또는 Cmd+Option+I) → Network 탭
   - 채팅 입력 후 `/api/chat` 요청 클릭 → Response 탭에서 JSON 확인

**2. curl 명령어**
   ```bash
   curl -X POST http://127.0.0.1:8001/api/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "배송이 너무 늦어요!",
       "history": []
     }' | python3 -m json.tool
   ```

**3. 테스트 스크립트 실행**
   ```bash
   ./test_chat_api.sh
   ```

**응답 예시:**
   ```json
   {
     "reply": "배송 지연으로 불편을 드려 죄송합니다...",
     "session_id": "abc-123-def",
     "analysis": {
       "sentiment": "negative",
       "summary": "배송 지연에 대한 불만",
       "keywords": "배송,지연,불만",
       "category": "배송",
       "improvement_suggestion": "배송 프로세스 개선",
       "severity": "high"
     }
   }
   ```

### 피드백 CRUD API

다양한 채널(네이버, 쿠팡, 자사몰 등)에서 입력된 피드백을 관리할 수 있는 CRUD API입니다.

#### 1. 생성 (POST `/feedback`)
피드백을 생성하고 **자동으로 AI 분석을 실행**하여 `feedback_analysis` 테이블에 저장합니다.

```bash
POST /feedback
Content-Type: application/json

{
  "customer_id": "cust_1023",
  "content": "배송 지연으로 환불 요청합니다.",
  "channel": "쿠팡",
  "assignee_id": "agent_42"
}
```

응답:
```json
{
  "feedback_id": 7,
  "customer_id": "cust_1023",
  "content": "배송 지연으로 환불 요청합니다.",
  "channel": "쿠팡",
  "assignee_id": "agent_42",
  "created_at": "2025-11-19T12:00:00",
  "updated_at": "2025-11-19T12:00:00",
  "deleted_at": null
}
```

> **참고**: POST 시 자동으로 `analyze_feedback()`가 호출되어 분석 결과가 `feedback_analysis` 테이블에 저장됩니다.

#### 2. 목록 조회 (GET `/feedback`)
페이징 및 필터링을 지원합니다.

```bash
# 전체 목록 조회
GET /feedback?skip=0&limit=100

# 채널별 필터링 (네이버, 쿠팡 등)
GET /feedback?channel=네이버&skip=0&limit=50

# 고객별 필터링
GET /feedback?customer_id=cust_1023

# 삭제된 항목 포함
GET /feedback?include_deleted=true
```

#### 3. 단일 조회 (GET `/feedback/{feedback_id}`)
```bash
GET /feedback/7
```

#### 4. 수정 (PUT `/feedback/{feedback_id}`)
피드백을 수정합니다. `content`가 변경되면 **자동으로 재분석**이 실행됩니다.

```bash
PUT /feedback/7
Content-Type: application/json

{
  "content": "수정된 피드백 내용",
  "assignee_id": "agent_99"
}
```

#### 5. 삭제 (DELETE `/feedback/{feedback_id}`)
Soft Delete 방식으로 삭제합니다.

```bash
DELETE /feedback/7
```

### 터미널에서 테스트하기

**1. 테스트 스크립트 실행 (권장)**
```bash
./test_feedback_api.sh
```
- 모든 CRUD 동작을 자동으로 테스트합니다.

**2. 개별 curl 명령어**

```bash
# 피드백 생성 (네이버 채널)
curl -X POST http://127.0.0.1:8001/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "naver_user_001",
    "content": "배송이 너무 늦어서 불만입니다.",
    "channel": "네이버",
    "assignee_id": "agent_01"
  }' | python3 -m json.tool

# 피드백 생성 (쿠팡 채널)
curl -X POST http://127.0.0.1:8001/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "coupang_user_002",
    "content": "상품이 망가져서 왔어요.",
    "channel": "쿠팡"
  }' | python3 -m json.tool

# 목록 조회
curl "http://127.0.0.1:8001/feedback?skip=0&limit=10" | python3 -m json.tool

# 채널별 필터링
curl "http://127.0.0.1:8001/feedback?channel=네이버&limit=5" | python3 -m json.tool

# 단일 조회
curl "http://127.0.0.1:8001/feedback/1" | python3 -m json.tool

# 수정
curl -X PUT http://127.0.0.1:8001/feedback/1 \
  -H "Content-Type: application/json" \
  -d '{
    "content": "수정된 피드백 내용"
  }' | python3 -m json.tool

# 삭제
curl -X DELETE http://127.0.0.1:8001/feedback/1
```

**3. DB 직접 확인**
```bash
# 피드백 테이블 조회
sqlite3 AICC.db "SELECT feedback_id, customer_id, channel, SUBSTR(content, 1, 50) FROM feedback WHERE deleted_at IS NULL ORDER BY created_at DESC LIMIT 10;"

# 분석 결과 조회
sqlite3 AICC.db "SELECT analysis_id, feedback_id, sentiment, severity, category FROM feedback_analysis ORDER BY created_at DESC LIMIT 10;"
```

### 피드백 AI 분석 (별도 엔드포인트)

- `POST /analysis/{feedback_id}`
  - 특정 피드백을 수동으로 분석할 때 사용합니다.
  - 채팅 세션 종료 시 자동 호출되거나, CRUD API의 POST/PUT에서 자동 실행됩니다.
  - 재호출 시 동일 피드백에 대한 분석이 덮어써집니다.

### 데이터베이스 조회

데이터베이스 파일명: `AICC.db` (프로젝트 루트에 생성됨)

**기본 조회 방법:**
```bash
# SQLite CLI 사용
sqlite3 AICC.db

# 또는 직접 SQL 실행
sqlite3 AICC.db "SELECT * FROM feedback;"
sqlite3 AICC.db "SELECT * FROM feedback_analysis;"
```

**주요 조회 SQL문:**
- `queries.sql` 파일에 다양한 조회 쿼리가 준비되어 있습니다.
- 예시:
  ```sql
  -- 피드백과 분석 결과 조인 조회
  SELECT f.*, a.sentiment, a.summary, a.severity
  FROM feedback f
  LEFT JOIN feedback_analysis a ON f.feedback_id = a.feedback_id
  WHERE f.deleted_at IS NULL;
  ```

### 백엔드 구조

- `fastapi_app/app/database.py` : SQLite (`AICC.db`) + SQLAlchemy 세팅
- `fastapi_app/app/models.py` : `feedback`, `feedback_analysis` 테이블 정의
- `fastapi_app/app/schemas.py` : 요청/응답 스키마 (Pydantic v2)
- `fastapi_app/app/config.py` : `secret.json`에서 OpenAI 키 로드
- `fastapi_app/app/services/analysis.py` : 피드백 AI 분석 로직
- `fastapi_app/app/routers/chat.py` : AICC 챗봇 API (`POST /api/chat`)
- `fastapi_app/app/routers/feedback.py` : 피드백 등록 API (`POST /feedback`)
- `fastapi_app/app/routers/analysis.py` : 피드백 분석 API (`POST /analysis/{feedback_id}`)
- `fastapi_app/templates/index.html` + `fastapi_app/static/*` : 단일 웹페이지 UI
- `queries.sql` : 데이터베이스 조회용 SQL문 모음