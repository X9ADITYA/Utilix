# Utilix: 52-point coverage audit

**Update after this audit:** The table below records the initial audit, not the final state. Subsequent changes added linked shadow-to-simulator cases, intake validation, service points and reading provenance, reasons and actors in decisions, field work orders and rejected results, opt-in session backup, an estimated-versus-actual follow-up, a richer process map, scenario transfer questions and optional case-specific hosted coaching. See [implementation status](Implementation_Status.md) for the current scope. External practitioner review and production validation remain open.

Audited against `Utilix_Product_Todo.md` on 5 December 2026. This is a code-based review of the working tree, not a claim that every path was manually exercised. Files were being updated during the review; re-check the final build and run the complete test suite before release. **Covered** means a reasonable prototype implementation is visible; **Partial** means some material part is missing or needs verification. No entry implies expert validation or production readiness.

| # | Status | Evidence and remaining work |
|---|---|---|
| 1 | Covered | `docs/Sandeep_Message_Research.md` records the owner's guidance; `knowledge/topics.json` cites public vendor material. Do not claim endorsement. |
| 2 | Partial | `pages/8_Knowledge.py` provides a selectable meter-to-bill map. Expand each stage's input, owner, output and handoff. |
| 3 | Partial | `pages/0_Explore_Roles.py` and `pages/2_Exception_Detail.py` combine facts, choices and impacts. Free-text in live cases is recorded, not consistently assessed. |
| 4 | Partial | Explore Roles introduces the manager and shadowing; queue and billing exist in separate pages. The fixed shadowing case does not load as the same case in the operations simulator, and a full guided path is incomplete. |
| 5 | Partial | `engine/explain.py`, case charts and optional `engine/llm.py` offer rule-grounded assistance. No dedicated analyst handoff is implied; make the source of each result clear everywhere. |
| 6 | Covered | Existing role, case and billing pages follow evidence → human decision → status → billing. Organization-specific titles and rights vary. |
| 7 | Partial | `app.py` generates a cycle and shows counts/raw readings; date and readings exist in `data/generate_data.py`. Source and explicit service point are not end-to-end intake fields, and missing versus actual zero deserves a clearer comparison. |
| 8 | Covered | `engine/detect.py` identifies missing, negative and high readings. Hub and case copy state that a spike is not proof of theft or fault. |
| 9 | Partial | `pages/1_Exception_Queue.py` filters type, status, severity and meter and opens detail. It lacks account search, a visible account field/reason per row and reliable return to the previous filter position. |
| 10 | Partial | `engine/decisions.py` tracks time, recommendation, choice and notes; original values survive approved re-read. Accept/Edit currently allow an empty reason; actor identity is absent. Arbitrary correction is not a complete workflow. |
| 11 | Covered | `engine/billing.py` and `pages/3_Billing_Gate.py` enforce the simulation policy, excluding held/escalated accounts and blocking pending releases. Verify live UI after each decision. |
| 12 | Covered | `pages/4_Before_vs_After.py` uses a shared sample for manual/assisted review and warns of familiarity effects. It does not prove real-world productivity gains. |
| 13 | Partial | `engine/challenge.py` separates detector flags from learner marks, and case decisions are recorded. End-to-end evidence provenance and actor/reason coverage need improvement. |
| 14 | Partial | Load, investigate, decide and billing actions exist across pages. `pages/7_Ask_Utilix.py` provides case-aware assistance and fallback; verify the complete journey and ensure local limitations remain explicit. |
| 15 | Partial | Synthetic customers, meters, readings, exceptions and billing exist in `data/` and `engine/`. A separate persistent service-point/work-order model does not; state is session-only. |
| 16 | Partial | `app.py` generates a sample cycle and counts received readings. There is no prepared dataset picker/CSV import and no full user-facing schema or linkage-validation report. |
| 17 | Partial | Distinct missing, negative and spike exceptions exist in detector and guides. The simulator does not model a separate downstream usage/billing exception lifecycle. |
| 18 | Partial | Case explanation and history include readings, average and rule context; fixed shadow case demonstrates 8,844 − 8,100 = 744 against 240. Check every generated case displays comparison window and exact threshold. |
| 19 | Partial | `knowledge/decision.json`, `engine/explain.py` and case page offer actions; evidence varies by exception and explicit unknowns/causal uncertainty should be present for every recommendation. |
| 20 | Partial | Accept/Edit/Reject are implemented by `engine/decisions.py`; the practice step is separate from saving the operational decision. Only reject requires a note; audit trail has no named actor. |
| 21 | Partial | `engine/explain.py` generates why/impact/next; case page labels estimated amounts. Show calculation and synthetic tariff assumptions at every relevant decision, not just elsewhere. |
| 22 | Partial | `knowledge/topics.json` explains CIS, MDMS and VEE with Bynry/Oracle references. Public Itron/Landis research is in `docs/Sandeep_Message_Research.md`, not necessarily linked alongside relevant hub content. |
| 23 | Partial | Meter-to-bill stages appear in hub; role copy mentions field and billing teams. A broader platform map and clearly marked future modules are not fully developed. |
| 24 | Covered | Topic entries link public sources and call the example simulated. Keep any production or partnership claims out of the UI. |
| 25 | Partial | `pages/8_Knowledge.py` offers search, practical topics and reference tabs. Simulator offers Ask Utilix for a selected case, but direct case-to-exact-hub-entry navigation remains limited. |
| 26 | Partial | `knowledge/domain.md` and `topics.json` explain many terms. Confirm every requested term is defined and accessible inline near the case, not just through a separate hub. |
| 27 | Partial | Hub and `knowledge/process.md` describe meter-to-bill and field handoffs. Detailed owner, inputs, outputs and state for each route are not all interactive. |
| 28 | Partial | `knowledge/technical.json` contains field names, types and examples; detailed source, meaning, units and example API-like structure are not uniformly supplied. |
| 29 | Partial | `knowledge/decision.json` and guides describe types/actions and billing treatments. Full policy/evidence/authority/result matrices and editable thresholds are not complete. |
| 30 | Partial | Generated accounts and meters are linked and categorized with tariffs. An explicit service-point entity and clear customer-versus-account explanation need verification. |
| 31 | Partial | `data/generate_data.py` stores meter type, installation date and account; detection can identify possible replacement. Case presentation does not consistently show full relationship and replacement context. |
| 32 | Partial | Generated readings include periods and dates. Field results and original values are kept in the current session, but source provenance and durable, distinct correction events are incomplete. |
| 33 | Partial | Explanation and knowledge include consumption, history and rollover. Check that multiplier and replacement cases cannot be interpreted using simple subtraction without the relevant context. |
| 34 | Partial | Detector and `knowledge/scenarios.json` cover missing, negative and spike examples; `pages/0_Explore_Roles.py` has a verified genuine spike transfer case. A complete practical workflow for every contrasting case needs verification. |
| 35 | Partial | Billing shows cycle, calculated results, statuses and labelled estimates. A later actual-read reconciliation workflow is not implemented. |
| 36 | Covered | `data/generate_data.py` and simulator copy use synthetic examples. Re-audit any new imported dataset before inclusion. |
| 37 | Partial | Generator has account/meter links, customer types and seasonal variation. Domain realism and both genuine/error patterns need review by a utility practitioner. |
| 38 | Partial | Shadowing and learning support choices and written reflection, but do not reliably assess all required beginner concepts or explanations without hosted AI. |
| 39 | Partial | `tests/test_workflow.py` tests planted detection; rules/local guidance/optional hosted AI are discussed. Avoid generalizing detector accuracy beyond synthetic test cases. |
| 40 | Partial | The operator can work cases and the billing gate. An independent industry practitioner has not validated the workflow. |
| 41 | Partial | Recommendation and human controls exist with a decision log. All actions should require reason and audit should distinguish rule recommendation from AI wording. |
| 42 | Partial | `pages/5_Learning_Mode.py` and `knowledge/scenarios.json` use reusable scenarios/scoring, and role shadowing adds a second case. The same interactive learning loop is not yet demonstrated across all three requested exception types. |
| 43 | Covered | `engine/challenge.py` and `pages/4_Before_vs_After.py` use one 40-reading sample, separate flags and trainee scoring, and disclose familiarity. |
| 44 | Partial | Scenarios describe operational and billing impact. Ensure each learning activity connects the technical signal to an explicit business consequence. |
| 45 | Partial | Hub explains basics and shadowing offers hints. Inline help is not consistently available in all simulator steps. |
| 46 | Partial | Role transfer gives a clearly synthetic flat-rate example; `engine/billing.py` models tiered training tariffs. There is no complete side-by-side accepted-versus-corrected bill comparison for every case. |
| 47 | Partial | Case and knowledge explain potential impact; projected rupee values are not proven losses. Show the underlying formula and tariff assumptions directly for each estimate. |
| 48 | Partial | `engine/decisions.py` records and approves a simulated re-read, preserving original evidence. There is no full service-point/dispatcher/work-order model or explicit field-result rejection route. |
| 49 | Partial | Role page provides staged shadowing, hints, branching consequences and a contrasting transfer question. The shadow case and generated operational cycle are separate; no full animated story or measured transfer assessment yet. |
| 50 | Partial | Role shadowing supports free text and optional hosted feedback with a local explanation. The simulator stores free-text reflection without assessment, and a case-aware follow-up conversation is limited. |
| 51 | Partial | Focus remains a manager's meter-to-bill case and tests cover many units. Run full end-to-end tests and obtain external practitioner review; neither a screenshot nor passing tests validates utility realism. |
| 52 | Covered | `docs/Sandeep_Message_Research.md` lists assumptions and questions; keep encouragement separate from requirements and partnership claims. |

## Release blockers and next checks

1. Exercise role → simulated case → human decision → field result → approval → billing and check output and audit state after every step, including rejecting and invalid inputs.
2. Require a reason for all operational decisions, include a simulated actor and preserve all original/verified/approved reading events. Add field rejection and work-order state.
3. Add validated intake/service-point provenance, data dictionary completeness, scenario-to-simulator continuity and a consistently grounded coach across the requested cases.
4. Decide and verify session persistence, deployment configuration, secrets, accessible responsive UI and failure behavior. Existing session state is not durable storage.
5. Ask an actual utility practitioner to review evidence, policies, handoffs and outcomes. No internal implementation can substitute for that external review.
