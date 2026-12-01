---
name: agentic-sdlc
description: Runs the Agentic SDLC for the Lane Street Library hold shelf in GitHub Copilot. Use when the user mentions SDLC, the orchestrator, a custom agent, the user story, requirements, architecture, design review, implementation plan, implementation, code review, verification, changelog, pull request, run tracking, time taken, or token usage for this hold shelf.
---

# Agentic SDLC

Custom agents perform the steps. The human approves each step. Commit only when the user asks. This file is the only procedure: every agent reads the shared sections and its own step section.

## Layout

| Path | Contents |
| --- | --- |
| `artifacts/` | Step markdown, one file per step. Only step agents write here. |
| `runs/<YYYY-MM-DD_HHMMSS>/` | One folder per flow run: `state.json`, `events.jsonl`, `summary.md`. Only `scripts/sdlc_run.py` writes here. |
| `docs/user-story.md` | The story input. |
| `.github/agents/` | Agent definitions only. No artifacts. |
| `src/holdshelf/`, `tests/` | Product code and tests. |

## Steps

The active step is the first missing artifact, unless the user names a step. Read only the files in your row.

| Step | Agent | Reads | Writes |
| --- | --- | --- | --- |
| 1 Requirements | `requirements` | `docs/user-story.md` | `artifacts/requirements.md` |
| 2 Architecture | `architect` | `artifacts/requirements.md` | `artifacts/architecture.md` |
| 3 Design review | `design-reviewer` | `artifacts/requirements.md`, `artifacts/architecture.md` | `artifacts/design-review.md`, agreed changes in `artifacts/architecture.md` |
| 4 Implementation plan | `planner` | `artifacts/architecture.md`, `artifacts/design-review.md` | `artifacts/impl-plan.md` |
| 5 Implementation | `implementer` | `artifacts/requirements.md`, `artifacts/architecture.md`, `artifacts/design-review.md`, `artifacts/impl-plan.md`, files the task touches | the named task in `src/` and `tests/` |
| 6 Code review | `code-reviewer` | `artifacts/requirements.md`, `artifacts/impl-plan.md`, changed `src/` and `tests/` files | `artifacts/code-review.md` |
| 7 Verify | `verifier` | `artifacts/requirements.md`, `artifacts/code-review.md` | `artifacts/verification-report.md` |
| 8 Pull request | `release` | `artifacts/requirements.md`, `artifacts/verification-report.md`, `.github/PULL_REQUEST_TEMPLATE.md` | `artifacts/pull-request.md`, `CHANGELOG.md` |
| Metrics | `tracker` | `runs/` through `scripts/sdlc_run.py` | `runs/<run>/summary.md` |

## Every step agent

1. Record the start: `python scripts/sdlc_run.py step-start --agent <agent>`. The implementer adds `--task <id>`.
2. Read this skill and the files in your row. Do not open other artifacts, `runs/`, or unrelated folders. The files on disk are the source of truth, because a handoff starts a fresh request.
3. Check your step's prerequisite. If it is not met, write nothing and finish with `blocked`.
4. Do the step. Write step markdown only to your file in `artifacts/`, and create `artifacts/` if it is missing. Never write step markdown at the repository root or under `.github/`.
5. Record the end: `python scripts/sdlc_run.py step-end --agent <agent> --status <status> --summary "<one sentence>"`. Add `--artifact <path>` for each file you wrote when it is not your row's file, `--read <path>` for extra files you read, `--task <id>` for the implementer, and `--input-tokens N --output-tokens N` only when real counts are known.
6. Do not launch another custom agent, start a later step, or commit unless the user asked.
7. End with only this status block. Copy `time` and `tokens` from the `step-end` output.

```text
step: <number>
agent: <agent name>
status: waiting | done | blocked
artifact: <path or none>
summary: <what was done or asked>
questions: <numbered questions, or none>
blockers: <what stopped the step, or none>
time: <time taken>
tokens: <token usage>
```

`waiting` means questions are open. `done` means the artifact is ready for approval. `blocked` means a prerequisite is missing.

## Run tracking

- A run is one pass through the flow for a story. `step-start` opens a run when none is active. `python scripts/sdlc_run.py start` begins a fresh run and marks the active one `superseded`. A `done` Step 8 completes the run.
- `state.json` holds each agent's status, approval, invocations, summary, time taken, and token usage, plus run totals.
- `events.jsonl` gets one JSON line per event: `run_started`, `step_started`, `step_finished`, `step_approved`, `tokens_reported`, `note`, `run_completed`, `run_superseded`, `run_abandoned`.
- Time taken is wall-clock from `step-start` to `step-end`, summed per agent.
- Copilot does not expose token counts to agents. Usage is estimated as characters / 4 of the files a step reads (this skill, its agent file, `.github/copilot-instructions.md`, its Reads column, and `--read` paths) and writes. Real counts replace the estimate with `python scripts/sdlc_run.py tokens --agent <agent> --input-tokens N --output-tokens N`. Each figure is marked `estimated` or `reported`.
- The estimator only counts files under `artifacts/`, `src/`, `tests/`, `docs/`, `.github/`, and `CHANGELOG.md`, and skips `.env` files. Never put secrets in `--summary` or `--note`.
- Never edit files under `runs/` by hand.

