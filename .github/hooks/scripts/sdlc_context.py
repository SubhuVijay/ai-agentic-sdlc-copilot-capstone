#!/usr/bin/env python3
"""sessionStart hook: report which Agentic SDLC artifacts exist and the current run."""

import sys
from pathlib import Path

from hook_io import run, session_context

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from sdlc_run import RUNS_DIR, SKILL, STEPS, latest_run, load_state  # noqa: E402

PLANNING_STEPS = tuple(step for step in STEPS if step.number <= 4)


def gate_report(root: Path) -> str:
    lines = ["Agentic SDLC gate status:"]
    next_step = None
    for step in PLANNING_STEPS:
        present = (root / step.artifact).is_file()
        state = "present" if present else "missing"
        lines.append(f"- {step.label}: {state} ({step.artifact})")
        if not present and next_step is None:
            next_step = step.label
    if next_step is None:
        lines.append(
            "Planning gates are present. Continue from the approved task in "
            "artifacts/impl-plan.md, then code review, verification, and the pull request."
        )
    else:
        lines.append(f"Next gate: {next_step}. Wait for human approval before advancing.")
    story = root / "docs" / "user-story.md"
    story_state = "present" if story.is_file() else "missing"
    lines.append(f"Story input: {story_state} (docs/user-story.md).")
    lines.append(run_line(root))
    lines.append(f"Procedure: {SKILL}.")
    lines.append("Orchestrator: the orchestrator agent delegates one step, then waits for approval.")
    lines.append("Agents: .github/agents/. Artifacts: artifacts/.")
    return "\n".join(lines)


def run_line(root: Path) -> str:
    latest = latest_run(root)
    if latest is None:
        return f"Run tracking: no run recorded yet. The first step-start creates one in {RUNS_DIR}/."
    state = load_state(latest)
    return f"Run tracking: {state['run_id']} is {state['status']} ({RUNS_DIR}/{state['run_id']}/state.json)."


def handle(payload: dict) -> dict:
    root = Path(payload.get("cwd") or Path.cwd())
    return session_context(gate_report(root))


if __name__ == "__main__":
    run(handle)
