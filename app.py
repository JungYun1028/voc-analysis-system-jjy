import json
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from openai import OpenAI, OpenAIError

BASE_DIR = Path(__file__).resolve().parent
SECRET_PATH = BASE_DIR / "secret.json"

app = Flask(__name__)


def load_api_key() -> str:
    if not SECRET_PATH.exists():
        raise FileNotFoundError(
            "secret.json 파일을 찾을 수 없습니다. 프로젝트 루트에 배치했는지 확인하세요."
        )

    with SECRET_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    key = data.get("openai_api_key")
    if not key:
        raise KeyError("secret.json 안에서 'openai_api_key'를 찾을 수 없습니다.")

    return key


client = OpenAI(api_key=load_api_key())


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "").strip()
    history = payload.get("history", [])

    if not message:
        return jsonify({"error": "message 값이 필요합니다."}), 400

    messages = [{"role": "system", "content": "You are a helpful AI customer service agent."}]
    for item in history[-6:]:
        role = item.get("role")
        content = item.get("content", "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2,
        )
        ai_message = response.choices[0].message.content
    except OpenAIError as exc:
        return jsonify({"error": f"OpenAI API 호출에 실패했습니다: {exc}"}), 500

    return jsonify({"reply": ai_message})


if __name__ == "__main__":
    app.run(debug=True)

