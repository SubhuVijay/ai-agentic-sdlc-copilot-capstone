#!/usr/bin/env python3
"""Record state, events, time taken, and token usage for each Agentic SDLC run.

Each run lives in runs/<YYYY-MM-DD_HHMMSS>/ with state.json, events.jsonl, and
summary.md. Copilot does not expose token counts to agents, so usage is
estimated from the characters a step reads and writes unless real counts are
passed in with --input-tokens and --output-tokens.

Usage:
  python scripts/sdlc_run.py start [--note TEXT]
  python scripts/sdlc_run.py step-start --agent AGENT [--task ID]
  python scripts/sdlc_run.py step-end --agent AGENT --status STATUS --summary TEXT
        [--task ID] [--artifact PATH ...] [--read PATH ...]
        [--input-tokens N] [--output-tokens N]
  python scripts/sdlc_run.py approve --step N [--note TEXT]
  python scripts/sdlc_run.py tokens --agent AGENT --input-tokens N --output-tokens N
  python scripts/sdlc_run.py note --agent AGENT --message TEXT
  python scripts/sdlc_run.py finish [--status completed|abandoned]
  python scripts/sdlc_run.py status
  python scripts/sdlc_run.py report
"""

import argparse
import json
import math
import os
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = "runs"
SKILL = ".github/skills/agentic-sdlc/SKILL.md"
INSTRUCTIONS = ".github/copilot-instructions.md"
CHARS_PER_TOKEN = 4
SUMMARY_LIMIT = 500
ESTIMATE_PREFIXES = ("artifacts/", "src/", "tests/", "docs/", ".github/", "CHANGELOG.md")
END_STATUSES = ("waiting", "done", "blocked")
CONSOLE_SAFE = str.maketrans({"—": "-", "–": "-", "…": "...", "‘": "'", "’": "'", "“": '"', "”": '"'})


@dataclass(frozen=True)
class Step:
    number: int
    name: str
    agent: str
    artifact: Optional[str]
    reads: tuple

    @property
    def label(self) -> str:
        return f"Step {self.number} — {self.name}"


STEPS = (
    Step(1, "Requirements", "requirements", "artifacts/requirements.md", ("docs/user-story.md",)),
    Step(2, "Architecture", "architect", "artifacts/architecture.md", ("artifacts/requirements.md",)),
    Step(
        3,
        "Design review",
        "design-reviewer",
        "artifacts/design-review.md",
        ("artifacts/requirements.md", "artifacts/architecture.md"),
    ),
    Step(
        4,
        "Implementation plan",
        "planner",
        "artifacts/impl-plan.md",
        ("artifacts/architecture.md", "artifacts/design-review.md"),
    ),
    Step(
        5,
        "Implementation",
        "implementer",
        None,
        (
            "artifacts/requirements.md",
            "artifacts/architecture.md",
            "artifacts/design-review.md",
            "artifacts/impl-plan.md",
        ),
    ),
    Step(
        6,
        "Code review",
        "code-reviewer",
        "artifacts/code-review.md",
        ("artifacts/requirements.md", "artifacts/impl-plan.md"),
    ),
    Step(
        7,
        "Verify",
        "verifier",
        "artifacts/verification-report.md",
        ("artifacts/requirements.md", "artifacts/code-review.md"),
    ),
    Step(
        8,
        "Pull request",
        "release",
        "artifacts/pull-request.md",
        (
            "artifacts/requirements.md",
            "artifacts/verification-report.md",
            ".github/PULL_REQUEST_TEMPLATE.md",
            "CHANGELOG.md",
        ),
    ),
)
BY_AGENT = {step.agent: step for step in STEPS}
BY_NUMBER = {step.number: step for step in STEPS}


def now() -> datetime:
    return datetime.now().astimezone()


def iso(moment: datetime) -> str:
    return moment.isoformat(timespec="seconds")


# Run store


def run_dirs(root: Path) -> List[Path]:
    base = root / RUNS_DIR
    if not base.is_dir():
        return []
    return sorted(path for path in base.iterdir() if (path / "state.json").is_file())


