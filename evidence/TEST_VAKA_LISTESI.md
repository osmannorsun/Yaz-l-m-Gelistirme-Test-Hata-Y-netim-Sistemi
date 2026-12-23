# Test Vaka Listesi (TC numaraları)

Bu liste `pytest --collect-only` çıktısından otomatik üretildi; kapsam: tüm `tests/` klasörü.
TC-01..TC-26 zip'teki mevcut testlerdir (sıra: `evidence/test_ciktisi.txt`'teki sıra). TC-27 ve sonrası bu çalışmada eklenen testlerdir.
Not: Önceki sohbetteki Test_Results_Doc farklı bir numaralama kullanıyorsa, o belgeyle bu liste elle eşleştirilmelidir (o belge zip'te yok, kontrol edemedim).
`@pytest.mark.parametrize` kullanan vakalar tek TC olarak sayıldı (parametre sayısı ayrı geçer).

Toplam vaka: 147 (TC-142…TC-147: Hafta 8 #18 metrikler ve Defect Log; TC-140/141: Groq doğrulamasında bulunan istek kimliği ve hata açıklaması; TC-93…TC-134: In progress kartları #16, #17, #19, #20, #31; TC-135…TC-139: saat dilimi tutarlılığı)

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
| TC-50 | `tests/test_defects.py::test_defect_lifecycle_dev_then_qa_closes` | defect lifecycle dev then qa closes | #28 (güncellendi – #16: düzeltme/retest notu gönderir, fix_note da denetlenir) |
| TC-51 | `tests/test_defects.py::test_developer_cannot_close_defect_directly` | developer cannot close defect directly | #28 |
| TC-52 | `tests/test_defects.py::test_other_developer_cannot_move_defect` | other developer cannot move defect | #28 |
| TC-53 | `tests/test_defects.py::test_reopen_in_retest_sends_task_back_to_defect` | reopen in resends task back to defect | #28 (güncellendi – #19: retest notu gönderir) |
| TC-54 | `tests/test_defects.py::test_task_flow_still_syncs_defect_status` | task flow still syncs defect status | #28 (güncellendi – #16: Fix→Retest notu gönderir, fix_note da denetlenir) |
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
| TC-71 | `tests/test_reports_dates.py::test_date_filter_changes_numbers` | date filter changes numbers | #33 (güncellendi – gün sayımı yerel saate göre, timeutil) |
| TC-72 | `tests/test_reports_dates.py::test_trend_counts_events_on_their_own_dates` | trend counts events on their own dates | #33 (güncellendi – gün sayımı yerel saate göre, timeutil) |
| TC-73 | `tests/test_reports_dates.py::test_end_before_start_warns_and_ignores_filter` | end before start warns and ignores filter | #33 |
| TC-74 | `tests/test_reports_dates.py::test_invalid_date_format_warns` | invalid date format warns | #33 |
| TC-75 | `tests/test_reports_dates.py::test_parse_range_cases` | parse range cases | #33 |
| TC-76 | `tests/test_reports_dates.py::test_long_range_is_trimmed` | long range is trimmed | #33 |
| TC-77 | `tests/test_reports_dates.py::test_csv_export_respects_range_and_encoding` | csv export respects range and encoding | #33 (güncellendi – gün sayımı yerel saate göre, timeutil) |
| TC-78 | `tests/test_reports_dates.py::test_csv_rejects_bad_range` | csv rejects bad range | #33 |
| TC-79 | `tests/test_reports_dates.py::test_csv_neutralises_formula_injection` | csv neutralises formula injection | #33 |
| TC-80 | `tests/test_reports_dates.py::test_reports_have_print_rules` | reports have print rules | #33 |
| TC-81 | `tests/test_reports_dates.py::test_chart_functions_edge_cases` | chart functions edge cases | #30 |
| TC-82 | `tests/test_reports_dates.py::test_chart_labels_are_escaped` | chart labels are escaped | #30 |
| TC-83 | `tests/test_seed.py::test_seed_loads_fixed_project` | seed loads fixed project | #34 |
| TC-84 | `tests/test_seed.py::test_seed_is_idempotent` | seed is idempotent | #34 |
| TC-85 | `tests/test_seed.py::test_seed_defects_are_realistic_and_varied` | seed defects are realistic and varied | #35 |
| TC-86 | `tests/test_seed.py::test_reset_then_seed_restores_same_counts` | reset then seed restores same counts | #34 |
| TC-87 | `tests/test_seed.py::test_migration_maps_old_statuses_and_keeps_rows` | migration maps old statuses and keeps rows | Şema geçişi (altyapı) (güncellendi – Şema v3: upgrade çıktısına defects.fix_note eklendi) |
| TC-88 | `tests/test_seed.py::test_migrated_columns_match_fresh_schema` | migrated columns match fresh schema | Şema geçişi (altyapı) |
| TC-89 | `tests/test_seed.py::test_seed_command_line_entry` | seed command line entry | #34 |
| TC-90 | `tests/test_seed.py::test_project_page_lists_seed_data` | project page lists seed data | #34 |
| TC-91 | `tests/test_seed.py::test_project_page_without_seed_shows_hint` | project page without seed shows hint | #34 |
| TC-92 | `tests/test_seed.py::test_init_db_with_demo_loads_seed_on_first_run` | init db with demo loads seed on first run | #34 |
| TC-93 | `tests/test_fix_retest.py::test_validate_move_note_rules` | düzeltme/retest notu zorunluluğu ve uzunluk sınırı. | #16 |
| TC-94 | `tests/test_fix_retest.py::test_note_kind_and_task_move_kind` | hangi geçiş hangi notu ister; task toplu geçişleri doğru sınıflanır. | #16 |
| TC-95 | `tests/test_fix_retest.py::test_defect_log_gaps` | Defect Log satırı önem, durum ve (düzeltilmişse) düzeltme notu taşımalı. | #16 |
| TC-96 | `tests/test_fix_retest.py::test_fix_without_note_is_rejected` | developer notsuz 'Test Bekliyor' yapamaz; durum ve zaman damgası değişmez. | #16 |
| TC-97 | `tests/test_fix_retest.py::test_close_and_reopen_need_retest_note` | QA notsuz kapatamaz ve tekrar açamaz; retest kaydı oluşmaz. | #19 |
| TC-98 | `tests/test_fix_retest.py::test_full_fix_retest_cycle_keeps_every_record` | kaldı -> yeniden düzeltme -> geçti; iki retest kaydı ve son düzeltme notu. | #19 |
| TC-99 | `tests/test_fix_retest.py::test_detail_page_shows_fix_and_retests_escaped` | detay sayfası düzeltme notunu ve retest tablosunu gösterir; metin kaçışlanır. | #16 |
| TC-100 | `tests/test_fix_retest.py::test_task_bulk_fix_requires_note_when_defects_open` | açık defect varken Fix -> Retest notsuz yapılamaz; task ve defect değişmez. | #19 |
| TC-101 | `tests/test_fix_retest.py::test_task_approval_closes_defects_with_retest_record` | QA Approved notla açık defect'leri kapatır ve her biri için 'Geçti' kaydı açar. | #19 |
| TC-102 | `tests/test_fix_retest.py::test_task_without_defects_needs_no_note` | defect'i olmayan task'ta onay için not gerekmez (eski akış bozulmaz). | #19 |
| TC-103 | `tests/test_fix_retest.py::test_seed_defect_log_is_complete` | örnek veride her defect önem, durum ve (düzeltilmişse) not taşır. | #16 |
| TC-104 | `tests/test_fix_retest.py::test_csv_defect_log_has_fix_and_retest_columns` | CSV (Defect Log) düzeltme notu ve son retest sütunlarını taşır. | #16 |
| TC-105 | `tests/test_fix_retest.py::test_csv_neutralises_formula_in_fix_note` | düzeltme notundaki formül CSV'de etkisizleştirilir. | #16 |
| TC-106 | `tests/test_fix_retest.py::test_ops_and_other_dev_cannot_record_fix` | ops ve task'a atanmamış developer düzeltme/retest kaydı yazamaz (403). | #19 |
| TC-107 | `tests/test_fix_retest.py::test_migration_v2_to_v3_keeps_rows` | v2 veritabanına fix_note eklenir, kayıtlar korunur, ikinci çalıştırma etkisiz. | #16 |
| TC-108 | `tests/test_fix_retest.py::test_old_fixed_defect_without_note_is_labelled` | notsuz eski kayıt detayda 'eski kayıt' olarak gösterilir, sayfa çökmez. | #16 |
| TC-109 | `tests/test_review_fixes.py::test_b01_flake8_clean` | proje kodu ve testler flake8 (satır sınırı 100) ile bulgusuz. | #17 B-01 |
| TC-110 | `tests/test_review_fixes.py::test_b02_secret_key_not_hardcoded` | sabit 'degistir-beni' yok; env yoksa her seferinde rastgele anahtar. | #17 B-02 |
| TC-111 | `tests/test_review_fixes.py::test_b03_debug_off_by_default` | debug yalnızca TASKFLOW_DEBUG ile açılır; app.run sabit True değil. | #17 B-03 |
| TC-112 | `tests/test_review_fixes.py::test_b04_csrf_unit_rules` | jeton karşılaştırma ve metot kuralları. | #17 B-04 |
| TC-113 | `tests/test_review_fixes.py::test_b04_post_without_token_is_rejected` | jetonsuz/yanlış jetonlu POST 400 döner ve veritabanını değiştirmez. | #17 B-04 |
| TC-114 | `tests/test_review_fixes.py::test_b04_login_requires_token` | giriş formu da jeton ister; formdaki gizli alanla giriş başarılı olur. | #17 B-04 |
| TC-115 | `tests/test_review_fixes.py::test_b04_every_post_form_has_token` | ekranlardaki her POST formunda CSRF alanı var. | #17 B-04 |
| TC-116 | `tests/test_review_fixes.py::test_b05_b06_new_task_validated_on_server` | geçersiz öncelik, boş başlık, developer olmayan atama reddedilir. | #17 B-05/B-06 |
| TC-117 | `tests/test_review_fixes.py::test_b05_validate_task_form_unit` | Flask'sız task formu doğrulaması. | #17 B-05/B-06 |
| TC-118 | `tests/test_review_fixes.py::test_b06_assign_only_to_developer` | task yalnızca developer'a atanabilir; qa/ops id'si 400 döner. | #17 B-06 |
| TC-119 | `tests/test_review_fixes.py::test_b07_live_sets_live_at_only_on_live` | parametreli sorguya dönüşen Live geçişi live_at'i yalnızca Live'da yazar. | #17 B-07 |
| TC-120 | `tests/test_review_fixes.py::test_b09_reset_asks_for_confirmation` | onaysız reset hiçbir şey silmez; EVET ya da --yes ile siler. | #17 B-09 |
| TC-121 | `tests/test_review_fixes.py::test_b09_reset_on_empty_database` | tabloları olmayan boş veritabanında reset çökmez. | #17 B-09 |
| TC-122 | `tests/test_review_fixes.py::test_b10_assign_history_names_old_and_new` | atama geçmiş notunda eski ve yeni kişi adı yazar. | #17 B-10 |
| TC-123 | `tests/test_ai_openai.py::test_settings_providers_and_defaults` | sağlayıcı seçimi, varsayılan uç noktalar ve anahtar önceliği. | #31 |
| TC-124 | `tests/test_ai_openai.py::test_settings_errors_before_any_request` | eksik/geçersiz ayarda istek atılmadan anlaşılır AIError yükselir. | #31 |
| TC-125 | `tests/test_ai_openai.py::test_openai_request_shape` | OpenAI uyumlu istek Bearer başlığı ve Chat Completions gövdesi taşır. | #31 |
| TC-126 | `tests/test_ai_openai.py::test_openai_text_rejects_bad_shapes` | beklenmeyen Chat Completions yanıtları AIError olur. | #31 |
| TC-127 | `tests/test_ai_openai.py::test_parse_text_handles_code_fence` | model JSON'u ``` içinde dönse de en az 2 alan (önem + öneri) çıkarılır. | #31 |
| TC-128 | `tests/test_ai_openai.py::test_route_saves_openai_analysis` | defect ekranından analiz Chat Completions biçiminde gider, sonuç kaydedilir. | #31 |
| TC-129 | `tests/test_ai_openai.py::test_route_survives_provider_errors` | servis hatasında kullanıcı bilgilendirilir, uygulama çökmez, kayıt bozulmaz. | #31 |
| TC-130 | `tests/test_ai_openai.py::test_cli_entry` | python ai.py ile elle deneme: argüman eksik 2, hata 1, başarı 0 döner. | #31 |
| TC-131 | `tests/test_release.py::test_clean_install_opens_app` | boş veritabanıyla ayrı süreçte açılış; her rolle ana ekranlar 200 döner. | #20 |
| TC-132 | `tests/test_release.py::test_second_start_keeps_data` | ikinci açılış veriyi çoğaltmaz ve hata vermez (aynı veritabanı). | #20 |
| TC-133 | `tests/test_release.py::test_requirements_cover_imports` | requirements.txt kurulum için gereken paketleri listeler. | #20 |
| TC-134 | `tests/test_release.py::test_end_to_end_with_defect_fix_and_retest` | task -> defect -> düzeltme notu -> retest kaldı -> düzeltme -> geçti -> Live. | #20 |
| TC-135 | `tests/test_timezone.py::test_to_local_converts_utc_text` | UTC metni yerel saate çevrilir; boş/bozuk değer çökertmez. | Saat tutarlılığı |
| TC-136 | `tests/test_timezone.py::test_local_zone_default_and_fallback` | varsayılan İstanbul (UTC+3); geçersiz ad sabit UTC+3'e düşer, uygulama çökmez. | Saat tutarlılığı |
| TC-137 | `tests/test_timezone.py::test_seed_writes_utc_like_the_app` | örnek veri UTC yazar; uygulamanın yazdığı CURRENT_TIMESTAMP ile aynı saat dilimi. | Saat tutarlılığı |
| TC-138 | `tests/test_timezone.py::test_pages_and_csv_show_local_time` | detay, geçmiş ve CSV'de saat yerel gösterilir (UTC 22:30 -> 01:30 ertesi gün). | Saat tutarlılığı |
| TC-139 | `tests/test_timezone.py::test_report_day_uses_local_date` | UTC'de 16 Aralık 22:30 olan kayıt, yerel günü olan 17 Aralık'ta sayılır. | Saat tutarlılığı |
| TC-140 | `tests/test_ai_openai.py::test_request_sends_app_user_agent` | istek 'TaskFlow/1.0' kimliğiyle gider (Groq 'Python-urllib' kimliğini 403 ile engelledi; bu değişiklikten sonra gerçek Groq çağrısı başarılı oldu, 16.12.2026). | #31 |
| TC-141 | `tests/test_ai_openai.py::test_http_error_shows_short_reason` | HTTP hata gövdesindeki açıklama kısaltılıp tek satır olarak mesaja eklenir. | #31 |
| TC-142 | `tests/test_metrics.py::test_junit_summary_and_pass_rate` | JUnit özetinden geçen/başarısız/atlanan sayılır; atlananlar paydaya girmez. | #18 |
| TC-143 | `tests/test_metrics.py::test_coverage_lookup` | kapsam JSON'undan dosya ve toplam yüzdesi okunur; olmayan dosya hata verir. | #18 |
| TC-144 | `tests/test_metrics.py::test_defect_stats_counts_open_blocking` | açık Major sayılır, Info açık kalsa da engelleyici sayılmaz, kapanış oranı doğru. | #18 |
| TC-145 | `tests/test_metrics.py::test_targets_follow_sqap_section_7` | hedefler SQAP bölüm 7 ile aynı; karşılaştırma yönü doğru. | #18 |
| TC-146 | `tests/test_metrics.py::test_table_puts_target_and_result_side_by_side` | tabloda her metrik için hedef ve sonuç yan yana; karşılanmayan ✘ ile işaretli. | #18 |
| TC-147 | `tests/test_metrics.py::test_project_defect_log_is_complete` | Defect Log'daki her kayıtta önem, durum, düzeltme ve doğrulama bilgisi var. | #18 |