## Orchestrator

`orchestrator` coordinates. It has no edit tool, so it cannot write step files. It runs only `python scripts/sdlc_run.py`.

1. List which files exist in `artifacts/` without opening them, and identify the active step and its prerequisite. Use `python scripts/sdlc_run.py report` as needed to check the recorded run status and approval; artifact existence alone is not evidence of approval. If the prerequisite or approval state is missing or unclear, stop and ask the user. Never infer it.
2. After any step agent returns, report that step's status, artifact path(s), summary, and questions (also include blockers, time, and tokens when supplied), then stop. Do not start or delegate another agent in the same turn.
3. If the agent returns `waiting`, relay its listed questions and stop. Do not approve or advance. After the user answers, delegate only that same step agent to finish the current step, passing the answers; wait for its result. Answers to clarification questions are not approval.
4. A step may be approved only after that step is complete (`done`) and the orchestrator has reported its result. Approval applies only to the current step's completed artifact(s); it never authorizes a later step. Require a new, explicit user statement approving the current artifact(s) after they were reported. Generic “continue,” a broad request to finish the flow, a handoff/button click, or an approval given for an earlier step is not approval.
5. Only after receiving that new, explicit approval, record it with `python scripts/sdlc_run.py approve --step <number>`. Then delegate exactly one next step, with a brief naming that step, the approved artifact paths, and the user's latest answers or named task, and stop. Never record an approval and delegate multiple steps in one turn. For the completed final step, report and stop; there is no next step to delegate.
6. Where the `agent` tool is unavailable, including Visual Studio, after recording the current approval point the user to exactly one next step's handoff or prompt file, then stop. The pointer is not approval and must not imply that another step is already approved.
7. When the user asks to start over on a new story, run `python scripts/sdlc_run.py start`; this does not approve any step.

## Tracker

`tracker` reports run metrics. It reads `runs/` only through `scripts/sdlc_run.py`.

1. Run `python scripts/sdlc_run.py report`. It writes `runs/<run>/summary.md` and prints it.
2. Show the per-agent table: status, approval, invocations, time taken, and input, output, and total tokens with their source. Point out the slowest and the most token-heavy step.
3. When the user gives real token counts for an agent, run `python scripts/sdlc_run.py tokens`, then the report again.
4. Run `start`, `finish`, or `note` only when the user asks.

## Step 1 — Requirements

Prerequisite: none.

1. Run `python scripts/load_user_story.py`. If the user gives a `.docx` path, run `python scripts/load_user_story.py --word <path>` instead. `source` may be `jira`, `confluence`, `word`, or `file`. Do not open `config/jira.local.json` and do not print tokens; the script reads that file. Without a local config, keep the story already in `docs/user-story.md`.
2. Read `docs/user-story.md`. Ask its open questions, plus any question that would change scope, data, or failure behavior. Number them. If the request has no answers, write nothing and finish with `waiting`.
3. When the request includes the answers, write `artifacts/requirements.md` with:
   - Context and goal
   - Functional requirements (`FR-1`, ...)
   - Non-functional requirements (`NFR-1`, ...)
   - Acceptance criteria
   - Error and edge cases: missing files, empty repos, API failures, and `Not Found`
   - Out of scope
   - Decisions taken from the user's answers
4. Finish with `done`.

## Step 2 — Architecture

Prerequisite: `artifacts/requirements.md` exists and the request says the user approved it.

1. Recommend an architecture that satisfies `artifacts/requirements.md` only:
   - A mermaid component diagram
   - Each component and its responsibility
   - The technology choice and why it fits the requirements
   - Data flow from the librarian's action to the API response and the page
   - Where secrets and patron phone numbers are kept out of logs
2. Write it to `artifacts/architecture.md`. List assumptions in their own section and put the open ones in `questions`.
3. When the request contains changes the user asked for, update `artifacts/architecture.md` for those changes only.

Do not review the design, plan tasks, or write product code.

## Step 3 — Design review

Prerequisite: `artifacts/requirements.md` and `artifacts/architecture.md` exist.

1. Review both as a senior reviewer. Identify risks and gaps: missing failure paths, secret leakage, unclear component boundaries, untested `Not Found` cases, and scope the requirements do not include.
2. Give each finding a severity of blocker, should-fix, or note, plus a recommended decision.
3. On a first review, write `artifacts/design-review.md`, finish with `done`, and list the findings that need a decision in `questions`. Record a decision only when the request says the user agreed to it.
4. When the request contains agreed decisions, update `artifacts/architecture.md` for those decisions only, then update `artifacts/design-review.md`.

Do not write an implementation plan or product code.

## Step 4 — Implementation plan

Prerequisite: `artifacts/design-review.md` exists, `artifacts/architecture.md` includes the agreed decisions, and the request says the user agreed to them.

Write `artifacts/impl-plan.md`:

