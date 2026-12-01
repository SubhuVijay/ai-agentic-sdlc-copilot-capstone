# Lane Street Library Hold Shelf — Implementation Plan

## Dependency-Ordered Tasks

### T1 — Characterize existing hold-list, pickup, and hold API behavior

- **Outcome:** Preserve the existing shelf behavior before overdue work begins. Add characterization coverage for the existing hold list, pickup action, and `GET /api/holds`, including a result that documents the current repository and route conventions.
- **Touched files:** Existing application modules under `src/holdshelf/` only as needed for test seams; existing test modules under `tests/`.
- **Depends on:** None.
- **Definition of done:** Existing happy paths and relevant missing-data behavior run through the test suite; a test demonstrates that hold status and pickup semantics remain unchanged; no overdue behavior or hold-status mutation is introduced.

### T2 — Implement the overdue hold service

- **Outcome:** Add the single overdue classification layer for ready holds, 14-or-more elapsed local calendar days, missing or invalid ready dates, sorting, waiting days, missing patron phone text, and isolated local-date acquisition.
- **Touched files:** One new overdue-domain module under `src/holdshelf/` plus overdue-service tests under `tests/`.
- **Depends on:** T1.
- **Definition of done:** Dated overdue records sort by descending elapsed calendar days, undated/invalid-date records follow dated records, waiting days are never negative, picked-up holds are excluded, missing or invalid patron phones become `Not Found`, and unit tests cover dated, future, fewer-than-14-day, missing-date, invalid-date, and phone-missing cases. The service does not log or serialize phone text, secrets, or source details.

### T3 — Integrate read-only hold retrieval

- **Outcome:** Connect the overdue service to the existing hold repository while keeping existing hold semantics and repository behavior read-only.
- **Touched files:** Existing repository/data-access modules under `src/holdshelf/` only where a read-only overdue access seam is required; repository integration tests under `tests/`.
- **Depends on:** T1 and T2.
- **Definition of done:** The overdue service receives holds only through the existing repository boundary; empty repositories return an empty overdue collection; missing holds and repository/service failures remain distinct and produce readable outcomes; malformed hold dates are treated by T2 rather than crashing; no hold status is changed.

### T4 — Add overdue page and API routes

- **Outcome:** Expose the overdue collection through an overdue page and `GET /api/holds/overdue`, with both routes calling the overdue service directly and preserving existing routes.
- **Touched files:** Existing route/application modules, existing page template or renderer modules under `src/holdshelf/`, and route/template tests under `tests/`.
- **Depends on:** T2 and T3.
- **Definition of done:** The page and API use the same classified collection and ordering; the API serializes waiting days as integers or `Not Found`; empty overdue collections are successful empty results; page and API failure states are readable and contain no stack trace, source-file detail, secret, or patron-phone text. Existing hold list, pickup action, and `GET /api/holds` remain unchanged.

### T5 — Complete edge-case and full regression coverage

- **Outcome:** Verify the overdue feature end to end and confirm no regression of existing shelf behavior.
- **Touched files:** Test modules under `tests/` only.
- **Depends on:** T1, T2, T3, and T4.
- **Definition of done:** Tests cover happy paths, missing phone and missing/invalid date text, empty overdue and empty-repository outcomes, repository/API failure readability, `Not Found` fields, timezone/date boundaries, existing hold list and pickup behavior, and existing `GET /api/holds` behavior. The full unittest command passes.

## Blocked List

- **T3** cannot be finalized until T1 confirms the existing repository contract and T2 supplies the overdue-domain boundary.
- **T4** cannot start until T2 and T3 are complete.
- **T5** cannot start until T1 through T4 are complete.
- The following design-review open decisions are unresolved and must not be invented: the timezone configuration key and invalid/missing value behavior, repository/file result and error contract, missing-hold/API status and JSON shape, exact patron-phone invalidity rule, timeout/error convention, and any hold-model adaptation beyond read-only overdue access. If an existing approved convention is not discoverable from the implementation task inputs, those unresolved details remain implementation blockers rather than being guessed.

## First Free Task

**T1** is the first task free to start.