def latest_run(root: Path) -> Optional[Path]:
    dirs = run_dirs(root)
    return dirs[-1] if dirs else None


def load_state(run_dir: Path) -> dict:
    return json.loads((run_dir / "state.json").read_text(encoding="utf-8"))


def save_state(run_dir: Path, state: dict) -> None:
    refresh_totals(state)
    target = run_dir / "state.json"
    temporary = run_dir / "state.json.tmp"
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, target)


def append_event(run_dir: Path, state: dict, kind: str, **fields) -> None:
    event = {"ts": iso(now()), "run_id": state["run_id"], "type": kind}
    event.update({key: value for key, value in fields.items() if value is not None})
    with (run_dir / "events.jsonl").open("a", encoding="utf-8") as events:
        events.write(json.dumps(event) + "\n")


def start_run(root: Path, note: Optional[str] = None) -> Path:
    previous = latest_run(root)
    if previous is not None:
        state = load_state(previous)
        if state["status"] == "active":
            close_run(previous, state, "superseded")

    moment = now()
    base = root / RUNS_DIR
    base.mkdir(parents=True, exist_ok=True)
    run_id = moment.strftime("%Y-%m-%d_%H%M%S")
    run_dir = base / run_id
    suffix = 2
    while run_dir.exists():
        run_dir = base / f"{run_id}-{suffix}"
        suffix += 1
    run_dir.mkdir()

    state = {
        "run_id": run_dir.name,
        "status": "active",
        "started_at": iso(moment),
        "finished_at": None,
        "current_step": None,
        "steps": {},
    }
    save_state(run_dir, state)
    append_event(run_dir, state, "run_started", note=clip(note))
    return run_dir


def active_run(root: Path) -> Path:
    latest = latest_run(root)
    if latest is not None and load_state(latest)["status"] == "active":
        return latest
    return start_run(root)


def recorded_run(root: Path) -> Path:
    return latest_run(root) or start_run(root)


def close_run(run_dir: Path, state: dict, status: str) -> None:
    state["status"] = status
    state["finished_at"] = iso(now())
    save_state(run_dir, state)
    append_event(run_dir, state, f"run_{status}")


# Step records


def step_entry(state: dict, step: Step) -> dict:
    return state["steps"].setdefault(
        step.agent,
        {
            "step": step.number,
            "name": step.name,
            "status": "not started",
            "approved": False,
            "invocations": [],
        },
    )


def open_invocation(entry: dict, task: Optional[str]) -> Optional[dict]:
    running = [item for item in entry["invocations"] if item["status"] == "running"]
    for item in reversed(running):
        if task is None or item.get("task") == task:
            return item
    return None


def start_step(root: Path, agent: str, task: Optional[str] = None) -> Path:
    step = BY_AGENT[agent]
    run_dir = active_run(root)
    state = load_state(run_dir)
    entry = step_entry(state, step)
    for item in entry["invocations"]:
        if item["status"] == "running":
            item["status"] = "interrupted"
    entry["invocations"].append(
        {
            "task": task,
            "started_at": iso(now()),
            "finished_at": None,
            "duration_seconds": None,
            "status": "running",
            "summary": None,
            "artifacts": [],
            "tokens": None,
        }
    )
    entry["status"] = "running"
    state["current_step"] = step.number
    save_state(run_dir, state)
    append_event(run_dir, state, "step_started", step=step.number, agent=agent, task=task)
    return run_dir


