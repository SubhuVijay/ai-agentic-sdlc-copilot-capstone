# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Overdue hold-shelf view and `GET /api/holds/overdue` endpoint for identifying ready holds beyond the pickup window, including waiting-day counts and `Not Found` phone values.
- KAN-15 overdue behavior: a 14-calendar-day inclusive threshold, `Not Found` fallback for missing or malformed ready dates and patron phones, deterministic dated-first ordering, and coverage for exactly 14 days and future-dated holds.
- Positive-integer pickup-window validation, empty-result handling, retry/error feedback, and acceptance coverage while preserving existing list and pickup behavior.
- Run tracking: `scripts/sdlc_run.py` writes `runs/<YYYY-MM-DD_HHMMSS>/state.json`, `events.jsonl`, and `summary.md` for each flow run, with each agent's summary, time taken, and estimated or reported token usage.
- `tracker` custom agent and `/sdlc-metrics` prompt for the per-agent run report.

### Changed

- Step artifacts moved from `.github/agents/<agent>/artifacts/` to a root `artifacts/` folder.
- The eight step guides merged into the single `.github/skills/agentic-sdlc/SKILL.md`, which lists what each step reads and writes. Agent and prompt files now hold only their tools, handoffs, and write scope, and refer to the skill.
- The `sessionStart` hook reads step paths from `scripts/sdlc_run.py` and reports the current run.
- Corrected overdue implementation and the static overdue control to use the approved 14-day default and strict inclusive local-calendar-date window.

## [0.1.0] - 2026-11-17

### Added

- Agentic SDLC workspace for the Lane Street Library hold shelf capstone in GitHub Copilot: orchestrator and step custom agents, prompt files, custom instructions, the `agentic-sdlc` skill, and hooks.
- Hook tests for the SDLC status report, destructive-command guard, and secret-file guard.
