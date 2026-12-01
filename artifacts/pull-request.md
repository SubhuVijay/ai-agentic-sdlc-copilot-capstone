## Summary

This pull request delivers the Lane Street Library long-waiting hold shelf behavior, including the 14-calendar-day overdue view and `GET /api/holds/overdue`. It keeps existing list and pickup behavior intact while providing deterministic sorting and readable handling for missing or malformed hold data.

The release also documents the overdue behavior and includes passing verification evidence across the full unit test suite.

## Changes Made

- `src/holdshelf/overdue.py` — Defaulted the overdue window to 14 calendar days, applied the inclusive threshold, included missing or malformed ready dates, excluded future-dated holds, sorted dated results before unavailable dates, and mapped missing patron phones to `Not Found`.
- `src/holdshelf/static/index.html` — Changed the overdue control default to 14 calendar days.
- `tests/test_holdshelf.py` — Replaced conflicting missing-date expectations and added exactly-14-day, future-date, sorting, unavailable-text, and related acceptance coverage.
- `artifacts/requirements.md`, `artifacts/architecture.md`, `artifacts/design-review.md`, and `artifacts/impl-plan.md` — Documented the approved requirements, design decisions, and implementation scope.
- `artifacts/code-review.md` and `artifacts/verification-report.md` — Recorded the implementation review and passing full-suite verification.
- `CHANGELOG.md` — Added release notes for the KAN-15 overdue behavior and related Unreleased product changes.
- `artifacts/pull-request.md` — Added this release description using the repository pull request template.

## Test Evidence

Command:

```text
python -m unittest discover -s tests -v
```

Result: PASS — all 60 tests passed in 0.889 seconds.

Requirements verification:

- Existing hold list and pickup behavior remain covered and passing; `GET /api/holds` remains available.
- Exactly 14 elapsed calendar days is included; 13 is excluded.
- Missing and malformed `readySince` values are included with `waitingDays: "Not Found"`.
- Dated overdue records sort before unavailable-date records and longest wait first.
- Missing or blank patron phones in overdue records serialize as `Not Found`; existing list behavior retains `null`.
- Picked-up holds remain excluded.
- Empty catalogs and empty repositories remain successful empty collections.
- Secret, token, `.env`, and credential denial tests pass.

## Known Limitations

- The approved scope does not change existing hold status transitions or add special picked-up, ready, or DS behavior.
- Missing or malformed `readySince` values and missing patron phones are represented by the approved `Not Found` text rather than fabricated dates or phone values.
- No special daylight-saving compensation is added beyond local-calendar-date arithmetic.
- Existing hold list and pickup implementations are preserved rather than replaced.
- External notification services and patron phone storage changes remain out of scope.

## Reviewer Checklist

- [ ] Correctness — Does each component behave as specified in artifacts/requirements.md?
- [ ] Security — Are secrets excluded from output? Is user input validated?
- [ ] Error Handling — Are all API failures, missing files, and empty repos handled gracefully?
- [ ] Test Coverage — Do tests cover the happy path AND the 'Not Found' / missing-field edge cases?
- [ ] Code Clarity — Are function names self-explanatory? Is logic easy to follow without comments?
- [ ] DRY Principle — Is there duplicated logic that Copilot can refactor into a shared function?
- [ ] Dependency Safety — Does Copilot flag any known-vulnerable package versions?
