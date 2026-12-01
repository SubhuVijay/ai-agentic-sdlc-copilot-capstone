# Lane Street Library Hold Shelf — KAN-15 Requirements

## Context and goal

The librarian needs a consistent, readable view of ready holds that have waited at least 14 calendar days or have an unavailable `readySince` date. Both the overdue page and `GET /api/holds/overdue` must use the library's local timezone and the same overdue rules.

The feature must not regress the existing hold list, pickup action, or `GET /api/holds`.

## Functional requirements

- **FR-1:** Ready holds shall be eligible for the overdue view.
- **FR-2:** A dated ready hold shall be overdue when its elapsed waiting time is 14 or more calendar days, inclusive.
- **FR-3:** Waiting days shall be computed as the difference between the current local calendar date and `readySince`, using the library's local timezone. Date-only arithmetic shall be used; daylight-saving transitions shall not add any special behavior.
- **FR-4:** Ready holds whose `readySince` is absent, malformed, or otherwise invalid shall be treated as missing and included in the overdue results.
- **FR-5:** For missing or invalid `readySince`, the overdue record shall include `waitingDays` with the exact text `Not Found`.
- **FR-6:** For dated overdue records, `waitingDays` shall be a non-negative integer number of elapsed calendar days.
- **FR-7:** Dated overdue records shall appear before undated or invalid-date records. Dated overdue records shall be ordered by longest waiting time first, so the largest `waitingDays` value appears first.
- **FR-8:** Picked-up holds shall remain excluded from the overdue view and API.
- **FR-9:** A ready hold with a missing, absent, or invalid patron phone shall display `Not Found` rather than blank, `null`, or an error.
- **FR-10:** The overdue API shall return the same records and overdue classification as the overdue page, using the library's local timezone.
- **FR-11:** The overdue API shall retain `waitingDays` for every record, with either an integer or `Not Found`.
- **FR-12:** Existing list rendering and pickup behavior shall continue unchanged.

## Non-functional requirements

- **NFR-1:** Date parsing and timezone handling shall be deterministic and shall not crash on malformed or invalid input.
- **NFR-2:** API responses and page content shall be readable and shall not expose stack traces, credentials, tokens, or `.env` values.
- **NFR-3:** Missing data shall degrade to the approved unavailable text or an explicit error response rather than an uncaught exception.
- **NFR-4:** The overdue calculation shall use the library's local current date consistently for both page and API.

## Acceptance criteria

- A dated ready hold with exactly 14 elapsed local calendar days is included with `waitingDays: 14`.
- A dated ready hold with 13 elapsed local calendar days is not included.
- A dated ready hold older than 14 days is included and `waitingDays` reflects elapsed calendar days.
- A ready hold with no `readySince` is included with `waitingDays: "Not Found"`.
- A ready hold with malformed or invalid `readySince` is included with `waitingDays: "Not Found"` and no error or crash.
- Dated overdue records sort before records with missing or invalid dates; longer-dated waits sort before shorter-dated waits.
- A picked-up hold is not included in the overdue page or API.
- The existing hold list and pickup action produce the same behavior as before; `GET /api/holds` remains available and regression-free.
- An empty overdue result is displayed readably by the page and returned as an empty successful hold collection by the API.
- A missing hold or missing repository file is handled by a readable not-found or service-error response rather than a crash.
- An empty repository or empty overdue source returns an empty successful result, not a fabricated record or a `Not Found` waiting-days value.
- An API failure returns a graceful API error shape and the UI presents a readable error state.
- Missing patron phone values display `Not Found`.

## Error and edge cases

- **Missing readySince:** Treat as missing; include the hold; set `waitingDays` to `Not Found`.
- **Malformed or invalid readySince:** Treat as missing; include the hold; set `waitingDays` to `Not Found`; never reject or crash the request.
- **Future readySince:** The date is valid but future-relative to the library's local date. The record is not dated-overdue unless a later local date makes elapsed days at least 14; never return a negative waiting-day count.
- **Exactly 14 calendar days:** Include as overdue.
- **Empty overdue list:** Return a successful empty collection and display a readable message such as “No overdue holds.”
- **Missing repository file:** Return a graceful service error; do not crash or expose file-system details.
- **Empty repository:** Return a successful empty hold collection where applicable.
- **API timeout or unavailable API:** Return a graceful error shape and show an understandable page/UI error with no uncaught stack trace.
- **Missing hold:** Return a readable not-found response.
- **Missing phone:** Display `Not Found`.
- **Invalid date sorting:** Place after all valid dated overdue records.

## Out of scope

- Changing the existing hold list or pickup implementation.
- Changing hold status transitions or adding special picked-up, ready, or DS behavior.
- Special daylight-saving compensation beyond normal local-calendar-date arithmetic.
- Replacing `GET /api/holds`, changing patron phone storage, or integrating external notification services.
- Altering the 14-day threshold.

## Decisions taken

1. Missing or invalid `readySince` displays `Not Found` as `waitingDays`.
2. Waiting days use the library's local timezone and calendar-date difference, not elapsed hours or timestamps.
3. A hold is overdue at exactly 14 or more elapsed local calendar days.
4. Valid dated overdue records sort ahead of undated or invalid-date records, with the longest wait first.
5. The overdue API always includes `waitingDays`: integer for a valid date, or `Not Found` for missing/invalid dates.
6. Malformed or invalid `readySince` is not a request rejection; it is handled as missing data.
7. Empty overdue results are successful empty collections with a readable empty state.
8. API and repository failures use graceful error responses and readable UI error states.
9. Missing repository files and missing holds are handled separately from empty repositories.
10. Existing hold list and pickup behavior remain unchanged.
