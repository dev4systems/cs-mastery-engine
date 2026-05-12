# Deep CS Learning Agent

This repository is a blueprint for building a serious CS learning agent system for deep conceptual mastery, practical skill, and repeated testing.

It now includes a local FastAPI app with:

- structured multi-agent prompts
- seeded CS roadmap
- SQLite progress tracking
- local dashboard UI
- Ollama integration for free local inference

## Run Locally

Install Ollama, then pull the configured model:

```powershell
.\scripts\install-ollama.ps1
```

Start the app:

```powershell
.\scripts\start.ps1
```

Open:

```text
http://127.0.0.1:8000
```

Check the backend:

```powershell
.\scripts\check.ps1
```

The default model can be changed with:

```powershell
$env:OLLAMA_MODEL = "your-model-name"
```

The starter default is `qwen2.5:3b` because it is more likely to run comfortably on a 16 GB RAM machine while other apps are open. For stronger answers, close heavy apps and use:

```powershell
$env:OLLAMA_MODEL = "qwen2.5:7b"
ollama pull qwen2.5:7b
.\scripts\start.ps1
```

## Recommendation

Do not build one monolithic agent for everything.

Build a **hub-and-spoke system**:

- One **orchestrator agent** controls roadmap, pacing, revision, and subject switching.
- One **subject mentor agent** per major subject goes deep into that domain.
- One shared **examiner agent** tests conceptual depth, debugging ability, and real-world judgment.
- One shared **practical lab agent** turns theory into terminal tasks, design tasks, SQL tasks, Linux tasks, coding drills, and mini-project work.

This gives you both:

- depth inside each subject
- consistency across the whole preparation system

## Why This Is Better Than One Agent

A single agent for all topics tends to:

- stay broad instead of deep
- forget your weak areas
- mix beginner and advanced explanations badly
- give shallow quizzes
- lose standards across subjects

A structured multi-agent system is better because:

- each subject can maintain deeper subtopic maps
- the examiner can stay strict and independent
- the orchestrator can track coverage and revision
- practical work can be separated from explanation work

## Core Design

Use these roles:

1. `orchestrator`
2. `subject-mentor`
3. `examiner`
4. `practical-lab`

For subjects, start with:

- DSA
- OOP and design
- OS and Linux
- COA
- DBMS and SQL
- Computer Networks
- Compiler Design and TOC
- Software Engineering
- AI and ML

Later add:

- Deep Learning
- Neural Networks
- Distributed Systems
- System Design
- Security
- Data Engineering

## Learning Standard

For every concept, the system should force all of these:

1. Definition
2. Intuition
3. Internal working
4. Tradeoffs
5. Edge cases
6. Implementation details
7. Real-world usage
8. Interview-style conceptual questions
9. Practical exercises
10. Revision and retest

If a topic does not pass all 10, it is not complete.

## Daily Flow

Recommended schedule:

- Session 1: deep learning of one concept cluster
- Session 2: testing, recall, debugging, and practical work

You can run testing once or twice daily. That matches your goal.

Suggested loop:

1. Learn one topic deeply
2. Answer conceptual checks from memory
3. Do one practical task
4. Take a short strict quiz
5. Log weak points
6. Revisit weak points after 1 day, 3 days, 7 days, and 14 days

## Files

- [docs/architecture.md](C:\Users\DELL\Documents\New project\docs\architecture.md)
- [docs/daily-workflow.md](C:\Users\DELL\Documents\New project\docs\daily-workflow.md)
- [curriculum/master-roadmap.md](C:\Users\DELL\Documents\New project\curriculum\master-roadmap.md)
- [agents/orchestrator.md](C:\Users\DELL\Documents\New project\agents\orchestrator.md)
- [agents/subject-mentor.md](C:\Users\DELL\Documents\New project\agents\subject-mentor.md)
- [agents/examiner.md](C:\Users\DELL\Documents\New project\agents\examiner.md)
- [agents/practical-lab.md](C:\Users\DELL\Documents\New project\agents\practical-lab.md)

## Best First Build

If you want to build this fast, do it in 3 phases:

### Phase 1

Prompt-only system:

- use these prompt files
- maintain progress in markdown or JSON
- manually run the agents with an LLM

### Phase 2

Add memory and tracking:

- topic completion states
- weakness log
- spaced repetition queue
- quiz history
- practical task history

### Phase 3

Add automation:

- subject routing
- difficulty adaptation
- automatic retests
- interview mode
- project mode

## Important Rule

You already know the top layer. So do **not** study like a total beginner.

Instead, restart from scratch with **compressed foundations and uncompromising depth**:

- rebuild fundamentals cleanly
- move quickly through what you already know
- slow down on internal mechanisms, failure modes, and real-world usage

That is the right approach for your goal.
