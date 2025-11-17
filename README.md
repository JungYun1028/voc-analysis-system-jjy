# voc-analysis-system-jjy

## AICC 데모 실행 방법

1. 의존성 설치
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. `secret.json` 파일 구성
   ```json
   {
     "openai_api_key": "YOUR_OPENAI_KEY"
   }
   ```
   > 이미 `.gitignore` 대상이므로 커밋되지 않습니다.

3. 서버 실행
   ```bash
   flask --app app run
   ```
   또는
   ```bash
   python app.py
   ```

4. 테스트 URL  
   브라우저에서 `http://127.0.0.1:5000` 접속 후 고객 메시지를 입력하면 AI 상담사와 대화할 수 있습니다.