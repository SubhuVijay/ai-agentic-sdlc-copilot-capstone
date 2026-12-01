# Agentic SDLC — Lane Street Library hold shelf

GitHub Copilot workspace for a library hold shelf. Open this folder in Visual Studio. Custom agents, prompt files, instructions, and one shared skill run the lifecycle. The sample application in `src/holdshelf` is the desk tool already in use. The story in `docs/user-story.md` adds the long-waiting holds view on top of it, after each SDLC step is approved.

## How a step runs

```mermaid
flowchart LR
    U[You] --> O[orchestrator]
    O -->|handoff or prompt| R[requirements]
    O -->|handoff or prompt| A[architect]
    O -->|handoff or prompt| D[design-reviewer]
    O -->|handoff or prompt| P[planner]
    O -->|handoff or prompt| I[implementer]
    O -->|handoff or prompt| C[code-reviewer]
    O -->|handoff or prompt| V[verifier]
    O -->|handoff or prompt| L[release]
    O -->|handoff or prompt| T[tracker]
    R & A & D & P & I & C & V & L -->|step-start / step-end| S[(runs/)]
    T -->|report| S
    R & A & D & P & I & C & V & L & T -->|Return to orchestrator| O
```

`orchestrator` checks which files exist in `artifacts/` and names the active step. It has no edit tool, so it cannot write the step files. It records your approvals with `scripts/sdlc_run.py`. You continue with that step's handoff button or its `/` prompt. The step agent reads only the files its step needs, does one step, records its time and token usage, and returns a status. The next step starts after you approve.

Visual Studio does not spawn subagents. Selecting the handoff, or running the prompt, is how the step agent gets the chat. In Copilot CLI and VS Code, `orchestrator` can also call the step agent with the `agent` tool.

| Step | Custom agent | Prompt | Outcome |
| --- | --- | --- | --- |
| Status | `orchestrator` | `/sdlc-status` | Which step is next, and the current run |
| 1. Requirements | `requirements` | `/requirements` | `artifacts/requirements.md` |
| 2. Architecture | `architect` | `/architecture` | `artifacts/architecture.md` |
| 3. Design review | `design-reviewer` | `/design-review` | `artifacts/design-review.md` |
| 4. Implementation plan | `planner` | `/implementation-plan` | `artifacts/impl-plan.md` |
| 5. Implementation | `implementer` | `/implementation T1` | Code under `src/` and `tests/` |
| 6. Review | `code-reviewer` | `/code-review` | `artifacts/code-review.md` |
| 7. Verify | `verifier` | `/verify` | `artifacts/verification-report.md` |
| 8. Pull request | `release` | `/pull-request` | `artifacts/pull-request.md` and `CHANGELOG.md` |
| Metrics | `tracker` | `/sdlc-metrics` | `runs/<run>/summary.md`: summary, time taken, and tokens per agent |

The incoming story is [docs/user-story.md](docs/user-story.md).

## Copilot files

| Copilot feature | Path | What it does here |
| --- | --- | --- |
| Custom instructions | [.github/copilot-instructions.md](.github/copilot-instructions.md) | Short gate list loaded in every chat |
| Path-specific instructions | [.github/instructions](.github/instructions) | Secrets, implementation rules, and artifact shape |
| Custom agents | [.github/agents](.github/agents) | `orchestrator`, `tracker`, and one agent per step. Each holds only its tools, handoffs, and write scope. |
| Prompt files | [.github/prompts](.github/prompts) | Slash commands that select the agent for that step |
| Agent skill | [.github/skills/agentic-sdlc/SKILL.md](.github/skills/agentic-sdlc/SKILL.md) | The single procedure: steps, what each reads and writes, run tracking, and every step's rules |
| Hooks | [.github/hooks/sdlc.json](.github/hooks/sdlc.json) | Session status and secret guards in Copilot CLI and Copilot cloud agent |

## Run tracking

Every flow run gets its own folder named by the date and time it started:

```text
runs/2026-11-30_234612/
  state.json     Each agent's status, approval, invocations, summary, time taken, and tokens, plus totals
  events.jsonl   One JSON line per event: run_started, step_started, step_finished, step_approved, ...
  summary.md     Report written by /sdlc-metrics or `python scripts/sdlc_run.py report`
```