def end_step(
    root: Path,
    agent: str,
    status: str,
    summary: str,
    task: Optional[str] = None,
    artifacts: Iterable[str] = (),
    reads: Iterable[str] = (),
    input_tokens: Optional[int] = None,
    output_tokens: Optional[int] = None,
) -> dict:
    step = BY_AGENT[agent]
    run_dir = active_run(root)
    state = load_state(run_dir)
    entry = step_entry(state, step)
    finished = now()
    invocation = open_invocation(entry, task)
    if invocation is None:
        invocation = {"task": task, "started_at": None, "timing": "missing step-start"}
        entry["invocations"].append(invocation)

    outputs = list(artifacts) or ([step.artifact] if step.artifact else [])
    started = invocation.get("started_at")
    invocation.update(
        {
            "finished_at": iso(finished),
            "duration_seconds": round((finished - datetime.fromisoformat(started)).total_seconds(), 1)
            if started
            else None,
            "status": status,
            "summary": clip(summary),
            "artifacts": outputs,
            "tokens": token_usage(root, step, outputs, reads, input_tokens, output_tokens),
        }
    )
    entry["status"] = status
    state["current_step"] = step.number
    save_state(run_dir, state)
    append_event(
        run_dir,
        state,
        "step_finished",
        step=step.number,
        agent=agent,
        task=task,
        status=status,
        duration_seconds=invocation["duration_seconds"],
        tokens=invocation["tokens"],
        summary=invocation["summary"],
    )
    if step.number == STEPS[-1].number and status == "done":
        close_run(run_dir, state, "completed")
    return invocation


def approve_step(root: Path, number: int, note: Optional[str] = None) -> None:
    step = BY_NUMBER[number]
    run_dir = recorded_run(root)
    state = load_state(run_dir)
    step_entry(state, step)["approved"] = True
    save_state(run_dir, state)
    append_event(run_dir, state, "step_approved", step=number, agent=step.agent, note=clip(note))


def report_tokens(root: Path, agent: str, input_tokens: int, output_tokens: int) -> None:
    step = BY_AGENT[agent]
    run_dir = recorded_run(root)
    state = load_state(run_dir)
    finished = [item for item in step_entry(state, step)["invocations"] if item.get("finished_at")]
    if not finished:
        raise ValueError(f"{agent} has no finished invocation in run {state['run_id']}.")
    finished[-1]["tokens"] = reported_tokens(input_tokens, output_tokens)
    save_state(run_dir, state)
    append_event(run_dir, state, "tokens_reported", step=step.number, agent=agent, tokens=finished[-1]["tokens"])


def add_note(root: Path, agent: str, message: str) -> None:
    run_dir = recorded_run(root)
    state = load_state(run_dir)
    append_event(run_dir, state, "note", agent=agent, message=clip(message))


# Token usage


def reported_tokens(input_tokens: Optional[int], output_tokens: Optional[int]) -> dict:
    incoming = input_tokens or 0
    outgoing = output_tokens or 0
    return {"input": incoming, "output": outgoing, "total": incoming + outgoing, "source": "reported"}


def token_usage(
    root: Path,
    step: Step,
    outputs: Iterable[str],
    reads: Iterable[str],
    input_tokens: Optional[int],
    output_tokens: Optional[int],
) -> dict:
    if input_tokens is not None or output_tokens is not None:
        return reported_tokens(input_tokens, output_tokens)
    inputs = (SKILL, INSTRUCTIONS, f".github/agents/{step.agent}.agent.md", *step.reads, *reads)
    incoming = estimate_tokens(root, inputs)
    outgoing = estimate_tokens(root, outputs)
    return {"input": incoming, "output": outgoing, "total": incoming + outgoing, "source": "estimated"}


def estimate_tokens(root: Path, paths: Iterable[str]) -> int:
    characters = sum(countable_characters(root, path) for path in dict.fromkeys(paths))
    return math.ceil(characters / CHARS_PER_TOKEN)


def countable_characters(root: Path, relative: str) -> int:
    base = root.resolve()
    path = (base / relative).resolve()
    try:
        inside = path.relative_to(base).as_posix()
    except ValueError:
        return 0
    if not inside.startswith(ESTIMATE_PREFIXES) or path.name.startswith(".env") or not path.is_file():
        return 0
    return len(path.read_text(encoding="utf-8", errors="replace"))


# Totals and report


