# Lane Street Library Hold Shelf — Architecture

## Recommendation

Add a small overdue domain/use-case layer to the existing hold-shelf application and use the same classification and sorting logic for both the HTML page and API. Preserve the existing hold list, pickup action, repository, and `GET /api/holds` behavior.

The implementation should continue to use the application's existing runtime, web framework, templates, and repository/file access rather than introduce a separate service or dependency. JSON endpoints should remain server-generated from the application's domain models.

## Component Diagram

```mermaid
flowchart LR
    Librarian[("Librarian")] --> Page["Overdue Page Route"]
    Librarian --> API["GET /api/holds/overdue"]

    Page --> OverdueService["Overdue Hold Service"]
    API --> OverdueService

    OverdueService --> HoldRepository["Existing Hold Repository"]
    HoldRepository --> Store[("Hold repository / data source")]

    Page --> Templates["Existing Page Renderer"]
    Templates --> Librarian

    subgraph Existing Shelf
        HoldList["Existing Hold List"]
        Pickup["Existing Pickup Action"]
        HoldAPI["GET /api/holds"]
    end

    HoldList --> HoldRepository
    Pickup --> HoldRepository
    HoldAPI --> HoldRepository
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Librarian | Opens the overdue page or invokes the overdue API. |
| Overdue Page Route | Calls the overdue service, passes classification results to the renderer, and renders a readable empty or error state. |
| Overdue API Route | Calls the overdue service and returns the same records and error shape needed by clients. |
| Overdue Hold Service | Determines readiness, local elapsed calendar days, overdue eligibility, sorting, missing phone text, and missing/invalid date text. It is the single source of overdue rules. |
| Existing Hold Repository | Supplies hold records and preserves existing list/pickup/data behavior. |
| Hold repository / data source | Stores the existing hold records. |
| Existing Page Renderer | Renders overdue records and existing application pages consistently. |
| Existing Hold List / Pickup / Hold API | Remain unchanged except for any shared repository safeguards needed to prevent regressions. |

## Technology Choice and Fit

- **Retain the existing application stack:** Reusing the current runtime, routing, templates, and repository minimizes regression risk and avoids a new deployment unit.
- **Small server-side overdue service:** Centralizes the 14-day rule and date-only arithmetic so the page and API cannot diverge.
- **Existing repository abstraction:** Keeps source and persistence details behind the current boundary and makes missing-file and empty-repository behavior explicit.
- **Plain JSON API response:** Matches a lightweight existing API convention and makes waiting-day values easy to serialize as integer or `Not Found`.
- **Local timezone configuration:** A named application configuration value supplies the library timezone, allowing deterministic date-only arithmetic for both routes.

## Data Flow

1. The librarian navigates to the overdue page or calls `GET /api/holds/overdue`.
2. The route requests overdue holds from the overdue hold service.
3. The service asks the existing repository for source holds and distinguishes an empty repository from a repository or file failure.
4. The service filters to ready holds and excludes picked-up holds.
5. It obtains the library's local current date and evaluates each ready hold:
   - valid `readySince` with at least 14 elapsed local calendar days is dated-overdue;
   - missing or invalid `readySince` is included as undated-overdue with `waitingDays: "Not Found"`;
   - future, or fewer than 14 elapsed days, is omitted;
   - `waitingDays` is never negative.
6. Dated results sort by descending elapsed calendar days. Undated or invalid-date results follow all dated results.
7. Patron phone is normalized to `Not Found` when missing, absent, or invalid.
8. The API serializes the classified collection; an empty collection remains a successful empty JSON collection.
9. The page renderer presents the same collection, or a readable `No overdue holds`/API error state.
10. Repository, API, and missing-hold failures produce explicit readable results rather than stack traces or source-file details.

## Secret and Patron-Phone Log Boundaries

- Secrets, credentials, tokens, and `.env` values must never enter domain objects, API responses, page content, or log records.
- Repository and route errors log a safe category and, if useful, a non-sensitive error code; they must not log environment values, file contents, credentials, or absolute source details.
- Patron phone numbers are not logged at all. The only patron-phone-derived value emitted to the overdue view or API is `Not Found` for unavailable input or the existing approved display if already provided by the application.
- Validation and parsing should occur before rendering or serialization; malformed values must not be echoed.
- The existing hold list and pickup behavior retain their current handling and must not begin logging phone numbers or secrets as part of this feature.

## Assumptions

- The application already has a repository abstraction and a web route/template or framework layer that can be extended without replacing existing behavior.
- The library timezone can be supplied through existing application configuration. No external clock, notification provider, or external storage is required.
- The existing hold model can expose `readySince`, patron phone, ready status, and picked-up status, or can be adapted without changing hold semantics.
- Repository errors and missing holds can be represented distinctly from an empty repository.
- The API error shape can follow the application's existing conventions while remaining readable and free of stack traces.
- A patron phone is unavailable when it is missing, absent, or invalid for display; no phone validation or storage format changes are introduced.

## Open Questions

1. What existing application configuration key or mechanism defines the library's local timezone?
2. What is the repository/file source's exact error contract for missing files versus an empty repository?
3. What status code and JSON shape does the existing API use for service and not-found failures?
