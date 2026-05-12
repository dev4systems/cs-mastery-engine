from pydantic import BaseModel, Field


class PlanRequest(BaseModel):
    available_minutes: int = Field(default=60, ge=15, le=240)
    preferred_subject: str | None = None
    preferred_subject_id: str | None = None
    session_mode: str | None = None


class LearnRequest(BaseModel):
    subject: str
    topic: str
    topic_id: str | None = None


class QuizRequest(BaseModel):
    subject: str
    topic: str
    topic_id: str | None = None


class PracticalRequest(BaseModel):
    subject: str
    topic: str
    topic_id: str | None = None


class EvaluateRequest(BaseModel):
    subject: str
    topic: str
    answers: str
    topic_id: str | None = None
