# Utilix QA report

## Competition fix verification

**25 tests passed** on Python 3.10. New coverage checks direct case entry, case-review restart, the shared 40-reading sample, separate trainee and detector scores, and invalidation of a stale billing CSV.

Browser check: from a fresh session, Start case opened learner review. In Before vs After, submitting no assisted selections recorded zero trainee finds and three misses. The rule-based detector independently reported three finds on the same sample.


## Result

**PASS - 22 tests passed.** The app was exercised with deterministic synthetic data, with and without a loaded billing cycle. Manual browser review used Edge at 1920 x 1080 and 100% zoom. All requested screenshots are 1920 x 1080.

Run used:

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
pytest -q -p no:cacheprovider
```

Result: `22 passed` in 33.16 seconds. Pytest reported one non-blocking dependency deprecation warning from `anyio` about `CallSpec2`; no test failed.

## Acceptance checklist

| # | Acceptance check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Seeded generator returns 500 accounts, the 400/100 customer mix, and 13 rows per meter. | PASS | `tests/test_generator.py::test_default_data_is_reproducible_complete_and_rule_clean` |
| 2 | Truth data contains 30 planted faults with the specified type and subtype counts. | PASS | `tests/test_generator.py::test_default_data_is_reproducible_complete_and_rule_clean` |
| 3 | Detection finds every planted fault with no more than 3 false positives. | PASS | `tests/test_workflow.py::test_detection_matches_all_planted_labels` compares detected meter IDs and labels with the truth data. |
| 4 | Rollover, replacement, and seasonal cases receive the expected subtype labels. | PASS | `tests/test_workflow.py::test_detect_subtypes_and_impact_formulas` |
| 5 | Rollover corrected units use the configured register maximum formula. | PASS | `tests/test_workflow.py::test_tariff_and_explanation_placeholders` |
| 6 | Estimated impacts match the tariff-based formulas. | PASS | `tests/test_workflow.py::test_detect_subtypes_and_impact_formulas` |
| 7 | Explanation templates contain no unfilled placeholders. | PASS | `tests/test_workflow.py::test_tariff_and_explanation_placeholders`; `knowledge/PLACEHOLDERS.md` |
| 8 | Accept, reject-with-reason, hold, re-read, and supervisor transitions are valid and logged. | PASS | `tests/test_workflow.py::test_decision_transitions_and_log_shape` |
| 9 | Billing release is blocked while any exception is Pending. | PASS | `tests/test_workflow.py::test_billing_excludes_unresolved_and_never_bills_invalid_units` |
| 10 | Held and Escalated rows are excluded; resolved invalid readings are estimated, never billed as negative or missing. | PASS | `tests/test_workflow.py::test_billing_excludes_unresolved_and_never_bills_invalid_units` and `test_billing_excludes_held_and_escalated` |
| 11 | Challenge contains 40 rows and 3 faults; scoring reports found, false alarms, and misses. | PASS | `tests/test_workflow.py::test_challenge_scoring_and_learning_scoring` |
| 12 | Scenario scoring is 0-3 and competency level boundaries match the specification. | PASS | `tests/test_workflow.py::test_challenge_scoring_and_learning_scoring` |
| 13 | Home and every app page open; theme and local no-key operation are checked. | PASS* | `tests/test_app_smoke.py::test_app_and_all_pages_open_with_and_without_a_cycle`; visual review; offline fallback tests. |
| 14 | Dashboard opens before any decisions are made. | PASS | The smoke test opens Dashboard with an empty decision log and Pending exceptions. |
| 15 | Custom rates produce the expected rounded counts and retain at least one of each fault type. | PASS | `tests/test_generator.py::test_custom_rates_are_rounded_and_warn_above_twenty_percent` |
| 16 | Injected faults on clean meters are deterministic and detected as the selected type. | PASS | `tests/test_workflow.py::test_simulation_injection_is_copy_and_detectable` |
| 17 | Local retrieval ranks the rollover entry first; copilot answers with source names and no API key. | PASS | `tests/test_workflow.py::test_copilot_retrieval_and_offline_fallback` |
| 18 | LLM returns `None` without a key; unsafe numeric rewrites fall back to the original text. | PASS | `tests/test_workflow.py::test_llm_fallback_and_rewrite_number_guard` |
| 19 | Learner mode withholds the recommendation until submission and scores the submitted answer. | PASS | `tests/test_app_smoke.py::test_learner_mode_withholds_recommendation_until_submission`; browser navigation check. |
| 20 | Home and sidebar logo, Knowledge tabs, and Reset demo render without errors. | PASS | AppTest page smoke coverage; manual browser check of the four Knowledge tabs; `test_reset_demo_clears_loaded_cycle_without_errors`. |

`*` The app and its no-key fallback ran locally without network-dependent features. The machine was not physically disconnected from the internet during QA, so a network-isolation test is **not claimed**. Python 3.13 was used for this run; Python 3.10 was not separately exercised.

## Manual checks

- Purple-and-white theme, logo on white, readable controls, and key screens were reviewed at 100% zoom.
- Reset demo clears a loaded cycle without raising an AppTest exception.
- Knowledge renders Glossary, Process, Data dictionary, and Decision rules.
- The live learner-mode switch now persists when navigating between pages. QA found that the original page-scoped widget state reset on navigation; `engine/ui.py` keeps widget state separate from the required session values. Regression coverage is in `tests/test_app_smoke.py`.
- Diagrams were rendered from their Mermaid sources to SVG and 2x PNG. Screenshots were checked at 1920 x 1080.

## Scope and limitations

- All displayed readings, customers, tariffs, and bills are synthetic. No real utility/customer data was used.
- This project has a local rule-and-knowledge-based workflow. The anomaly score is supporting evidence, not an automatic decision. A hosted LLM rewrite is optional; the local templates and knowledge answers remain available without an API key.
- Test coverage is currently grouped in `test_generator.py`, `test_workflow.py`, and `test_app_smoke.py`; the workflow cases are not split into one file per engine module.
- No pitch deck source file was present in the repository. `DEMO_SCRIPT.md` lists the exact deck changes for the deck owner to apply.

## Assumptions

- Unless changed in Simulation settings, the demo uses seed 42, 500 accounts, and billing period 2026-11.
- The offline laptop has Python 3.10+ and the listed dependencies installed before it is disconnected from the internet.
- The pitch deck is maintained outside this repository, so the deck edits are instructions rather than direct changes to a presentation file.
