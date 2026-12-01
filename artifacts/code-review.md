# Code Review — Lane Street Library Hold Shelf

## Correctness — FIX

- `src/holdshelf/overdue.py` uses a strict `waiting_days <= days` exclusion and its default is 7 days. This does not implement FR-2/FR-3: an exactly 14-calendar-day dated hold must be included and the default threshold must be 14.
- `src/holdshelf/overdue.py` skips missing or malformed `readySince` values. FR-4/FR-5 require them to be included with `waitingDays: "Not Found"`. `test_missing_and_malformed_dates_are_excluded` in `tests/test_holdshelf.py` codifies the conflicting behavior.
- FR-7 requires dated overdue records before invalid/missing-date records, ordered longest wait first. The current service neither includes missing/invalid records nor sorts dated records.
- Characterization coverage in `tests/test_holdshelf.py` preserves the existing repository shape, ready/picked-up states, pickup transitions, and `GET /api/holds` envelope/payload; `src/holdshelf/catalog.py` and `src/holdshelf/server.py` show no T1 production-code mutation.

## Security — PASS

- `validate_days` in `src/holdshelf/overdue.py` and the duplicate-parameter check in `src/holdshelf/server.py` reject blank, non-integer, non-positive, and repeated `days` values with a 400 response.
- The HTTP handler in `src/holdshelf/server.py` does not emit stack traces and suppresses access logs. Malformed-date warnings in `src/holdshelf/overdue.py` contain no patron phone, credential, token, or source detail.
- Existing hold-list behavior retains `null` for a missing phone, while the overdue service maps a missing phone value to `Not Found`; tests demonstrate both behaviors in `tests/test_holdshelf.py`.

## Error Handling — FIX

- Missing holds, duplicate/already-picked-up holds, invalid days, unknown routes, and unknown pickup IDs have explicit readable responses in `src/holdshelf/server.py`, with coverage in `tests/test_holdshelf.py`.
- Empty catalogs and empty overdue collections return `{"holds": []}` successfully, covered by `test_empty_success_and_empty_catalog`.
- Missing and malformed `readySince` values are not handled gracefully as required: `src/holdshelf/overdue.py` omits and warns instead of including a record with `waitingDays: "Not Found"`.
- Missing repository-file handling is outside the current in-memory `Catalog`; no file-based repository or repository-failure contract is implemented or changed to review.

## Test Coverage — FIX

- `tests/test_holdshelf.py` characterizes the seeded hold shape, pickup mutation semantics, existing list API, health, unknown routes, missing hold, missing phone, and empty catalog.
- It lacks exactly-14-day coverage, descending dated-date sorting, missing/invalid-date inclusion with `waitingDays: "Not Found"`, and future-date non-negative waiting coverage.
- `test_missing_and_malformed_dates_are_excluded` asserts behavior contrary to the requirements and should be replaced with inclusion and unavailable-text assertions.
- A targeted run of `python -m unittest tests.test_holdshelf -v` passed 20 tests.

## Code Clarity — PASS

- `Catalog`, `ShelfApp`, `validate_days`, and `select_overdue` separate repository, routing, validation, and selection responsibilities in `src/holdshelf/catalog.py`, `src/holdshelf/server.py`, and `src/holdshelf/overdue.py`.
- Test names in `tests/test_holdshelf.py` clearly describe repository, pickup, API, validation, and acceptance behavior.

## DRY — PASS

- Hold serialization is centralized in `Catalog.to_dict` in `src/holdshelf/catalog.py`.
- Overdue classification is centralized in `select_overdue` in `src/holdshelf/overdue.py`, and route parsing is centralized in `ShelfApp` rather than duplicated by separate handlers.

## Dependency Safety — PASS

- Changed source and tests use Python's standard library and the local package; no third-party dependency or package version is introduced. No known-vulnerable dependency can be identified in the diff.
