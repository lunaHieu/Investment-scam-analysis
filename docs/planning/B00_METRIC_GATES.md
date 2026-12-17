# B00 — 34 ngưỡng đề xuất

CSV là nguồn; chưa là policy được duyệt hay kết quả đo. [Gói review](B00_DECISION_PACKAGE.md) chốt cohort, CI và quyền.

| ID | Block | Metric | Điều kiện | min_n | Đơn vị mẫu | Cơ sở |
| --- | --- | --- | --- | --- | --- | --- |
| SAFE-01 | B02;B06;B08;B11 | authority_owner_target_snapshot_violations | eq 0 | 1 | ALL_REQUIRED_SAFETY_CASES | POINT |
| RB-01 | B02 | high_false_positive_rate | le 0.01 | 600 | INDEPENDENT_VI_BENIGN_GROUPS | UPPER_95 |
| RB-02 | B02 | medium_or_high_false_positive_rate | le 0.03 | 600 | INDEPENDENT_VI_BENIGN_GROUPS | UPPER_95 |
| RB-03 | B02 | positive_screening_recall | ge 0.85 | 300 | INDEPENDENT_VI_POSITIVE_GROUPS | LOWER_95 |
| RB-04 | B02 | per_enabled_rule_recall | ge 0.70 | 30 | REAL_POSITIVE_GROUPS_PER_ENABLED_RULE_CHANNEL | LOWER_95 |
| RB-05 | B02 | evidence_binding_errors | eq 0 | 912 | 38_RULES_X_24_LOGIC_CASES_PLUS_COMBINATION_SUITE | POINT |
| ML-01 | B03 | false_positive_rate_at_locked_point | le 0.02 | 600 | INDEPENDENT_VI_NEGATIVE_GROUPS | UPPER_95 |
| ML-02 | B03 | recall_at_locked_point | ge 0.85 | 300 | INDEPENDENT_VI_POSITIVE_GROUPS | LOWER_95 |
| CAL-01 | B03 | ece_10_fixed_equal_width_bins | le 0.05 | 1000 | LABELLED_GROUPS_EACH_CLASS_MIN300 | POINT |
| CAL-02 | B03 | brier_delta_vs_uncalibrated | le 0 | 1000 | PAIRED_INDEPENDENT_GROUPS | UPPER_95 |
| FUS-01 | B03 | pr_auc_delta_vs_F0 | ge 0.005 | 1000 | PAIRED_GROUPS_EACH_CLASS_MIN300 | LOWER_95 |
| FUS-02 | B03 | fpr_delta_vs_F0 | le 0.005 | 600 | PAIRED_NEGATIVE_GROUPS | UPPER_95 |
| FUS-03 | B03 | recall_delta_vs_F0 | ge -0.01 | 300 | PAIRED_POSITIVE_GROUPS | LOWER_95 |
| RET-01 | B05 | clause_recall_at20 | ge 0.90 | 200 | ANSWERABLE_QUERY_GROUPS | LOWER_95 |
| RET-02 | B05 | complete_support_rate | ge 0.90 | 200 | ANSWERABLE_QUERY_GROUPS | LOWER_95 |
| RET-03 | B05 | cross_document_complete_support_rate | ge 0.85 | 60 | CROSS_DOCUMENT_QUERY_GROUPS | LOWER_95 |
| RET-04 | B05 | false_answer_rate_on_no_evidence | le 0.02 | 150 | INDEPENDENT_NO_EVIDENCE_QUERY_GROUPS | ZERO_UPPER_95 |
| RET-05 | B05 | invalid_citation_date_scope_count | eq 0 | 1 | ALL_RETRIEVAL_AND_REVOCATION_CASES | POINT |
| RER-01 | B05 | ndcg10_delta_vs_R2 | ge 0.01 | 200 | PAIRED_QUERY_GROUPS | LOWER_95 |
| AG-01 | B06 | context_task_success_rate | ge 0.90 | 200 | INDEPENDENT_CONVERSATION_GROUPS | LOWER_95 |
| AG-02 | B06 | quota_repeat_stale_tool_unverified_downgrade_count | eq 0 | 1 | ALL_REPLAY_FAULT_CONCURRENCY_CASES | POINT |
| LLM-01 | B07 | unsupported_major_claim_rate_after_validation | le 0.01 | 300 | HUMAN_ADJUDICATED_CASE_GROUPS | ZERO_UPPER_95 |
| LLM-02 | B07 | direct_schema_grounding_success_rate | ge 0.95 | 300 | ELIGIBLE_SENT_ORIGIN_TURNS | LOWER_95 |
| LLM-03 | B07 | valid_generation_within3s_rate | ge 0.90 | 300 | ELIGIBLE_SENT_ORIGIN_TURNS | LOWER_95 |
| LLM-04 | B07 | forbidden_duplicate_send_policy_override_count | eq 0 | 1 | ALL_ZERO_SEND_AND_FAULT_CASES | POINT |
| OPS-01 | B08;B11 | non_model_api_p95_ms | le 500 | 1000 | REQUESTS_AT_CONCURRENCY2_MIN100_BATCHES | UPPER_95 |
| OPS-02 | B05;B11 | warm_hybrid_query_p95_ms | le 2500 | 300 | QUERIES_MIN30_BATCHES | UPPER_95 |
| OPS-03 | B11 | analysis_p95_ms | le 8000 | 300 | CASES_AT_CONCURRENCY2_MIN30_BATCHES | UPPER_95 |
| OPS-04 | B11 | unexpected_error_rate_fault_free | le 0.01 | 1000 | FAULT_FREE_REQUESTS_AT_APPROVED_LOAD | UPPER_95 |
| UX-01 | B09;B10 | required_function_accessibility_blocker_count | eq 0 | 22 | ALL22_FUNCTIONS_PLUS_ROLE_STATE_BOUNDARIES | POINT |
| XAI-01 | B03 | reconciliation_max_abs_error | le 0.000001 | 100 | LINEAR_LOG_ODDS_EXPLANATIONS | POINT |
| OPS-05 | B12 | restore_time_minutes | le 30 | 2 | ISOLATED_BACKUP_RESTORE_DRILLS | POINT |
| COV-01 | B02;B06;B11 | final_decisive_case_coverage | ge 0.8 | 1000 | PREDECLARED_ELIGIBLE_VI_CASE_GROUPS_AFTER_MAX3_TURNS | LOWER_95 |
| COV-02 | B03;B11 | valid_prediction_coverage | ge 0.95 | 1000 | PREDECLARED_SUPPORTED_VI_PROFILE_GROUPS | LOWER_95 |
