# Local Implementation Guide

This is the recommended way to build your system for **free and serious use** on a machine with **16 GB RAM**.

## Decision

Build this locally first.

Use:

- `Ollama` for local model serving
- `Python + FastAPI` for backend orchestration
- `SQLite` for progress, quizzes, and revision tracking
- `simple HTML/JS` or `React` for UI

Do not start with cloud hosting.
Do not start with a complex multi-service architecture.
Do not start with paid APIs.

## Why This Fits 16 GB RAM

With 16 GB RAM, a practical starting point is:

- one quantized local instruct model in the `7B to 8B` range
- or a smaller `3B to 4B` model if latency is too high

This is enough to build:

- deep teaching
- strict quizzes
- practical task generation
- topic routing
- progress tracking

It is not enough for:

- large premium cloud-model quality
- heavy fine-tuning
- advanced local deep learning training

That is acceptable. Your goal right now is a strong learning system, not research training infrastructure.

## What You Are Building

You are building a **local CS mastery app** with 4 roles:

1. `orchestrator`
2. `subject mentor`
3. `examiner`
4. `practical lab`

The system should do these things every day:

1. choose a topic
2. teach it deeply
3. test conceptual understanding
4. give one practical task
5. log mistakes
6. schedule retests

## Recommended Phase Order

Build in this order:

### Phase 1: Single-machine MVP

Features:

- load subject roadmap
- pick daily topic
- generate lesson
- generate quiz
- save quiz result
- save weak points
- schedule revision

### Phase 2: Better Memory

Features:

- per-topic progress states
- weak-point history
- spaced repetition queue
- practical score history
- session history

### Phase 3: Smarter Agent Routing

Features:

- choose learn vs test vs practical automatically
- increase difficulty when you perform well
- force re-learning when depth is weak
- connect subjects through concept links

## Exact Stack

Use this stack:

- backend: `Python 3.11+`
- API: `FastAPI`
- database: `SQLite`
- ORM or DB access: `SQLModel` or `sqlite3`
- local model server: `Ollama`
- frontend:
  - simplest: server-rendered HTML templates
  - better: `React`

If you want the fastest serious build, start with:

- `FastAPI`
- `SQLite`
- minimal web UI

Do not add React on day 1 unless UI is your priority.

## Core Folders

Use this structure:

```text
app/
  api/
  agents/
  services/
  prompts/
  db/
  models/
  scheduler/
data/
  roadmaps/
  sessions/
  exports/
config/
templates/
```

## Database Tables

Create these first:

### `subjects`

- `id`
- `name`
- `description`

### `topics`

- `id`
- `subject_id`
- `name`
- `parent_topic_id`
- `difficulty`
- `prerequisites`

### `progress`

- `id`
- `topic_id`
- `status`
- `confidence`
- `conceptual_score`
- `practical_score`
- `last_studied_at`
- `last_tested_at`
- `next_revision_at`

### `weak_points`

- `id`
- `topic_id`
- `description`
- `source`
- `created_at`
- `resolved`

### `sessions`

- `id`
- `session_type`
- `subject`
- `topic`
- `output_summary`
- `created_at`

### `quiz_attempts`

- `id`
- `topic_id`
- `score`
- `depth_score`
- `mistakes`
- `created_at`

## Endpoints To Build First

Build these APIs first:

### `POST /session/plan`

Input:

- available time
- preferred subject or none

Output:

- session type
- chosen subject
- chosen topic
- prerequisites
- expected outputs

### `POST /session/learn`

Input:

- subject
- topic

Output:

- deep explanation
- mechanism breakdown
- tradeoffs
- real-world usage
- recall questions

### `POST /session/quiz`

Input:

- subject
- topic

Output:

- conceptual questions
- edge-case questions
- follow-up questions
- scoring rubric

### `POST /session/practical`

Input:

- subject
- topic

Output:

- one practical task
- evaluation rubric
- extension task

### `POST /session/evaluate`

Input:

- answers
- topic

Output:

- conceptual score
- depth score
- weak points
- next step

## Prompt System

Use the prompt files already created in `agents/`.

Convert them into runtime prompts:

- system prompt for each role
- structured user input
- structured JSON output

Do not return free-form text only.
Force machine-readable output wherever possible.

## JSON Output Schemas

For the first version, each agent should return JSON-like structures.

### Lesson Output

```json
{
  "subject": "OS",
  "topic": "Processes and Threads",
  "prerequisites": ["CPU scheduling", "address space"],
  "deep_explanation": "...",
  "mechanism_breakdown": ["...", "..."],
  "tradeoffs": ["...", "..."],
  "real_world_usage": ["...", "..."],
  "recall_questions": ["...", "..."],
  "practical_task": "..."
}
```

### Quiz Output

```json
{
  "subject": "DBMS",
  "topic": "Isolation Levels",
  "questions": [
    {
      "type": "conceptual",
      "question": "..."
    }
  ],
  "grading_rubric": ["precision", "mechanism", "tradeoffs"]
}
```

### Evaluation Output

```json
{
  "conceptual_score": 7,
  "depth_score": 5,
  "weak_points": ["confused serializable with repeatable read"],
  "must_retest": true,
  "recommended_mode": "revision"
}
```

## Daily Operating Logic

Use this session selection logic:

1. If a revision is due, do `revision`.
2. Else if a topic is newly started, do `learn`.
3. Else if conceptual score is low, do `test`.
4. Else if practical score is low, do `practical`.
5. Else advance to the next dependent topic.

## First Implementation Sprint

Do these steps in order.

### Step 1

Install tools:

- Python
- Ollama
- Git

### Step 2

Run Ollama locally and pull one model.

Start with one good instruct model only.
Do not pull five models on day 1.

### Step 3

Create the FastAPI backend with:

- topic planner
- lesson generator
- quiz generator
- evaluation route

### Step 4

Create SQLite tables for:

- topics
- progress
- sessions
- weak points

### Step 5

Load your roadmap into the database.

Start with these subjects:

- DSA
- OS/Linux
- DBMS/SQL

Do not add all subjects at once if it slows implementation.

### Step 6

Create the simplest UI possible:

- choose subject
- choose session mode
- show lesson
- show quiz
- submit answers
- show scores

### Step 7

Add spaced repetition scheduling:

- 1 day
- 3 days
- 7 days
- 14 days
- 30 days

### Step 8

Add practical lab generation and practical scoring.

## Seriousness Rules

To keep this system serious, enforce these rules:

1. No topic is complete after one lesson.
2. No topic is marked strong without a quiz.
3. No topic is marked mastered without practical evidence.
4. Vague answers get low scores.
5. If you fail mechanism questions, the system must not advance you.

## What Not To Do

Avoid these mistakes:

- building one giant prompt and calling it an agent
- adding all subjects before core workflow works
- focusing on UI before evaluation works
- using only chat transcripts without saving structured progress
- skipping practical tasks

## Best Subject Launch Order

Implement subject support in this order:

1. DSA
2. OS/Linux
3. DBMS/SQL
4. Networks
5. OOP/design
6. COA
7. Compiler/TOC
8. SWE
9. AI/ML

This order gives the fastest payoff for interview depth and systems understanding.

## Minimum Success Criteria

Version 1 is successful when:

- you can launch a local server
- choose a topic
- get a deep lesson
- take a strict quiz
- save the result
- see the next revision date

That is enough to start using it daily.
