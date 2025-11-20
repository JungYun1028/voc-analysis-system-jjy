from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .app import models
from .app.database import Base, engine
from .app.routers import analysis, chat, feedback

Base.metadata.create_all(bind=engine)

APP_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))

app = FastAPI(
    title="AICC 고객 상담 & 피드백 수집",
    description="AI 상담과 피드백 등록을 단일 화면에서 제공하는 시스템",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
app.include_router(chat.router)
app.include_router(feedback.router)
app.include_router(analysis.router)


@app.get("/", response_class=HTMLResponse, tags=["ui"])
def render_ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/feedback-form", response_class=HTMLResponse, tags=["ui"])
def render_feedback_form(request: Request):
    """고객 피드백 등록 페이지"""
    return templates.TemplateResponse("feedback.html", {"request": request})

