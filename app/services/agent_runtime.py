import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = ROOT / "agents"
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_TAGS_URL = "http://localhost:11434/api/tags"
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")


def _read_prompt(name: str) -> str:
    return (AGENTS_DIR / name).read_text(encoding="utf-8")


def build_orchestrator_prompt(subject: str, session_mode: str, available_minutes: int) -> str:
    base = _read_prompt("orchestrator.md")
    return (
        f"{base}\n\n"
        f"Plan a session for subject: {subject}\n"
        f"Session mode: {session_mode}\n"
        f"Available minutes: {available_minutes}\n"
        f"Be strict about depth and prerequisites.\n"
        f"Return valid JSON with keys: subject, session_mode, topic, why_next, "
        f"prerequisites_to_verify, expected_outputs, test_trigger, revision_plan."
    )


def build_subject_prompt(subject: str, topic: str) -> str:
    base = _read_prompt("subject-mentor.md")
    return (
        f"{base}\n\n"
        f"Subject: {subject}\n"
        f"Topic: {topic}\n"
        f"Return a deep lesson with mechanism, tradeoffs, real-world usage, "
        f"recall questions, and one practical task.\n"
        f"Return valid JSON with keys: subject, topic, prerequisites, deep_explanation, "
        f"mechanism_breakdown, trace, edge_cases, tradeoffs, real_world_usage, "
        f"misconception_checks, cross_topic_links, recall_questions, practical_task. "
        f"Make mechanism_breakdown, trace, edge_cases, tradeoffs, real_world_usage, "
        f"misconception_checks, cross_topic_links, and recall_questions arrays."
    )


def build_examiner_prompt(subject: str, topic: str) -> str:
    base = _read_prompt("examiner.md")
    return (
        f"{base}\n\n"
        f"Subject: {subject}\n"
        f"Topic: {topic}\n"
        f"Return a strict conceptual quiz with follow-up questions and a scoring rubric.\n"
        f"Return valid JSON with keys: subject, topic, questions, grading_rubric. "
        f"Questions must include definition, mechanism trace, edge case, comparison, "
        f"cross-subject connection, debugging scenario, and real-world tradeoff."
    )


def build_practical_prompt(subject: str, topic: str) -> str:
    base = _read_prompt("practical-lab.md")
    return (
        f"{base}\n\n"
        f"Subject: {subject}\n"
        f"Topic: {topic}\n"
        f"Return one serious practical task with evaluation rubric and extension task.\n"
        f"Return valid JSON with keys: subject, topic, task_statement, expected_skill, "
        f"rubric, failure_scenario, real_world_variant, extension_task."
    )


def ollama_status(model: str = DEFAULT_MODEL) -> dict:
    try:
        with urllib.request.urlopen(OLLAMA_TAGS_URL, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            models = [item.get("name", "") for item in data.get("models", [])]
            return {
                "reachable": True,
                "configured_model": model,
                "installed_models": models,
                "model_ready": any(item == model or item.startswith(f"{model}:") for item in models),
            }
    except urllib.error.URLError:
        return {
            "reachable": False,
            "configured_model": model,
            "installed_models": [],
            "model_ready": False,
        }


def call_ollama(prompt: str, model: str = DEFAULT_MODEL, json_mode: bool = True) -> str:
    request_body = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_ctx": 8192
        }
    }
    if json_mode:
        request_body["format"] = "json"

    payload = json.dumps(
        request_body
    ).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data.get("response", "").strip()
    except urllib.error.URLError:
        return (
            "Ollama is not reachable. Start Ollama locally and pull a model, then retry. "
            "Until then, this endpoint cannot generate agent output."
        )
