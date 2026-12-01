---
name: sdlc-status
description: Show which Agentic SDLC artifacts exist, the current run, and which custom agent runs next.
agent: orchestrator
---

List each file in the Steps table of `.github/skills/agentic-sdlc/SKILL.md` as present or missing without opening it. Run `python scripts/sdlc_run.py status`. Name the active step and its custom agent, and stop. Do not call another agent and do not write a file.