- Order tasks by dependency (`T1`, `T2`, ...).
- For each task, record the outcome, the files it will touch, what it depends on, and the definition of done.
- Add a blocked list: tasks that cannot start until another task finishes.
- Name the first task that is free to start.

Do not write product code.

## Step 5 — Implementation

Prerequisite: `artifacts/impl-plan.md` exists and the request names one approved task. Otherwise ask which task and finish with `blocked`.

1. Implement that task only, following `artifacts/requirements.md`, `artifacts/architecture.md`, and the decisions in `artifacts/design-review.md`.
2. Put application code in `src/` and tests in `tests/`. Extend `src/holdshelf`; do not replace the existing list or pickup action. Do not write a markdown artifact.
3. Validate user input. Keep secrets out of output and logs. Write `Not Found` when the story says a missing phone or date cannot be determined.
4. Handle API failures, a missing hold, and an empty overdue list with a readable result, not an uncaught stack trace.
5. Add tests for the happy path and for the missing-field / `Not Found` cases this task introduces. Run them.
6. Pass each changed file as `--artifact` to `step-end`. Put the files changed and the test result in `summary`.

Do not start another task, code review, or a pull request.

## Step 6 — Code review

Prerequisite: the request identifies approved implementation tasks that are already in the tree.

Review the implementation as a peer. Write `artifacts/code-review.md` with one section per review area. For each area, answer the question, cite the file or test that supports the answer, and mark it pass or fix.

| Review Area | Review Question |
| --- | --- |
| Correctness | Does each component behave as specified in `artifacts/requirements.md`? |
| Security | Are secrets excluded from output? Is user input validated? |
| Error Handling | Are all API failures, missing files, and empty repos handled gracefully? |
| Test Coverage | Do tests cover the happy path AND the 'Not Found' / missing-field edge cases? |
| Code Clarity | Are function names self-explanatory? Is logic easy to follow without comments? |
| DRY Principle | Is there duplicated logic that Copilot can refactor into a shared function? |
| Dependency Safety | Does Copilot flag any known-vulnerable package versions? |

Change product code only for a blocker the request says the user agreed to fix, then update `artifacts/code-review.md`. Do not open a pull request.

## Step 7 — Verify

Prerequisite: `artifacts/code-review.md` exists and the request does not say a blocker is still open.

1. Run the full suite with `python -m unittest discover -s tests -v`. Record the command and the full output.
2. Check the hold shelf against `artifacts/requirements.md`:
   - The existing list and pickup action still behave as they do now.
   - The long-waiting view and `GET /api/holds/overdue` match the approved rules.
   - A missing phone is the text `Not Found` where the requirements require it.
   - Secrets, tokens, and `.env` values are absent.
3. Write `artifacts/verification-report.md` with the command, the pass or fail result, and any content-quality failures.
4. Fix failures that stay inside the approved tasks, re-run, and replace the recorded output. Ask before widening the fix.

Do not open a pull request.

## Step 8 — Pull request

Prerequisite: `artifacts/verification-report.md` records a passing run and the request says the user asked for the pull request.

1. Add an `## [Unreleased]` entry to `CHANGELOG.md` at the repository root for the product changes since `0.1.0`.
2. Write the pull request description to `artifacts/pull-request.md` from `.github/PULL_REQUEST_TEMPLATE.md`, with every section:
   - Summary — 2-3 sentence overview of what was built and why.
   - Changes Made — bulleted list of all files added or modified and the reason.
   - Test Evidence — test output from `artifacts/verification-report.md` or CI on the branch.
   - Known Limitations — out-of-scope requirements and anything marked `Not Found`.
   - Reviewer Checklist — left unticked for the reviewer.
3. On the first call, pass `--artifact artifacts/pull-request.md --artifact CHANGELOG.md` to `step-end` and finish with `waiting`. Do not push.
4. Before committing or pushing, create a feature branch named `feature/<kebab-case-description>`; use `feature/long-waiting-holds` if no feature name is specified. Push to `origin` unless another remote is confirmed, and target `main` unless another base branch is confirmed. Push and open the pull request only when the request says the user confirmed the description, the remote, and the base branch. Use `gh pr create --body-file artifacts/pull-request.md` or the IDE's Git integration. Finish with `done` and the pull request URL.

## Hard stops

- Do not write step markdown at the repository root or under `.github/`. Use `artifacts/`.
- Do not write `artifacts/requirements.md` until the user has answered the clarifying questions.
- Do not write production code before `artifacts/impl-plan.md` exists and the user has named the task.
- Do not invent missing documentation facts. Record `Not Found`.
- Do not print secrets, `.env` values, tokens, or credential file contents.
- Do not skip a gate because a later prompt was run.
- Do not perform a step inside `orchestrator`. Hand it to that step's custom agent.
- Do not start the next step before the user explicitly approves the current completed artifact(s), and the orchestrator records that approval for the current step.
- After any step-agent result, report it and stop; do not chain agents in one turn.
- Generic continuation requests, broad requests to finish the flow, handoffs, and prior-step approvals never authorize a later step.
- If approval or prerequisite state is unclear, stop and ask rather than infer.
