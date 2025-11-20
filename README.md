# AICC 고객 상담 & 피드백 분석 시스템

AI 기반 고객 상담 채팅과 피드백 분석을 통합한 웹 애플리케이션입니다.

## 📋 목차

- [기능 소개](#기능-소개)
- [시작하기](#시작하기)
- [API 문서](#api-문서)
- [데이터베이스](#데이터베이스)
- [주요 기능](#주요-기능)

## 🚀 기능 소개

- **AI 상담 채팅**: OpenAI GPT 모델을 활용한 실시간 고객 상담
- **피드백 등록 폼**: React + Tailwind로 구현된 직관적인 피드백 입력 인터페이스
- **피드백 자동 분석**: LLM 기반 감정 분석, 요약, 키워드 추출, 심각도 평가
- **분석 결과 시각화**: 분석 결과를 카드 형태로 시각적으로 표시
- **응대문 자동 생성**: 피드백 분석 시 고객 응대문 자동 생성
- **Slack 알림**: Critical 심각도 피드백 자동 알림
- **다중 채널 지원**: 네이버, 쿠팡 등 다양한 채널의 피드백 통합 관리

## 🏁 시작하기

### 1. 사전 요구사항

- Python 3.8 이상
- OpenAI API Key
- (선택) Slack Webhook URL (Critical 알림용)

### 2. 설치

```bash
# 1. 가상환경 생성 및 활성화
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2. 의존성 설치
pip install -r requirements.txt
```

### 3. 설정 파일 준비

프로젝트 루트에 `secret.json` 파일을 생성합니다:

```json
{
  "openai_api_key": "YOUR_OPENAI_API_KEY",
  "slack_webhook_url": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
}
```

> **참고:** `secret.json`은 `.gitignore`에 포함되어 있어 Git에 커밋되지 않습니다.
> 
> **Slack 알림 설정 (선택사항):**
> - `severity='critical'`인 피드백 분석 결과가 자동으로 Slack으로 전송됩니다.
> - Slack Webhook URL이 없어도 시스템은 정상 동작합니다 (알림만 전송되지 않음).
> - Slack Webhook URL 생성 방법: Slack 앱 → Incoming Webhooks → 새 Webhook 추가

### 4. 서버 실행

```bash
# 프로젝트 루트에서 실행 (중요!)
uvicorn fastapi_app.main:app --reload --port 8001
```

- 기본 URL: `http://127.0.0.1:8001`
- 포트가 사용 중이면 `--port 8002` 등으로 변경하세요.
- ⚠️ `fastapi_app` 디렉토리 안에서 실행하면 안 됩니다!

### 5. 접속

- **메인 페이지 (AI 상담)**: `http://127.0.0.1:8001`
- **피드백 등록 페이지**: `http://127.0.0.1:8001/feedback-form`
- **Swagger API 문서**: `http://127.0.0.1:8001/docs`
- **ReDoc API 문서**: `http://127.0.0.1:8001/redoc`

## 📚 API 문서

### Chat API (`/api`)

#### `POST /api/chat`
AI 상담사와 대화합니다.

**Request Body:**
```json
{
  "session_id": "optional-session-id",
  "message": "고객 메시지",
  "history": [
    {"role": "user", "content": "이전 메시지"},
    {"role": "assistant", "content": "AI 응답"}
  ]
}
```

**Response:**
```json
{
  "reply": "AI 응답",
  "session_id": "생성된-또는-전달된-세션-ID"
}
```

#### `POST /api/chat/end-session`
채팅 세션을 종료하고 피드백을 분석합니다.

**Request Body:**
```json
{
  "session_id": "세션-ID"
}
```

**Response:**
```json
{
  "feedback_id": 1,
  "analysis": {
    "sentiment": "negative",
    "summary": "요약 내용",
    "keywords": "키워드1, 키워드2",
    "category": "서비스",
    "improvement_suggestion": "개선 제안",
    "severity": "high",
    "response_template": "생성된 응대문"
  }
}
```

### Feedback API (`/feedback`)

#### `POST /feedback`
신규 고객 피드백을 등록하고 자동으로 AI 분석을 실행합니다.

**Request Body:**
```json
{
  "customer_id": "customer_001",
  "content": "피드백 내용",
  "channel": "네이버",
  "assignee_id": "담당자-ID (선택)"
}
```

**Response:** `201 Created`
```json
{
  "feedback_id": 1,
  "customer_id": "customer_001",
  "content": "피드백 내용",
  "channel": "네이버",
  "assignee_id": null,
  "created_at": "2025-01-20T10:00:00",
  "updated_at": "2025-01-20T10:00:00",
  "deleted_at": null,
  "analysis": {
    "sentiment": "negative",
    "summary": "요약 내용",
    "keywords": "키워드1, 키워드2",
    "category": "서비스",
    "improvement_suggestion": "개선 제안",
    "severity": "high",
    "response_template": "생성된 응대문"
  }
}
```

#### `GET /feedback`
피드백 목록을 조회합니다. 페이징 및 필터링을 지원합니다.

**Query Parameters:**
- `skip` (int, 기본값: 0): 건너뛸 개수
- `limit` (int, 기본값: 100, 최대: 1000): 조회할 개수
- `channel` (string, 선택): 채널 필터 (예: 네이버, 쿠팡)
- `customer_id` (string, 선택): 고객 ID 필터
- `include_deleted` (bool, 기본값: false): 삭제된 항목 포함 여부

**Response:** `200 OK`
```json
[
  {
    "feedback_id": 1,
    "customer_id": "customer_001",
    "content": "피드백 내용",
    "channel": "네이버",
    "assignee_id": null,
    "created_at": "2025-01-20T10:00:00",
    "updated_at": "2025-01-20T10:00:00",
    "deleted_at": null
  }
]
```

#### `GET /feedback/{feedback_id}`
특정 피드백을 조회합니다.

**Response:** `200 OK`
```json
{
  "feedback_id": 1,
  "customer_id": "customer_001",
  "content": "피드백 내용",
  "channel": "네이버",
  "assignee_id": null,
  "created_at": "2025-01-20T10:00:00",
  "updated_at": "2025-01-20T10:00:00",
  "deleted_at": null
}
```

#### `PUT /feedback/{feedback_id}`
피드백을 수정합니다. `content`가 변경되면 자동으로 재분석이 실행됩니다.

**Request Body:**
```json
{
  "customer_id": "customer_001 (선택)",
  "content": "수정된 피드백 내용 (선택)",
  "channel": "쿠팡 (선택)",
  "assignee_id": "담당자-ID (선택)"
}
```

**Response:** `200 OK`
```json
{
  "feedback_id": 1,
  "customer_id": "customer_001",
  "content": "수정된 피드백 내용",
  "channel": "쿠팡",
  "assignee_id": null,
  "created_at": "2025-01-20T10:00:00",
  "updated_at": "2025-01-20T10:05:00",
  "deleted_at": null
}
```

#### `DELETE /feedback/{feedback_id}`
피드백을 삭제합니다 (Soft Delete).

**Response:** `204 No Content`

### Analysis API (`/analysis`)

#### `POST /analysis/{feedback_id}`
특정 피드백을 분석하여 `feedback_analysis` 테이블에 저장합니다. 이미 분석이 있으면 덮어씁니다.

**Response:** `200 OK`
```json
{
  "analysis_id": 1,
  "feedback_id": 1,
  "sentiment": "negative",
  "summary": "요약 내용",
  "keywords": "키워드1, 키워드2",
  "category": "서비스",
  "improvement_suggestion": "개선 제안",
  "severity": "high",
  "response_template": "생성된 응대문",
  "created_at": "2025-01-20T10:00:00"
}
```

## 🗄️ 데이터베이스

### 데이터베이스 파일

- 파일명: `AICC.db` (프로젝트 루트에 자동 생성)
- 형식: SQLite

### 테이블 구조

#### `feedback`
고객 피드백 정보를 저장합니다.

| 컬럼 | 타입 | 설명 |
|------|------|------|
| feedback_id | INTEGER | 기본 키 |
| customer_id | VARCHAR(64) | 고객 ID |
| content | TEXT | 피드백 내용 |
| channel | VARCHAR(30) | 채널 (네이버, 쿠팡, 자사몰 등) |
| assignee_id | VARCHAR(64) | 담당자 ID (선택) |
| created_at | DATETIME | 생성 일시 |
| updated_at | DATETIME | 수정 일시 |
| deleted_at | DATETIME | 삭제 일시 (Soft Delete) |

#### `feedback_analysis`
AI 분석 결과를 저장합니다.

| 컬럼 | 타입 | 설명 |
|------|------|------|
| analysis_id | INTEGER | 기본 키 |
| feedback_id | INTEGER | 피드백 ID (외래 키) |
| sentiment | VARCHAR(20) | 감정 (positive/negative/neutral) |
| summary | TEXT | AI 요약 내용 |
| keywords | VARCHAR(255) | 주요 키워드 (쉼표 구분) |
| category | VARCHAR(50) | 카테고리 (제품/배송/서비스) |
| improvement_suggestion | TEXT | 개선 제안 |
| severity | VARCHAR(20) | 심각도 (low/medium/high/critical) |
| response_template | TEXT | LLM이 생성한 응대문 템플릿 |
| created_at | DATETIME | 분석 일시 |

### 데이터베이스 조회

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

**응대문 확인:**
```bash
# API로 확인
curl -X GET "http://127.0.0.1:8001/feedback/1" | python3 -m json.tool

# 데이터베이스에서 직접 확인
sqlite3 AICC.db "SELECT feedback_id, response_template, severity FROM feedback_analysis WHERE response_template IS NOT NULL;"
```

## ✨ 주요 기능

### 1. AI 피드백 분석

피드백 생성 시 자동으로 다음 분석을 수행합니다:

- **감정 분석**: positive, negative, neutral
- **요약**: 2문장 이내 한국어 요약
- **키워드 추출**: 3-5개의 주요 키워드
- **카테고리 분류**: 제품, 배송, 서비스
- **개선 제안**: 구체적인 개선 방안 제시
- **심각도 평가**: low, medium, high, critical
- **응대문 생성**: 전문적이고 공감적인 고객 응대문 자동 생성

### 2. 심각도 평가 기준

- **critical**: 법적 분쟁 위험, 소비자고소원/공정거래위원회 신고 언급, 심각한 안전사고, 대량 환불 요청, 명시적 고소/소송 의사 표현
- **high**: 강한 불만, 환불/교환 요청, 서비스 중단 위협, 부정적 리뷰 작성 의사 표현
- **medium**: 보통 수준의 불만이나 개선 요청
- **low**: 경미한 불편사항이나 건의사항

### 3. Slack 알림

`severity='critical'`인 피드백 분석 결과가 자동으로 Slack으로 전송됩니다.

**알림 내용:**
- 피드백 ID, 고객 ID, 채널
- 감정, 심각도
- 요약, 키워드, 카테고리
- 개선 제안
- 생성된 응대문

### 4. 응대문 자동 생성

피드백 분석 시 LLM이 자동으로 고객 응대문(`response_template`)을 생성합니다.

- 감정, 내용, 심각도를 고려하여 전문적이고 공감적인 응대문 작성
- 생성된 응대문은 `feedback_analysis` 테이블에 저장
- API 응답에 포함되어 확인 가능
- `severity='critical'`인 경우 Slack 알림에도 포함

## 🧪 테스트 예시

### 피드백 생성 및 분석 확인

```bash
# 1. 새 피드백 생성 (자동으로 분석 및 응대문 생성됨)
curl -X POST "http://127.0.0.1:8001/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "customer_001",
    "content": "배송이 너무 늦어서 불만입니다. 환불 요청합니다.",
    "channel": "네이버"
  }' | python3 -m json.tool

# 2. 생성된 응대문 확인
curl -X GET "http://127.0.0.1:8001/feedback/1" | python3 -m json.tool
# → analysis.response_template에 LLM이 생성한 응대문이 포함됨
```

### 채팅 세션 테스트

```bash
# 1. 채팅 시작
curl -X POST "http://127.0.0.1:8001/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "제품이 불량이에요"
  }' | python3 -m json.tool

# 2. 세션 종료 및 분석
curl -X POST "http://127.0.0.1:8001/api/chat/end-session" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "위에서 받은 session_id"
  }' | python3 -m json.tool
```

### 피드백 폼 사용

브라우저에서 `http://127.0.0.1:8001/feedback-form`에 접속하여:

1. **피드백 입력**: 고객 ID, 채널, 피드백 내용을 입력합니다
2. **자동 분석**: "피드백 등록 및 분석" 버튼을 클릭하면 자동으로 AI 분석이 실행됩니다
3. **결과 확인**: 분석 결과가 카드 형태로 표시됩니다:
   - 심각도 배지 (critical/high/medium/low)
   - 감정 분석 (긍정적/부정적/중립적)
   - 요약, 키워드, 카테고리
   - 개선 제안
   - 생성된 응대문

## 📝 프로젝트 구조

```
voc-analysis-system-jjy/
├── fastapi_app/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── chat.py          # 채팅 API
│   │   │   ├── feedback.py      # 피드백 CRUD API
│   │   │   └── analysis.py      # 분석 API
│   │   ├── services/
│   │   │   ├── analysis.py              # AI 분석 서비스
│   │   │   ├── feedback_analysis.py     # 피드백 분석 공통 함수
│   │   │   └── slack_notification.py    # Slack 알림 서비스
│   │   ├── models.py            # SQLAlchemy 모델
│   │   ├── schemas.py           # Pydantic 스키마
│   │   ├── database.py          # 데이터베이스 설정
│   │   └── config.py            # 설정 관리
│   ├── static/                  # 정적 파일 (CSS, JS)
│   │   ├── FeedbackForm.jsx     # React 피드백 폼 컴포넌트
│   │   ├── app.js               # 채팅 앱 JavaScript
│   │   └── styles.css           # 스타일시트
│   ├── templates/               # HTML 템플릿
│   │   ├── index.html           # AI 상담 채팅 페이지
│   │   └── feedback.html       # 피드백 등록 페이지 (React + Tailwind)
│   └── main.py                  # FastAPI 앱 진입점
├── .venv/                       # 가상환경 (gitignore)
├── AICC.db                      # SQLite 데이터베이스 (gitignore)
├── secret.json                  # API 키 설정 (gitignore)
├── requirements.txt             # Python 의존성
├── queries.sql                  # 데이터베이스 조회 쿼리
└── README.md                    # 이 파일
```

## 🔧 개발 정보

- **백엔드 프레임워크**: FastAPI
- **프론트엔드**: React 18 (CDN), Tailwind CSS
- **데이터베이스**: SQLite (SQLAlchemy ORM)
- **AI 모델**: OpenAI GPT-4o-mini
- **서버**: Uvicorn

## 📄 라이선스

이 프로젝트는 개인/내부 사용을 위한 것입니다.
