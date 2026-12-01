# Lane Street Library Hold Shelf — Design Review

## Review Basis

The requirements and architecture were reviewed for failure handling, secret and patron-phone handling, component boundaries, missing-data/Not Found behavior, and excluded scope.

## Findings

| Severity | ID | Risk or gap | Recommended decision |
|---|---|---|---|
| Blocker | BR-1 | The library timezone configuration key and mechanism are unresolved. The architecture requires one local timezone, but no fallback or validation rule is defined. Divergent or accidental default timezone behavior would make page/API classification inconsistent. | Decide the exact existing configuration key/mechanism and the behavior when it is missing or invalid. |
| Blocker | BR-2 | The repository contract does not distinguish missing files, empty repositories, malformed hold records, and other repository failures in a concrete way. The architecture names these distinctions but does not define the service/API mapping. | Agree the repository result/error contract and map it explicitly to empty collection, service error, or not-found behavior. |
| Blocker | BR-3 | Not-found behavior is not defined for a missing hold or for repository/API failures. The architecture refers to existing API conventions, but no status codes or JSON shape are identified. | Decide whether Not Found is literal only for unavailable display fields, and approve status codes plus JSON shapes for missing hold and service/API failure. |
| Should-fix | SF-1 | “Invalid patron phone” has no validation contract. The architecture permits an existing approved display, which may conflict with FR-9 if a malformed/blank/non-string phone is emitted differently. | Define what makes a patron phone missing or invalid and require the only unavailable value to be `Not Found`; do not echo or log phone text. |
| Should-fix | SF-2 | API timeout/unavailable behavior is described but not specified across route, service, repository, and UI. No retry, timeout, or partial-result rule is agreed, creating implementation-dependent error shapes. | Decide the timeout boundary and a consistent graceful JSON/UI error shape; do not invent partial overdue records. |
| Should-fix | SF-3 | Date parsing and the current library date need an explicit testable boundary. The architecture does not say where parsing, timezone conversion, and clock access occur or how malformed dates are normalized. | Make the overdue service own parsing and local-date acquisition, and inject or isolate the clock so date boundaries and DST behavior are testable. |
| Should-fix | SF-4 | The page and API are expected to use the same records, but the architecture does not state whether the page route calls the API or both call the overdue service directly. This affects failure propagation and component boundaries. | Require both routes to call the overdue service directly; keep HTTP transport only at the route boundary and avoid a page-to-API loopback. |
| Should-fix | SF-5 | The hold model/repository assumptions are too broad: “adapt the hold model” or “shared repository safeguards” could change existing status semantics or repository behavior that requirements say to preserve. | Limit changes to read-only overdue access and shared safety needed to prevent date parsing or missing-record crashes; do not alter hold statuses or existing list/pickup logic. |
| Note | N-1 | Empty repositories and empty overdue results are similar but must remain distinct from missing hold and missing-file cases. The architecture can support this if the service contract is explicit. | Preserve an explicit result-or-error distinction and test empty collection separately from not-found and service-error outcomes. |
| Note | N-2 | Invalid-date ties and ties between valid dated waits have no requirement beyond longest-first and no stated tie-breaker. Deterministic ordering should not depend on incidental source order unless source order is accepted. | Choose a stable tie-breaker or accept repository/source order for equal waits, and document the chosen behavior only if it affects tests or output. |
| Note | N-3 | The excluded scope is preserved in the architecture, including no external notifications or hold-status changes. New repository code should not expand into notification, storage-format, or timezone-provider work. | Keep implementation constrained to the existing overdue route/service/repository boundary and existing display framework. |

## Severity Summary

- **Blocker:** BR-1, BR-2, BR-3
- **Should-fix:** SF-1 through SF-5
- **Note:** N-1 through N-3

## Decisions Taken

No design decisions were supplied for this review. The existing requirements and architecture decisions remain unchanged.

## Open Questions

1. BR-1: What existing application configuration key or mechanism defines the library timezone, and what should happen if it is missing or invalid?
2. BR-2: What repository/file source contract distinguishes missing files, empty repositories, malformed hold data, and other repository failures?
3. BR-3: What status codes and JSON shapes should the existing API use for a missing hold and for repository/service/API failures?
4. SF-1: What exact value or format constitutes an invalid patron phone? No storage format or validation rule should be invented by implementation.
5. SF-2: What timeout/error shape is required for unavailable API/repository operations, and should the UI show an error state only or a retry action?
6. SF-3: How is the local current date and timezone exposed for deterministic tests, and is clock injection or an isolated date function consistent with the existing runtime?
7. SF-4: Should both the page and API call the overdue service directly, or is there another approved application convention that avoids divergence?
8. SF-5: Are any repository safeguards or hold-model adaptations actually required to implement overdue reads, or should they remain outside scope unless a crash or regression is reproduced?
