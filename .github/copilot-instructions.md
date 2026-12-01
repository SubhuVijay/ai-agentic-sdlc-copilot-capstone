# Agentic SDLC — Lane Street Library hold shelf

This repository is the GitHub Copilot workspace for the Lane Street Library hold shelf. Copilot custom agents run the delivery lifecycle. The human approves every step. The sample app in `src/holdshelf` already lists holds and marks them picked up. The story adds the long-waiting view on top of it.

Story: `docs/user-story.md`. Procedure for every agent: `.github/skills/agentic-sdlc/SKILL.md`. Step artifacts: `artifacts/`. Run state, events, time taken, and token usage: `runs/`, written only by `scripts/sdlc_run.py`.

## Gates

- Write step markdown only in `artifacts/`, in step order, and only after the previous step is approved. Never write it at the repository root or under `.github/`.
- Ask the clarifying questions and wait for answers before writing `artifacts/requirements.md`.
- Do not write production code before `artifacts/impl-plan.md` exists and the user names the task. Extend `src/holdshelf`. Do not replace the existing list or pickup action.
- Do not skip a gate because a later prompt was run.
- Read only the files your step needs. Do not open `artifacts/` or `runs/` files another step owns unless your step lists them.
- Record unknown facts as `Not Found`.
- Commit, push, and open a pull request only when the user asks.
- Do not print secrets, tokens, `.env` values, or credential-file contents.

In Visual Studio, select `orchestrator` in Copilot Chat or run `/sdlc-status`. Continue each step with its handoff button or its `/` prompt. Run `/sdlc-metrics` for time taken and token usage per agent.
