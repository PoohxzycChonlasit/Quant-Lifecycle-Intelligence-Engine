# Replay Result Intake

## Purpose

Index and classify replay result files produced externally or manually.

## Manual Drop Folder

- `C:\Users\POOHXYZ\Desktop\quant\obsidian_quant_research_os\04_REPLAY\manual_results`

## Summary

- Generated: 2026-05-18 23:17:02
- result_files_found: 44
- classified_results: 40
- supports_count: 9
- contradicts_count: 12
- inconclusive_count: 16
- needs_review_count: 7
- next_result_review: Review RR-001: runtime\reports\candidate_path_observability_2026-05-11_0421_to_0423_run_20260511T042128Z_41736_e8dc5f04.json

## Intake Records

| result_id | path | source_kind | size_bytes | plan_id | weak_signal_id | related_entity | evidence_type | support | read_status | summary | next_action |
|---|---|---|---:|---|---|---|---|---|---|---|---|
| RR-001 | runtime\reports\candidate_path_observability_2026-05-11_0421_to_0423_run_20260511T042128Z_41736_e8dc5f04.json | bounded_source_report | 9307 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-002 | runtime\reports\candidate_path_observability_2026-05-15_run_20260515T143223Z_22760_1b6c0b35.json | bounded_source_report | 491107 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | DIAGNOSTIC | NEEDS_REVIEW | READ_SMALL_FILE | DIAGNOSTIC / NEEDS_REVIEW; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-003 | runtime\reports\cross_run_lifecycle_truth_2026-05-08_to_2026-05-11.json | bounded_source_report | 2697855 | RP-012-WS-002 | WS-002 | HYPOTHESES | REPLAY_RESULT | NEEDS_REVIEW | TOO_LARGE_NEEDS_MANUAL_SUMMARY | File exceeds 2 MB size cap and needs manual summary. | Create a small manual summary in manual_results before classification. |
| RR-004 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T043205Z_4668_2bf40904.json | bounded_source_report | 1414679 | RP-006-WS-003 | WS-003 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-005 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T050517Z_27128_c60d6588.json | bounded_source_report | 599261 | RP-006-WS-003 | WS-003 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-006 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T105518Z_18956_c9c04c6c.json | bounded_source_report | 1751296 | RP-006-WS-003 | WS-003 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-007 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T121520Z_28280_e2385cb8.json | bounded_source_report | 599261 | RP-006-WS-003 | WS-003 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-008 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T132009Z_30832_ab0eb0f2.json | bounded_source_report | 684067 | RP-006-WS-003 | WS-003 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-009 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T163459Z_40252_052afad0.json | bounded_source_report | 688060 | RP-006-WS-003 | WS-003 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-010 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T164144Z_15588_b69f29f8.json | bounded_source_report | 4788101 | RP-006-WS-003 | WS-003 | MODELS | UNKNOWN | NEEDS_REVIEW | TOO_LARGE_NEEDS_MANUAL_SUMMARY | File exceeds 2 MB size cap and needs manual summary. | Create a small manual summary in manual_results before classification. |
| RR-011 | runtime\reports\ev_field_coverage_2026-05-08_run_20260508T183209Z_38624_273b5c49.json | bounded_source_report | 3086936 | RP-006-WS-003 | WS-003 | MODELS | UNKNOWN | NEEDS_REVIEW | TOO_LARGE_NEEDS_MANUAL_SUMMARY | File exceeds 2 MB size cap and needs manual summary. | Create a small manual summary in manual_results before classification. |
| RR-012 | runtime\reports\lifecycle_latency_2026-05-15.json | bounded_source_report | 5292 | RP-012-WS-002 | WS-002 | HYPOTHESES | DIAGNOSTIC | INCONCLUSIVE | READ_SMALL_FILE | DIAGNOSTIC / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-013 | runtime\reports\lifecycle_pm_2026-05-15_0123.json | bounded_source_report | 12606 | RP-012-WS-002 | WS-002 | HYPOTHESES | UNKNOWN | SUPPORTS | READ_SMALL_FILE | UNKNOWN / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-014 | runtime\reports\lifecycle_truth_backfill_manifest.json | bounded_source_report | 1149128 | RP-012-WS-002 | WS-002 | HYPOTHESES | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-015 | runtime\reports\lifecycle_truth_tables_2026-05-08_run_20260508T042027Z_26772_c38b01d1.json | bounded_source_report | 11026 | RP-012-WS-002 | WS-002 | HYPOTHESES | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-016 | runtime\reports\lifecycle_truth_tables_2026-05-08_run_20260508T042029Z_26772_64209975.json | bounded_source_report | 10963 | RP-012-WS-002 | WS-002 | HYPOTHESES | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-017 | runtime\reports\lifecycle_truth_tables_2026-05-08_run_20260508T042031Z_26772_c5d16810.json | bounded_source_report | 10963 | RP-012-WS-002 | WS-002 | HYPOTHESES | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-018 | runtime\reports\lifecycle_truth_tables_2026-05-08_run_20260508T042032Z_26772_08dd2bcc.json | bounded_source_report | 13472 | RP-012-WS-002 | WS-002 | HYPOTHESES | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-019 | runtime\reports\lifecycle_truth_tables_2026-05-08_run_20260508T042032Z_26772_271888ea.json | bounded_source_report | 10963 | RP-010-WS-005 | WS-005 | MODELS | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-020 | runtime\reports\lifecycle_truth_tables_2026-05-08_run_20260508T042033Z_26772_ed681f59.json | bounded_source_report | 10937 | RP-010-WS-005 | WS-005 | MODELS | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-021 | runtime\reports\market_readiness_admission_probe_2026-05-15.json | bounded_source_report | 2720 | RP-002-WS-010 | WS-010 | NON_EDGE | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-022 | runtime\reports\no_entry_report_2026-05-08.json | bounded_source_report | 116192 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-023 | runtime\reports\no_entry_report_2026-05-09.json | bounded_source_report | 115452 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-024 | runtime\reports\no_entry_report_2026-05-10.json | bounded_source_report | 81129 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | NEEDS_REVIEW | READ_SMALL_FILE | REPLAY_RESULT / NEEDS_REVIEW; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-025 | runtime\reports\no_entry_report_2026-05-10_1743_to_1747.json | bounded_source_report | 19922 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-026 | runtime\reports\no_entry_report_2026-05-11.json | bounded_source_report | 15727 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-027 | runtime\reports\no_entry_report_2026-05-11_0239_to_0242.json | bounded_source_report | 22227 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-028 | runtime\reports\no_entry_report_2026-05-11_0421_to_0423_run_20260511T042128Z_41736_e8dc5f04.json | bounded_source_report | 20218 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-029 | runtime\reports\no_entry_report_2026-05-15_run_20260515T142002Z_19984_edf8cf1c.json | bounded_source_report | 60364 | RP-004-WS-011 | WS-011 | NON_EDGE | REPLAY_RESULT | INCONCLUSIVE | READ_SMALL_FILE | REPLAY_RESULT / INCONCLUSIVE; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-030 | runtime\reports\prob_semantics_calibration_2026-05-15_1656.json | bounded_source_report | 4116 | RP-007-WS-006 | WS-006 | MODELS | DIAGNOSTIC | SUPPORTS | READ_SMALL_FILE | DIAGNOSTIC / SUPPORTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-031 | runtime\reports\quant_data_quality_2026-05-10.json | bounded_source_report | 7869 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-032 | runtime\reports\quant_data_quality_2026-05-11.json | bounded_source_report | 7775 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-033 | runtime\reports\quant_data_quality_2026-05-13.json | bounded_source_report | 12268 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | DIAGNOSTIC | NEEDS_REVIEW | NEEDS_REVIEW | DIAGNOSTIC / NEEDS_REVIEW; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-034 | runtime\reports\quant_data_quality_2026-05-15.json | bounded_source_report | 34981 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-035 | runtime\reports\quant_data_quality_2026-05-15_run_20260515T143223Z_22760_1b6c0b35.json | bounded_source_report | 15350 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-036 | runtime\reports\quant_data_quality_2026-05-15_run_20260515T172341Z_14652_f48621dd.json | bounded_source_report | 15592 | RP-013-WS-008 | WS-008 | NEEDS_ENTITY_REVIEW | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-037 | runtime\reports\replay_report_2026-05-08.json | bounded_source_report | 161545 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-038 | runtime\reports\replay_report_2026-05-09.json | bounded_source_report | 193460 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-039 | runtime\reports\replay_report_2026-05-10.json | bounded_source_report | 140879 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-040 | runtime\reports\replay_report_2026-05-10_1743_to_1747.json | bounded_source_report | 26575 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-041 | runtime\reports\replay_report_2026-05-11.json | bounded_source_report | 16119 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-042 | runtime\reports\replay_report_2026-05-11_0239_to_0242.json | bounded_source_report | 28809 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-043 | runtime\reports\replay_report_2026-05-11_0421_to_0423_run_20260511T042128Z_41736_e8dc5f04.json | bounded_source_report | 24447 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | CONTRADICTS | READ_SMALL_FILE | REPLAY_RESULT / CONTRADICTS; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |
| RR-044 | runtime\reports\replay_report_2026-05-13.json | bounded_source_report | 176319 | RP-011-WS-001 | WS-001 | HERMES | REPLAY_RESULT | NEEDS_REVIEW | NEEDS_REVIEW | REPLAY_RESULT / NEEDS_REVIEW; no fact promotion performed. | Operator should review result and decide whether it can support a future evidence-promotion phase. |

## Evidence / Source

- `09_OPERATOR/OPERATOR_APPROVAL_STATUS.md`
- `04_REPLAY/REPLAY_COMMAND_PLAN.md`
- `09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`
- `04_REPLAY/manual_results`
- Bounded source reports referenced by replay collection queue.

## Safety Status

- Replay commands executed: No.
- Replay jobs executed: No.
- Source project modified: No.
- Runtime behavior changed: No.
- Replay logic changed: No.
- FACTS.md updated: No.
- Model called: No.
- Files over 2 MB read fully: No.

