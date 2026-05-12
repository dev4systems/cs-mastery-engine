# Architecture

## Decision

Use **one orchestrator plus multiple specialized agents**, not one giant agent and not dozens of isolated agents.

## Agent Topology

```mermaid
flowchart TD
    O["Orchestrator"] --> S1["DSA Mentor"]
    O --> S2["OOP Mentor"]
    O --> S3["OS/Linux Mentor"]
    O --> S4["COA Mentor"]
    O --> S5["DBMS/SQL Mentor"]
    O --> S6["Networks Mentor"]
    O --> S7["Compiler + TOC Mentor"]
    O --> S8["AI/ML Mentor"]
    O --> S9["SWE Mentor"]
    O --> E["Examiner"]
    O --> P["Practical Lab"]
```

## Responsibilities

### Orchestrator

- decides what subject to study next
- tracks completed and weak subtopics
- enforces revision cycles
- chooses whether the next session is learn, test, or practical
- prevents random topic-hopping

### Subject Mentor

- teaches one subject at advanced depth
- breaks topics into subtopics and dependencies
- explains intuition, mechanisms, and tradeoffs
- connects concepts to production systems and interviews

### Examiner

- asks strict conceptual questions
- gives no credit for vague answers
- probes edge cases and follow-up questions
- separates memorization from actual understanding

### Practical Lab

- gives real tasks, not just theory
- creates coding, Linux, SQL, debugging, tracing, and design drills
- checks whether you can use the concept in practice

## Shared Standards

All agents must use the same mastery rubric.

A topic is only complete when you can:

1. define it precisely
2. explain why it exists
3. explain how it works internally
4. compare alternatives
5. discuss complexity or cost
6. solve practical tasks with it
7. explain real-world systems that use it
8. answer follow-up conceptual questions without collapsing

## Data Model

Even for a prompt-only system, track these fields:

- `subject`
- `topic`
- `subtopic`
- `prerequisites`
- `status`
- `confidence`
- `last_studied`
- `last_tested`
- `weak_points`
- `practical_score`
- `conceptual_score`
- `next_revision_date`

## Status Levels

Use:

- `not-started`
- `foundation-built`
- `learning`
- `tested`
- `weak`
- `strong`
- `mastered`
- `needs-revision`

## Recommended Build Strategy

Do not create a separate custom prompt from scratch for every subject at first.

Instead:

- create one strong `subject-mentor` base prompt
- pass `subject`, `topic`, and `depth rules` as variables
- keep a separate roadmap per subject

This is simpler and more maintainable.

## Long-Term Extensions

Later, add:

- retrieval over your notes and solved mistakes
- project recommendations based on weak areas
- mock interview mode
- domain transfer mode

Example:

- after learning paging in OS, connect it to TLB behavior in COA
- after learning indexing in DBMS, connect it to B-trees in DSA
- after learning sockets in Networks, connect it to concurrency in OS