def refresh_totals(state: dict) -> None:
    run_duration = 0.0
    run_tokens = {"input": 0, "output": 0, "total": 0}
    for entry in state["steps"].values():
        finished = [item for item in entry["invocations"] if item.get("finished_at")]
        duration = sum(item["duration_seconds"] or 0 for item in finished)
        tokens = [item["tokens"] for item in finished if item.get("tokens")]
        sources = {usage["source"] for usage in tokens}
        entry["duration_seconds"] = round(duration, 1)
        entry["tokens"] = {
            "input": sum(usage["input"] for usage in tokens),
            "output": sum(usage["output"] for usage in tokens),
            "total": sum(usage["total"] for usage in tokens),
            "source": sources.pop() if len(sources) == 1 else ("mixed" if sources else None),
        }
        run_duration += duration
        for key in run_tokens:
            run_tokens[key] += entry["tokens"][key]
    state["totals"] = {"duration_seconds": round(run_duration, 1), "tokens": run_tokens}


def format_duration(seconds: Optional[float]) -> str:
    if seconds is None:
        return "n/a"
    whole = int(round(seconds))
    hours, remainder = divmod(whole, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}h {minutes:02d}m"
    if minutes:
        return f"{minutes}m {secs:02d}s"
    return f"{secs}s"


