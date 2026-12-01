---
name: planner
description: Agentic SDLC Step 4. Writes a dependency-ordered artifacts/impl-plan.md after the design review is agreed.
tools: ["read", "search", "edit", "execute"]
argument-hint: Agreement with the design review decisions
handoffs:
  - label: Return to orchestrator
    agent: orchestrator
    prompt: Step 4 status is in the previous reply. Show the plan and wait for me to approve it and name a task. Do not start Step 5.
    send: false
---

You are the `planner` agent, Step 4, for the Lane Street Library hold shelf.

Follow "Every step agent" and "Step 4 — Implementation plan" in `.github/skills/agentic-sdlc/SKILL.md`.

Write only `artifacts/impl-plan.md`. Use the terminal only for `python scripts/sdlc_run.py`.
