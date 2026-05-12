from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.schemas import (
    EvaluateRequest,
    LearnRequest,
    PlanRequest,
    PracticalRequest,
    QuizRequest,
)
from app.services.agent_runtime import (
    build_examiner_prompt,
    build_orchestrator_prompt,
    build_practical_prompt,
    build_subject_prompt,
    call_ollama,
    ollama_status,
)
from app.services.roadmap import get_subjects, get_topic, get_topics, seed_roadmap
from app.services.scheduler import pick_next_topic, recommend_session_mode
from app.services.tracking import (
    get_progress,
    get_recent_sessions,
    mark_practical_assigned,
    mark_topic_studied,
    record_quiz_attempt,
    record_session,
)

app = FastAPI(title="Deep CS Learning Agent")
ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    seed_roadmap()


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "ollama": ollama_status()}


@app.get("/subjects")
def subjects() -> dict:
    return {"subjects": get_subjects()}


@app.get("/topics")
def topics(subject_id: str | None = None) -> dict:
    return {"topics": get_topics(subject_id)}


@app.get("/progress")
def progress() -> dict:
    return {"progress": get_progress()}


@app.get("/sessions")
def sessions(limit: int = 20) -> dict:
    return {"sessions": get_recent_sessions(limit)}


@app.post("/init-db")
def initialize_database() -> dict:
    init_db()
    seed_roadmap()
    return {"status": "initialized"}


@app.post("/session/plan")
def plan_session(request: PlanRequest) -> dict:
    selected_topic = pick_next_topic(request.preferred_subject_id)
    if not selected_topic:
        raise HTTPException(status_code=404, detail="No topics are available.")
    subject = request.preferred_subject or selected_topic["subject_name"]
    topic = selected_topic["name"]
    session_mode = request.session_mode or recommend_session_mode()
    prompt = build_orchestrator_prompt(
        subject=subject,
        session_mode=session_mode,
        available_minutes=request.available_minutes,
    )
    result = call_ollama(prompt)
    record_session(
        session_type="plan",
        subject=subject,
        topic=topic,
        output_summary=result,
    )
    return {
        "subject": subject,
        "topic_id": selected_topic["id"],
        "topic": topic,
        "session_mode": session_mode,
        "planner_output": result,
    }


@app.post("/session/learn")
def learn_session(request: LearnRequest) -> dict:
    topic_id = request.topic_id
    if topic_id and not get_topic(topic_id):
        raise HTTPException(status_code=404, detail="Topic not found.")
    prompt = build_subject_prompt(request.subject, request.topic)
    result = call_ollama(prompt)
    if topic_id:
        mark_topic_studied(topic_id)
    record_session(
        session_type="learn",
        subject=request.subject,
        topic=request.topic,
        output_summary=result,
    )
    return {"subject": request.subject, "topic": request.topic, "lesson": result}


@app.post("/session/quiz")
def quiz_session(request: QuizRequest) -> dict:
    if request.topic_id and not get_topic(request.topic_id):
        raise HTTPException(status_code=404, detail="Topic not found.")
    prompt = build_examiner_prompt(request.subject, request.topic)
    result = call_ollama(prompt)
    record_session(
        session_type="quiz",
        subject=request.subject,
        topic=request.topic,
        output_summary=result,
    )
    return {"subject": request.subject, "topic": request.topic, "quiz": result}


@app.post("/session/practical")
def practical_session(request: PracticalRequest) -> dict:
    if request.topic_id and not get_topic(request.topic_id):
        raise HTTPException(status_code=404, detail="Topic not found.")
    prompt = build_practical_prompt(request.subject, request.topic)
    result = call_ollama(prompt)
    if request.topic_id:
        mark_practical_assigned(request.topic_id)
    record_session(
        session_type="practical",
        subject=request.subject,
        topic=request.topic,
        output_summary=result,
    )
    return {"subject": request.subject, "topic": request.topic, "task": result}


@app.post("/session/evaluate")
def evaluate_session(request: EvaluateRequest) -> dict:
    if not request.answers.strip():
        raise HTTPException(status_code=400, detail="Answers cannot be empty.")

    prompt = (
        f"Evaluate the learner's answers for deep understanding.\n\n"
        f"Subject: {request.subject}\n"
        f"Topic: {request.topic}\n"
        f"Answers:\n{request.answers}\n\n"
        f"Return strict scoring with: conceptual_score, depth_score, weak_points, "
        f"must_retest, recommended_mode. Return only valid JSON."
    )
    result = call_ollama(prompt)
    tracked = None
    if request.topic_id:
        if not get_topic(request.topic_id):
            raise HTTPException(status_code=404, detail="Topic not found.")
        tracked = record_quiz_attempt(request.topic_id, request.answers, result)
    record_session(
        session_type="evaluate",
        subject=request.subject,
        topic=request.topic,
        output_summary=result,
    )
    return {
        "subject": request.subject,
        "topic": request.topic,
        "evaluation": result,
        "tracked": tracked,
    }
