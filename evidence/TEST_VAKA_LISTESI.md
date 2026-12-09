# Test Vaka Listesi (TC numaraları)

Bu liste `pytest --collect-only` çıktısından otomatik üretildi; kapsam: tüm `tests/` klasörü.
TC-01..TC-26 zip'teki mevcut testlerdir (sıra: `evidence/test_ciktisi.txt`'teki sıra). TC-27 ve sonrası bu çalışmada eklenen testlerdir.
Not: Önceki sohbetteki Test_Results_Doc farklı bir numaralama kullanıyorsa, o belgeyle bu liste elle eşleştirilmelidir (o belge zip'te yok, kontrol edemedim).
`@pytest.mark.parametrize` kullanan vakalar tek TC olarak sayıldı (parametre sayısı ayrı geçer).

Toplam vaka: 92

| TC | Test (dosya::fonksiyon) | Açıklama | Kart |
|---|---|---|---|
| TC-01 | `tests/test_auth.py::test_login_page_opens` | login page opens | mevcut (#7-#15) |
| TC-02 | `tests/test_auth.py::test_unauthenticated_redirects_to_login` | unauthenticated redirects to login | mevcut (#7-#15) |
| TC-03 | `tests/test_auth.py::test_login_success` | login success | mevcut (#7-#15) |
| TC-04 | `tests/test_auth.py::test_login_wrong_password` | login wrong password | mevcut (#7-#15) |
| TC-05 | `tests/test_auth.py::test_logout_blocks_access` | logout blocks access | mevcut (#7-#15) |
| TC-06 | `tests/test_auth.py::test_developer_cannot_create_task` | developer cannot create task | mevcut (#7-#15) |
| TC-07 | `tests/test_auth.py::test_qa_cannot_create_task` | qa cannot create task | mevcut (#7-#15) |
| TC-08 | `tests/test_auth.py::test_developer_cannot_report_defect` | developer cannot report defect | mevcut (#7-#15) |
| TC-09 | `tests/test_ui_reports.py::test_board_page_opens_with_all_columns` | board page opens with all columns | mevcut (#7-#15) |
| TC-10 | `tests/test_ui_reports.py::test_four_main_screens_open` | four main screens open | mevcut (#7-#15) |
| TC-11 | `tests/test_ui_reports.py::test_unknown_task_returns_404` | unknown task returns 404 | mevcut (#7-#15) |
| TC-12 | `tests/test_ui_reports.py::test_reports_open_on_empty_db` | reports open on empty db | mevcut (#7-#15) |
| TC-13 | `tests/test_ui_reports.py::test_reports_use_real_data` | reports use real data | mevcut (#7-#15) |
| TC-14 | `tests/test_ui_reports.py::test_viewport_meta_for_mobile` | viewport meta for mobile | mevcut (#7-#15) |
| TC-15 | `tests/test_ui_reports.py::test_my_tasks_filter` | my tasks filter | mevcut (#7-#15) |
| TC-16 | `tests/test_workflow.py::test_task_saved_to_db_with_assignee` | task saved to db with assignee | mevcut (#7-#15) |
| TC-17 | `tests/test_workflow.py::test_assignee_can_be_changed` | assignee can be changed | mevcut (#7-#15) |
| TC-18 | `tests/test_workflow.py::test_invalid_transition_rejected` | invalid transition rejected | mevcut (#7-#15) |
| TC-19 | `tests/test_workflow.py::test_transition_logged_in_history` | transition logged in history | mevcut (#7-#15) |
| TC-20 | `tests/test_workflow.py::test_other_developer_cannot_move_task` | other developer cannot move task | mevcut (#7-#15) |
| TC-21 | `tests/test_workflow.py::test_developer_cannot_approve` | developer cannot approve | mevcut (#7-#15) |
| TC-22 | `tests/test_workflow.py::test_defect_changes_status_and_close_on_approval` | defect changes status and close on approval | mevcut (#7-#15) |
| TC-23 | `tests/test_workflow.py::test_defect_not_allowed_in_wrong_status` | defect not allowed in wrong status | mevcut (#7-#15) |
| TC-24 | `tests/test_workflow.py::test_full_flow_to_live` | full flow to live | mevcut (#7-#15) |
| TC-25 | `tests/test_workflow.py::test_rejected_returns_to_development` | rejected returns to development | mevcut (#7-#15) |
| TC-26 | `tests/test_workflow.py::test_transition_table_is_consistent` | transition table is consistent | mevcut (#7-#15) |
| TC-27 | `tests/test_ai.py::test_parse_valid_response` | parse valid response | #31 |
| TC-28 | `tests/test_ai.py::test_parse_ignores_unknown_module_and_duplicate` | parse ignores unknown module and duplicate | #31 |
| TC-29 | `tests/test_ai.py::test_parse_rejects_bad_responses` | parse rejects bad responses | #31 |
| TC-30 | `tests/test_ai.py::test_missing_api_key_raises` | missing api key raises | #31 |
| TC-31 | `tests/test_ai.py::test_request_shape_sent_to_service` | request shape sent to service | #31 |
| TC-32 | `tests/test_ai.py::test_http_error_becomes_ai_error` | http error becomes ai error | #31 |
| TC-33 | `tests/test_ai.py::test_unreachable_service_becomes_ai_error` | unreachable service becomes ai error | #31 |
| TC-34 | `tests/test_ai.py::test_route_stores_and_shows_analysis` | route stores and shows analysis | #31 |
| TC-35 | `tests/test_ai.py::test_route_survives_service_failure` | route survives service failure | #31 |
| TC-36 | `tests/test_ai.py::test_route_without_key_shows_message_not_crash` | route without key shows message not crash | #31 |
| TC-37 | `tests/test_ai.py::test_ops_cannot_use_analysis` | ops cannot use analysis | #31 |
| TC-38 | `tests/test_ai.py::test_parse_handles_broken_json_text_and_text_duplicate_id` | parse handles broken json text and text duplicate id | #31 |
| TC-39 | `tests/test_ai.py::test_non_json_service_body_becomes_ai_error` | non json service body becomes ai error | #31 |
| TC-40 | `tests/test_defect_flow.py::test_every_status_has_transition_entry` | every status has transition entry | #28 |
| TC-41 | `tests/test_defect_flow.py::test_developer_can_never_close_defect` | developer can never close defect | #28 |
| TC-42 | `tests/test_defect_flow.py::test_only_qa_and_admin_can_close` | only qa and admin can close | #28 |
| TC-43 | `tests/test_defect_flow.py::test_developer_moves_only_own_defect` | developer moves only own defect | #28 |
| TC-44 | `tests/test_defect_flow.py::test_closed_defect_has_no_moves` | closed defect has no moves | #28 |
| TC-45 | `tests/test_defect_flow.py::test_validation_rejects_empty_required_fields` | validation rejects empty required fields | #28 |
| TC-46 | `tests/test_defect_flow.py::test_validation_rejects_unknown_values_and_accepts_valid` | validation rejects unknown values and accepts valid | #28 |
| TC-47 | `tests/test_defect_flow.py::test_validation_rejects_too_long_title` | validation rejects too long title | #28 |
| TC-48 | `tests/test_defects.py::test_defect_saved_with_priority_assignee_module` | defect saved with priority assignee module | #28 |
| TC-49 | `tests/test_defects.py::test_required_fields_cannot_be_empty` | required fields cannot be empty | #28 |
| TC-50 | `tests/test_defects.py::test_defect_lifecycle_dev_then_qa_closes` | defect lifecycle dev then qa closes | #28 |
| TC-51 | `tests/test_defects.py::test_developer_cannot_close_defect_directly` | developer cannot close defect directly | #28 |
| TC-52 | `tests/test_defects.py::test_other_developer_cannot_move_defect` | other developer cannot move defect | #28 |
| TC-53 | `tests/test_defects.py::test_reopen_in_retest_sends_task_back_to_defect` | reopen in resends task back to defect | #28 |
| TC-54 | `tests/test_defects.py::test_task_flow_still_syncs_defect_status` | task flow still syncs defect status | #28 |
| TC-55 | `tests/test_defects.py::test_defect_list_pagination_and_count` | defect list pagination and count | #29 |
| TC-56 | `tests/test_defects.py::test_defect_list_five_filters_combined` | defect list five filters combined | #29 |
| TC-57 | `tests/test_defects.py::test_each_filter_works_alone` | each filter works alone | #29 |
| TC-58 | `tests/test_defects.py::test_zero_result_search_and_injection_attempt` | zero result search and injection attempt | #29 |
| TC-59 | `tests/test_defects.py::test_ops_creates_live_defect` | ops creates live defect | #32 |
| TC-60 | `tests/test_defects.py::test_live_defect_requires_live_task_and_fields` | live defect requires live task and fields | #32 |
| TC-61 | `tests/test_defects.py::test_non_ops_roles_cannot_open_live_form` | non ops roles cannot open live form | #32 |
| TC-62 | `tests/test_defects.py::test_ops_has_no_other_privileges` | ops has no other privileges | #32 |
| TC-63 | `tests/test_defects.py::test_defect_pages_require_login` | defect pages require login | #28 |
| TC-64 | `tests/test_defects.py::test_unknown_defect_returns_404` | unknown defect returns 404 | #28 |
| TC-65 | `tests/test_defects.py::test_admin_assigns_defect_only_to_developers` | admin assigns defect only to developers | #28 |
| TC-66 | `tests/test_defects.py::test_only_admin_can_assign_defect` | only admin can assign defect | #28 |
| TC-67 | `tests/test_defects.py::test_add_defect_rejects_non_developer_assignee_and_bad_module` | add defect rejects non developer assignee and bad module | #28 |
| TC-68 | `tests/test_defects.py::test_sensitive_text_is_escaped_in_pages` | sensitive text is escaped in pages | #28 |
| TC-69 | `tests/test_reports_dates.py::test_report_shows_kpis_and_three_chart_types` | report shows kpis and three chart types | #30 |
| TC-70 | `tests/test_reports_dates.py::test_report_without_data_does_not_crash` | report without data does not crash | #30 |
| TC-71 | `tests/test_reports_dates.py::test_date_filter_changes_numbers` | date filter changes numbers | #33 |
| TC-72 | `tests/test_reports_dates.py::test_trend_counts_events_on_their_own_dates` | trend counts events on their own dates | #33 |
| TC-73 | `tests/test_reports_dates.py::test_end_before_start_warns_and_ignores_filter` | end before start warns and ignores filter | #33 |
| TC-74 | `tests/test_reports_dates.py::test_invalid_date_format_warns` | invalid date format warns | #33 |
| TC-75 | `tests/test_reports_dates.py::test_parse_range_cases` | parse range cases | #33 |
| TC-76 | `tests/test_reports_dates.py::test_long_range_is_trimmed` | long range is trimmed | #33 |
| TC-77 | `tests/test_reports_dates.py::test_csv_export_respects_range_and_encoding` | csv export respects range and encoding | #33 |
| TC-78 | `tests/test_reports_dates.py::test_csv_rejects_bad_range` | csv rejects bad range | #33 |
| TC-79 | `tests/test_reports_dates.py::test_csv_neutralises_formula_injection` | csv neutralises formula injection | #33 |
| TC-80 | `tests/test_reports_dates.py::test_reports_have_print_rules` | reports have print rules | #33 |
| TC-81 | `tests/test_reports_dates.py::test_chart_functions_edge_cases` | chart functions edge cases | #30 |
| TC-82 | `tests/test_reports_dates.py::test_chart_labels_are_escaped` | chart labels are escaped | #30 |
| TC-83 | `tests/test_seed.py::test_seed_loads_fixed_project` | seed loads fixed project | #34 |
| TC-84 | `tests/test_seed.py::test_seed_is_idempotent` | seed is idempotent | #34 |
| TC-85 | `tests/test_seed.py::test_seed_defects_are_realistic_and_varied` | seed defects are realistic and varied | #35 |
| TC-86 | `tests/test_seed.py::test_reset_then_seed_restores_same_counts` | reset then seed restores same counts | #34 |
| TC-87 | `tests/test_seed.py::test_migration_maps_old_statuses_and_keeps_rows` | migration maps old statuses and keeps rows | Şema geçişi (altyapı) |
| TC-88 | `tests/test_seed.py::test_migrated_columns_match_fresh_schema` | migrated columns match fresh schema | Şema geçişi (altyapı) |
| TC-89 | `tests/test_seed.py::test_seed_command_line_entry` | seed command line entry | #34 |
| TC-90 | `tests/test_seed.py::test_project_page_lists_seed_data` | project page lists seed data | #34 |
| TC-91 | `tests/test_seed.py::test_project_page_without_seed_shows_hint` | project page without seed shows hint | #34 |
| TC-92 | `tests/test_seed.py::test_init_db_with_demo_loads_seed_on_first_run` | init db with demo loads seed on first run | #34 |
