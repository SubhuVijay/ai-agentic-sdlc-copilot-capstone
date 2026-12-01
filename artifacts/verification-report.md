# Verification Report

## Result

PASS

The approved T1 overdue behavior was corrected and the full suite passes.

## Command

```text
python -m unittest discover -s tests -v
```

## Full Output

```text
test_cli_and_vs_code_payloads (test_guard_secrets.GuardSecretsTests.test_cli_and_vs_code_payloads) ... ok
test_ordinary_and_example_files_are_allowed (test_guard_secrets.GuardSecretsTests.test_ordinary_and_example_files_are_allowed) ... ok
test_secret_files_are_denied (test_guard_secrets.GuardSecretsTests.test_secret_files_are_denied) ... ok
test_cli_payload_with_tool_args_string (test_guard_shell.GuardShellTests.test_cli_payload_with_tool_args_string) ... ok
test_decision_is_mirrored_for_vs_code (test_guard_shell.GuardShellTests.test_decision_is_mirrored_for_vs_code) ... ok
test_destructive_git_asks_for_confirmation (test_guard_shell.GuardShellTests.test_destructive_git_asks_for_confirmation) ... ok
test_env_example_read_is_allowed (test_guard_shell.GuardShellTests.test_env_example_read_is_allowed) ... ok
test_malformed_input_fails_open (test_guard_shell.GuardShellTests.test_malformed_input_fails_open) ... ok
test_ordinary_git_commands_are_allowed (test_guard_shell.GuardShellTests.test_ordinary_git_commands_are_allowed) ... ok
test_secret_reads_are_denied (test_guard_shell.GuardShellTests.test_secret_reads_are_denied) ... ok
test_vs_code_payload_with_tool_input_object (test_guard_shell.GuardShellTests.test_vs_code_payload_with_tool_input_object) ... ok
test_characterizes_existing_list_api_route_and_payload_shape (test_holdshelf.HoldShelfTests.test_characterizes_existing_list_api_route_and_payload_shape) ... ok
test_characterizes_pickup_as_an_in_place_ready_to_picked_up_transition (test_holdshelf.HoldShelfTests.test_characterizes_pickup_as_an_in_place_ready_to_picked_up_transition) ... ok
test_characterizes_seeded_repository_and_hold_shape (test_holdshelf.HoldShelfTests.test_characterizes_seeded_repository_and_hold_shape) ... ok
test_exactly_fourteen_future_sort_and_unavailable_order (test_holdshelf.HoldShelfTests.test_exactly_fourteen_future_sort_and_unavailable_order) ... ok
test_health (test_holdshelf.HoldShelfTests.test_health) ... ok
test_lists_holds_and_keeps_a_missing_phone_as_null (test_holdshelf.HoldShelfTests.test_lists_holds_and_keeps_a_missing_phone_as_null) ... ok
test_overdue_api_contract_and_validation (test_holdshelf.HoldShelfTests.test_overdue_api_contract_and_validation) ... ok
test_overdue_service_uses_strict_window_and_maps_missing_phone (test_holdshelf.HoldShelfTests.test_overdue_service_uses_strict_window_and_maps_missing_phone) ... ok
test_page_contract_includes_overdue_controls_and_failure_states (test_holdshelf.HoldShelfTests.test_page_contract_includes_overdue_controls_and_failure_states) ... ok
test_page_loads_the_hold_api (test_holdshelf.HoldShelfTests.test_page_loads_the_hold_api) ... ok
test_pickup_marks_the_hold_and_rejects_a_second_pickup (test_holdshelf.HoldShelfTests.test_pickup_marks_the_hold_and_rejects_a_second_pickup) ... ok
test_unknown_hold_returns_404 (test_holdshelf.HoldShelfTests.test_unknown_hold_returns_404) ... ok
test_unknown_path_returns_404 (test_holdshelf.HoldShelfTests.test_unknown_path_returns_404) ... ok
test_anchored_default_window_includes_only_the_approved_hold (test_holdshelf.OverdueAcceptanceTests.test_anchored_default_window_includes_only_the_approved_hold) ... ok
test_api_and_page_expose_the_same_overdue_contract (test_holdshelf.OverdueAcceptanceTests.test_api_and_page_expose_the_same_overdue_contract) ... ok
test_empty_success_and_empty_catalog (test_holdshelf.OverdueAcceptanceTests.test_empty_success_and_empty_catalog) ... ok
test_existing_health_list_and_pickup_routes_remain_compatible (test_holdshelf.OverdueAcceptanceTests.test_existing_health_list_and_pickup_routes_remain_compatible) ... ok
test_invalid_windows_return_a_clear_bad_request (test_holdshelf.OverdueAcceptanceTests.test_invalid_windows_return_a_clear_bad_request) ... ok
test_missing_and_malformed_dates_are_included_as_not_found (test_holdshelf.OverdueAcceptanceTests.test_missing_and_malformed_dates_are_included_as_not_found) ... ok
test_pickup_changes_subsequent_overdue_results (test_holdshelf.OverdueAcceptanceTests.test_pickup_changes_subsequent_overdue_results) ... ok
test_short_window_includes_recent_ready_hold_and_serializes_missing_phone (test_holdshelf.OverdueAcceptanceTests.test_short_window_includes_recent_ready_hold_and_serializes_missing_phone) ... ok
test_blank_jira_token_is_rejected (test_jira_config.StorySourceTests.test_blank_jira_token_is_rejected) ... ok
test_confluence_storage_becomes_text (test_jira_config.StorySourceTests.test_confluence_storage_becomes_text) ... ok
test_example_config_has_no_token (test_jira_config.StorySourceTests.test_example_config_has_no_token) ... ok
test_file_source_does_not_need_a_token (test_jira_config.StorySourceTests.test_file_source_does_not_need_a_token) ... ok
test_flat_jira_config_strips_the_base_url (test_jira_config.StorySourceTests.test_flat_jira_config_strips_the_base_url) ... ok
test_missing_config_leaves_the_story_in_place (test_jira_config.StorySourceTests.test_missing_config_leaves_the_story_in_place) ... ok
test_missing_file_names_the_example (test_jira_config.StorySourceTests.test_missing_file_names_the_example) ... ok
test_word_document_becomes_markdown (test_jira_config.StorySourceTests.test_word_document_becomes_markdown) ... ok
test_artifacts_under_github_agents_are_not_gates (test_sdlc_context.GateReportTests.test_artifacts_under_github_agents_are_not_gates) ... ok
test_cli_emits_additional_context_in_both_shapes (test_sdlc_context.GateReportTests.test_cli_emits_additional_context_in_both_shapes) ... ok
test_completed_planning_gates (test_sdlc_context.GateReportTests.test_completed_planning_gates) ... ok
test_missing_gates_point_at_requirements (test_sdlc_context.GateReportTests.test_missing_gates_point_at_requirements) ... ok
test_next_gate_is_the_first_missing_artifact (test_sdlc_context.GateReportTests.test_next_gate_is_the_first_missing_artifact) ... ok
test_reports_the_latest_run (test_sdlc_context.GateReportTests.test_reports_the_latest_run) ... ok
test_cli_report_without_runs_fails_readably (test_sdlc_run.RunTrackingTests.test_cli_report_without_runs_fails_readably) ... ok
test_cli_step_end_prints_time_and_tokens (test_sdlc_run.RunTrackingTests.test_cli_step_end_prints_time_and_tokens) ... ok
test_estimate_skips_secret_and_outside_files (test_sdlc_run.RunTrackingTests.test_estimate_skips_secret_and_outside_files) ... ok
test_format_duration (test_sdlc_run.RunTrackingTests.test_format_duration) ... ok
test_implementer_tasks_are_tracked_separately (test_sdlc_run.RunTrackingTests.test_implementer_tasks_are_tracked_separately) ... ok
test_release_done_completes_the_run_and_approval_stays_on_it (test_sdlc_run.RunTrackingTests.test_release_done_completes_the_run_and_approval_stays_on_it) ... ok
test_report_writes_summary_markdown (test_sdlc_run.RunTrackingTests.test_report_writes_summary_markdown) ... ok
test_reported_tokens_replace_the_estimate (test_sdlc_run.RunTrackingTests.test_reported_tokens_replace_the_estimate) ... ok
test_restarting_a_step_marks_the_open_invocation_interrupted (test_sdlc_run.RunTrackingTests.test_restarting_a_step_marks_the_open_invocation_interrupted) ... ok
test_same_second_start_gets_a_unique_folder_and_supersedes (test_sdlc_run.RunTrackingTests.test_same_second_start_gets_a_unique_folder_and_supersedes) ... ok
test_start_creates_a_datetime_folder_with_state_and_events (test_sdlc_run.RunTrackingTests.test_start_creates_a_datetime_folder_with_state_and_events) ... ok
test_step_end_without_start_has_no_duration (test_sdlc_run.RunTrackingTests.test_step_end_without_start_has_no_duration) ... ok
test_step_records_time_summary_and_estimated_tokens (test_sdlc_run.RunTrackingTests.test_step_records_time_summary_and_estimated_tokens) ... ok
test_summary_is_flattened_and_clipped (test_sdlc_run.RunTrackingTests.test_summary_is_flattened_and_clipped) ... ok

----------------------------------------------------------------------
Ran 60 tests in 0.889s

OK
No config/jira.local.json. Using docs/user-story.md
Wrote C:\Users\SUBRAM~1\AppData\Local\Temp\tmpz56c5fah\user-story.md from C:\Users\SUBRAM~1\AppData\Local\Temp\tmpz56c5fah\story.docx
```

## Requirements Checks

- Existing hold list and pickup behavior remain covered and passing; `GET /api/holds` remains available.
- The overdue default is 14 calendar days. Exactly 14 days is included; future-dated holds are excluded from dated overdue records.
- Missing and malformed `readySince` values are included with `waitingDays: "Not Found"`.
- Dated overdue records sort before unavailable-date records and longest wait first.
- Missing or blank patron phones in overdue records serialize as `Not Found`; existing list behavior retains `null`.
- Picked-up holds remain excluded.
- Empty catalogs and empty repositories remain successful empty collections.
- Secret, token, `.env`, and credential denial tests pass.

## Fixes Applied

Fixes stayed within the approved T1 overdue scope:

- `src/holdshelf/overdue.py`: defaulted to 14 days, changed threshold to inclusive, included missing and malformed dates, excluded future-dated holds, added descending dated sorting, and mapped missing phones to `Not Found`.
- `src/holdshelf/static/index.html`: changed the overdue control default to 14.
- `tests/test_holdshelf.py`: replaced conflicting missing-date expectations and added exactly-14, future-date, sorting, and unavailable-text coverage.