- Each step agent runs `python scripts/sdlc_run.py step-start --agent <agent>` first and `step-end --agent <agent> --status <status> --summary "..."` last. `step-end` prints the time taken and token usage, which the agent copies into its status block.
- The first `step-start` creates a run. `python scripts/sdlc_run.py start` begins a fresh one. A `done` Step 8 completes it.
- Copilot does not expose token counts to agents, so usage is estimated as characters / 4 of the files a step reads and writes, and marked `estimated`. To record real numbers from the Copilot usage view, run `/sdlc-metrics architect 12000 input 3000 output`, or `python scripts/sdlc_run.py tokens --agent architect --input-tokens 12000 --output-tokens 3000`. Those figures are marked `reported`.
- `python scripts/sdlc_run.py status` prints the latest run in one screen.

## Open in Visual Studio

1. In this folder, run `git init` if it is not already a repository, then commit when you want Step 1 to have a history. Add a GitHub remote before Step 8 if you want a real pull request.
2. In Visual Studio, use **File > Open > Folder** and pick this folder.
3. Sign in to GitHub Copilot. In **Tools > Options**, search for Copilot and turn on custom instructions, prompt files, and custom agents if any of them are off.
4. Open **Copilot Chat**, switch to **Agent** mode, and select **orchestrator**.
5. Run `/sdlc-status`, then `/requirements`.

### Demo

1. `/requirements`. The `requirements` agent asks the numbered questions. Reply with the answers. It writes `artifacts/requirements.md`. Use **Return to orchestrator** and approve.
2. `/architecture`, review the assumptions, approve.
3. `/design-review`, decide each finding, then run it again with those decisions so `artifacts/architecture.md` is updated.
4. `/implementation-plan`, approve the plan, and name the first free task.
5. `/implementation T1`, then repeat for each task you approve.
6. `/code-review`, `/verify`, then `/pull-request` when you want the pull request.
7. `/sdlc-metrics` at any point for the per-agent summary, time taken, and token usage.

## Hooks

Hook files in `.github/hooks/` run in Copilot CLI and in Copilot cloud agent. Visual Studio does not run them. The same rules are in the instruction files, so they still apply in Visual Studio chat.

| Hook | Behavior |
| --- | --- |
| `sessionStart` | Reports which SDLC artifacts exist, which gate is next, and the current run |
| `preToolUse` | Denies commands that print `.env` or the environment, and file tools aimed at secrets. Asks before force-push, `git reset --hard`, and forced `git clean`. |

The scripts use the Python standard library and the Copilot hook result fields `additionalContext` and `permissionDecision`.

## Layout

```text
artifacts/                        Step markdown, one file per step (outside .github)
runs/<YYYY-MM-DD_HHMMSS>/         State, events, and summary for one flow run
.github/copilot-instructions.md   Repository instructions
.github/instructions/             Path-specific instructions
.github/agents/                   orchestrator, tracker, and one agent per step
.github/prompts/                  One prompt file per step, plus status and metrics
.github/skills/agentic-sdlc/      SKILL.md: the one procedure every agent follows
.github/hooks/                    Hook config and scripts
.github/PULL_REQUEST_TEMPLATE.md  Required pull request sections
.github/workflows/ci.yml          Test workflow
docs/user-story.md                Incoming story: long-waiting holds
config/jira.example.json          Story source template (Jira, Confluence, Word, or file)
scripts/load_user_story.py        Loads that source into docs/user-story.md
scripts/sdlc_run.py               Records run state, events, time taken, and token usage
src/holdshelf/                    Sample app: list holds and mark them picked up
tests/                            Hook, run-tracking, and hold-shelf tests
```

Run the sample app, then open http://127.0.0.1:8765 :

```bash
PYTHONPATH=src python -m holdshelf
```

On PowerShell: `$env:PYTHONPATH = "src"; python -m holdshelf`

CI runs `python -m unittest discover -s tests -v`.

## Checks

```bash
python -m unittest discover -s tests -v
```

## Prerequisites

- Visual Studio 2022 17.14 or later, or Visual Studio 2026, with GitHub Copilot
- Git, and the GitHub CLI (`gh`) if Step 8 should open the pull request from the terminal
- Python 3.9 or newer, available as `python` on Windows and `python3` on the Copilot cloud agent

## Working agreement

- One step at a time. Requirements are not written until you answer the clarifying questions.
- A missing patron phone on the long-waiting view is recorded as `Not Found`.
- Secrets stay out of chat, logs, commits, generated docs, and run summaries.
- Commits and pull requests happen when you ask for them.