def render_report(state: dict) -> str:
    entries = sorted(state["steps"].items(), key=lambda pair: pair[1]["step"])
    lines = [
        f"# SDLC run {state['run_id']}",
        "",
        f"- Status: {state['status']}",
        f"- Started: {state['started_at']}",
        f"- Finished: {state['finished_at'] or 'n/a'}",
        "",
        "Token counts marked `estimated` are characters / 4 of the files each step reads and writes. "
        "Replace them with real counts using `python scripts/sdlc_run.py tokens`.",
        "",
        "| Step | Agent | Status | Approved | Invocations | Time taken | Input tokens | Output tokens | Total tokens | Token source |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for agent, entry in entries:
        tokens = entry.get("tokens") or {}
        lines.append(
            f"| {entry['step']} {entry['name']} | `{agent}` | {entry['status']} | "
            f"{'yes' if entry['approved'] else 'no'} | {len(entry['invocations'])} | "
            f"{format_duration(entry.get('duration_seconds'))} | {tokens.get('input', 0):,} | "
            f"{tokens.get('output', 0):,} | {tokens.get('total', 0):,} | {tokens.get('source') or 'n/a'} |"
        )
    totals = state.get("totals") or {"duration_seconds": 0, "tokens": {"input": 0, "output": 0, "total": 0}}
    lines.append(
        f"| **Total** | | | | {sum(len(entry['invocations']) for _, entry in entries)} | "
        f"{format_duration(totals['duration_seconds'])} | {totals['tokens']['input']:,} | "
        f"{totals['tokens']['output']:,} | {totals['tokens']['total']:,} | |"
    )
    lines += ["", "## Summaries"]
    for agent, entry in entries:
        lines += ["", f"### Step {entry['step']} — {entry['name']} (`{agent}`)", ""]
        for item in entry["invocations"]:
            task = f" {item['task']}" if item.get("task") else ""
            summary = item.get("summary") or "no summary recorded"
            lines.append(
                f"- {item.get('finished_at') or item.get('started_at')}{task}: {item['status']}, "
                f"{format_duration(item.get('duration_seconds'))} — {summary}"
            )
    return "\n".join(lines) + "\n"


def write_report(root: Path) -> Path:
    run_dir = latest_run(root)
    if run_dir is None:
        raise ValueError("No run recorded yet. A step agent starts one with step-start.")
    path = run_dir / "summary.md"
    path.write_text(render_report(load_state(run_dir)), encoding="utf-8")
    return path


def status_text(root: Path) -> str:
    run_dir = latest_run(root)
    if run_dir is None:
        return "No run recorded yet."
    state = load_state(run_dir)
    lines = [f"Run {state['run_id']}: {state['status']} ({RUNS_DIR}/{state['run_id']}/state.json)"]
    for step in STEPS:
        entry = state["steps"].get(step.agent)
        if entry is None:
            lines.append(f"- {step.label} ({step.agent}): not started")
            continue
        tokens = entry.get("tokens") or {}
        lines.append(
            f"- {step.label} ({step.agent}): {entry['status']}, approved={'yes' if entry['approved'] else 'no'}, "
            f"time {format_duration(entry.get('duration_seconds'))}, "
            f"tokens {tokens.get('total', 0):,} ({tokens.get('source') or 'n/a'})"
        )
    return "\n".join(lines)


def say(text: str) -> None:
    print(text.translate(CONSOLE_SAFE))


def clip(text: Optional[str]) -> Optional[str]:
    if text is None:
        return None
    flat = " ".join(text.split())
    return flat if len(flat) <= SUMMARY_LIMIT else flat[: SUMMARY_LIMIT - 1] + "…"


# CLI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track Agentic SDLC runs.")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    agents = sorted(BY_AGENT)

    start = commands.add_parser("start", help="Begin a new run and supersede the active one.")
    start.add_argument("--note")

    step_start = commands.add_parser("step-start", help="Record that an agent started its step.")
    step_start.add_argument("--agent", required=True, choices=agents)
    step_start.add_argument("--task")

    step_end = commands.add_parser("step-end", help="Record status, summary, time, and tokens.")
    step_end.add_argument("--agent", required=True, choices=agents)
    step_end.add_argument("--status", required=True, choices=END_STATUSES)
    step_end.add_argument("--summary", required=True)
    step_end.add_argument("--task")
    step_end.add_argument("--artifact", action="append", default=[])
    step_end.add_argument("--read", action="append", default=[])
    step_end.add_argument("--input-tokens", type=int)
    step_end.add_argument("--output-tokens", type=int)

    approve = commands.add_parser("approve", help="Record the user's approval of a step.")
    approve.add_argument("--step", required=True, type=int, choices=sorted(BY_NUMBER))
    approve.add_argument("--note")

    tokens = commands.add_parser("tokens", help="Replace the last estimate with real token counts.")
    tokens.add_argument("--agent", required=True, choices=agents)
    tokens.add_argument("--input-tokens", required=True, type=int)
    tokens.add_argument("--output-tokens", required=True, type=int)

    note = commands.add_parser("note", help="Append a free-form event.")
    note.add_argument("--agent", required=True, choices=agents + ["orchestrator", "tracker"])
    note.add_argument("--message", required=True)

    finish = commands.add_parser("finish", help="Close the active run.")
    finish.add_argument("--status", default="completed", choices=("completed", "abandoned"))

    commands.add_parser("status", help="Print the latest run.")
    commands.add_parser("report", help="Write and print runs/<run>/summary.md.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    args = build_parser().parse_args(argv)
    root = args.root
    try:
        if args.command == "start":
            say(f"Started run {start_run(root, args.note).name}.")
        elif args.command == "step-start":
            run_dir = start_step(root, args.agent, args.task)
            say(f"Recorded start of {BY_AGENT[args.agent].label} in {RUNS_DIR}/{run_dir.name}.")
        elif args.command == "step-end":
            invocation = end_step(
                root,
                args.agent,
                args.status,
                args.summary,
                args.task,
                args.artifact,
                args.read,
                args.input_tokens,
                args.output_tokens,
            )
            usage = invocation["tokens"]
            say(
                f"time: {format_duration(invocation['duration_seconds'])}\n"
                f"tokens: {usage['total']:,} (input {usage['input']:,}, output {usage['output']:,}, {usage['source']})"
            )
        elif args.command == "approve":
            approve_step(root, args.step, args.note)
            say(f"Recorded approval of {BY_NUMBER[args.step].label}.")
        elif args.command == "tokens":
            report_tokens(root, args.agent, args.input_tokens, args.output_tokens)
            say(f"Recorded reported token counts for {args.agent}.")
        elif args.command == "note":
            add_note(root, args.agent, args.message)
            say("Recorded note.")
        elif args.command == "finish":
            run_dir = latest_run(root)
            if run_dir is None or load_state(run_dir)["status"] != "active":
                raise ValueError("No active run to finish.")
            close_run(run_dir, load_state(run_dir), args.status)
            say(f"Run {run_dir.name} is {args.status}.")
        elif args.command == "status":
            say(status_text(root))
        elif args.command == "report":
            path = write_report(root)
            say(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"sdlc_run: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
