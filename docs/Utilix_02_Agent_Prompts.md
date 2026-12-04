# Utilix: AI Agent Prompts

**Product:** Utilix, "Detect the Flaw, Transform the Flow." An interactive, software-based workflow simulator with AI-assisted intelligence for the meter-to-bill exception workflow. Built for the Digital Operations Manager (and the AI-enabled Utility Analyst), as Sandeep (Bynry) described it.

## STEP-BY-STEP: HOW TO GIVE THESE PROMPTS TO YOUR AI AGENT

**Before you start (10 minutes)**
1. Make a folder called `utilix` on your computer. Inside it create `docs/` and `assets/`.
2. Put `Utilix_Project_Spec.md` and this prompts file (as `Utilix_Agent_Prompts.md`) in `docs/`. Put the logo image in `assets/utilix_logo.png`. Copy the diagram PNGs into `docs/diagrams/`.
3. Install Python 3.10 or newer and Git. Run `git init` inside `utilix`.
4. Open your AI agent (Claude Code, Cursor, Copilot agent, Codex or similar) **inside the `utilix` folder** so it can see the files. If your agent cannot read files, paste the spec first, in parts if needed.

**First message (orientation, do not skip)**
5. Send: `Read docs/Utilix_Project_Spec.md fully. Summarise the product in 10 bullets and list the 5 things you are least sure about. Do not write code yet.` Read the answer. If it misunderstands something, correct it now, because it will carry that into every file.

**For every prompt after that (the loop)**
6. Open a **new chat** for each prompt (keeps the agent focused). Paste the **SHARED CONTEXT BLOCK** first, then the prompt, in one message. Add: `The spec is in docs/Utilix_Project_Spec.md. Follow it and the contracts exactly.`
7. Let it finish. Run `pytest` and `streamlit run app.py`. Click through what it built.
8. If something is wrong, reply with the exact error or what you saw on screen. Do not let it rename functions, columns or files. If it tries, say: `Do not change the contracts. Fix your code to match them.`
9. When it works, save: `git add . && git commit -m "Prompt N done"`. Then go to the next prompt. A bad prompt can then be undone with `git checkout .`.

**Order to run them (one person, one agent)**

| Step | Prompt | What you get |
|---|---|---|
| 1 | 0 | Skeleton, theme, logo, helpers |
| 2 | 1, then 2 | Data generator, knowledge files |
| 3 | 3 | Detection engine |
| 4 | 5 | Billing and decision log |
| 5 | 15 | Simulation (Control Room engine, fault injection) |
| 6 | 4 | Explanations |
| 7 | 16 | Optional AI layer and copilot logic |
| 8 | 6, 7, 8 | Home / Control Room, queue, detail, billing gate |
| 9 | 9, 10, 11, 17 | Dashboard, before/after, learning (incl. learner mode), Ask Utilix and Knowledge pages |
| 10 | 13 | QA and tests |
| 11 | 12, 14 | Diagrams, demo script, screenshots, deck edits |

**Two teams working in parallel:** Team A (engine) does 1, 2, 3, 5, 15, 4, 16. Team B (screens) waits until Prompt 0 is committed, then builds 6 to 11 and 17 against the contracts (screens can use stubbed data until the engine is ready). Merge after Prompt 5 and again after Prompt 16.

**Rules of thumb**
- One prompt, one commit. Never run two prompts in the same chat.
- If the agent says "I assumed X", check X against the spec.
- If you run out of time, the **must-have** set is Prompts 0, 1, 2, 3, 4, 5, 6, 7, 8, 9. Everything else is bonus, in this order: 15, 10, 11, 17, 16.
- **Single-shot option** (for agents that can run long): paste the Shared Context Block and then: `Build the whole project in the phases of Spec section 17. After each phase, run the tests, list what works, and wait for my "continue".`

---

## SHARED CONTEXT BLOCK (paste before every prompt)

```
PROJECT: Utilix, a small, working simulator of the meter-to-bill exception workflow for a utility.
It loads SIMULATED meter readings, flags missing / negative / abnormal readings, explains WHY each was
flagged, the business IMPACT and the NEXT STEP, lets a human ACCEPT / EDIT / REJECT the recommendation,
and releases only validated data to billing. It also has a Control Room to simulate a billing cycle and inject faults live, a before-vs-after challenge, an AI copilot
(Ask Utilix) answering from a knowledge repository, and a learning mode plus learner mode where a fresher practises the same workflow. Primary user: Digital Operations Manager.
Context: academic competition prototype (BizFest 2.0). Data is entirely synthetic. No real utility data.

STACK: Python 3.10+, Streamlit (multipage), pandas, numpy, plotly, scikit-learn (optional). Fully offline.
No database server. Deterministic: seed=42 everywhere unless stated.
BRAND: product name is spelled Utilix (one l). Tagline "Detect the Flaw, Transform the Flow." Logo: assets/utilix_logo.png, show on white only.
THEME: purple and white only. primary #4A36C2, deep #2A1A80, lavender #EFEBFF, text #171044, bg white.
Clean, large, readable UI. Use plain words, no jargon in the UI.

SOURCE OF TRUTH: Utilix_Project_Spec.md (attached). Follow it exactly.

FOLDER STRUCTURE (do not rename):
utilix/ app.py, pages/{1_Exception_Queue,2_Exception_Detail,3_Billing_Gate,4_Before_vs_After,5_Learning_Mode,6_Dashboard,7_Ask_Utilix,8_Knowledge}.py,
assets/utilix_logo.png, data/generate_data.py,
engine/{detect,explain,billing,decisions,scoring,challenge,knowledge,llm,copilot,simulation,ui}.py,
knowledge/{domain.md,process.md,technical.json,decision.json,scenarios.json}, tests/, .streamlit/config.toml, requirements.txt

FUNCTION CONTRACTS (exact names, arguments and return shapes):
- data.generate_data.generate(seed=42, n_accounts=500, current_period="2026-11", rates=None) -> dict(customers, meters, readings, truth)
  rates = {missing: 0.03, negative: 0.01, spike: 0.02} by default; at least 1 of each type is always planted
- engine.knowledge.load_knowledge() -> dict(technical, decision, scenarios, domain_md, process_md)
- engine.detect.detect_exceptions(readings, customers, meters, knowledge, current_period) -> DataFrame
  columns: exception_id, meter_id, account_id, customer_type, zone, billing_period, exception_type, subtype,
  severity, previous_reading, current_reading, units_consumed, avg_units, ratio, corrected_units,
  consecutive_missing, estimated_impact_inr, anomaly_score, status ("Pending")
  exception_type in {MISSING_READING, NEGATIVE_CONSUMPTION, ABNORMAL_SPIKE}
  subtype in {None, POSSIBLE_ROLLOVER, POSSIBLE_METER_REPLACEMENT, READING_ERROR, SEASONAL_PATTERN_MATCH}
  severity in {High, Medium, Low}; status in {Pending, Resolved, Held, Escalated}
- engine.explain.explain(exception_row, readings, knowledge) -> dict(why, impact, next, causes, actions, recommended_action_id, confidence)
- engine.billing.tariff_bill(units, customer_type) -> float
- engine.billing.build_billing_run(readings, exceptions_df, customers, current_period) -> (billable_df, excluded_df)
- engine.billing.can_release(exceptions_df) -> (bool, reason_text)
- engine.decisions.apply_decision(exceptions_df, log, exception_id, decision, chosen_action_id, note, knowledge) -> (exceptions_df, log)
  decision in {Accept, Edit, Reject}; Reject requires a non-empty note; log item keys: timestamp, exception_id,
  ai_recommended_action_id, human_decision, chosen_action_id, note
- engine.challenge.build_challenge(readings, exceptions_df, customers, seed=7) -> DataFrame (40 rows, exactly 3 faulty)
- engine.scoring.score_scenario(answer, scenario) -> dict(points, max_points, feedback); engine.scoring.summarise(results) -> dict(total, max, percent, level)
- engine.scoring.score_decision(learner_answer, explanation) -> dict(points, max_points, feedback); learner_answer = {cause_id, action_id, treatment}
- engine.simulation.inject_exception(readings, meters, customers, meter_id, exception_type, period, seed=1) -> new readings DataFrame
- engine.llm.generate(system, prompt, max_tokens=300) -> str | None   (None if no key or on any error; 8 s timeout)
- engine.copilot.build_index(knowledge) -> list[dict(chunk_id, source, text)]; retrieve(question, index, k=4) -> list[dict];
  answer(question, knowledge, exception_row=None, readings=None) -> dict(answer, sources, used_llm)
- Session state keys: cycle_loaded, readings, customers, meters, exceptions, decision_log, selected_exception_id, challenge_state, learn_state, learner_mode, chat_history, use_llm

RULES: Do not invent new columns, files or function names. Put thresholds in knowledge/technical.json, wording and actions in
knowledge/decision.json, never hard-code them. Add docstrings and a small pytest for everything you write. Keep code simple and readable.
Never use real customer or company data. Do not add features that are not in the spec. The AI may advise but never changes a status or a number by itself; humans decide.
DEFINITION OF DONE: code runs offline, tests pass, acceptance criteria below are met, and you list any assumptions you made.
```

---

## PROMPT 0: Repo skeleton and integration (do this first)

```
ROLE: Lead engineer.
TASK: Create the Utilix repository skeleton exactly as in the folder structure. Do not implement logic yet.
1. Create all folders and empty modules with the exact function signatures from the contracts, each raising NotImplementedError
   and with a docstring describing inputs and outputs.
2. requirements.txt: streamlit, pandas, numpy, plotly, scikit-learn, pytest.
3. .streamlit/config.toml with the purple and white theme (primaryColor #4A36C2, backgroundColor #FFFFFF,
   secondaryBackgroundColor #EFEBFF, textColor #171044, font sans serif).
4. Copy assets/utilix_logo.png (already provided). app.py and each page file (including 7_Ask_Utilix and 8_Knowledge): a title, a one-line purpose, and a "Not built yet" note. Add a shared helper module
   engine/ui.py with functions: apply_theme_css(), severity_badge(severity), status_badge(status), money(inr) -> "₹12,345",
   require_cycle_loaded() (shows a friendly message and st.stop() if no cycle is loaded), show_logo() (logo at top of sidebar and Home).
   Also create empty engine/llm.py, copilot.py and simulation.py with the contract signatures.
5. README.md: how to install, run (streamlit run app.py), run tests (pytest), and the folder map.
6. A script run_demo.sh that creates a venv, installs requirements and starts the app.
ACCEPTANCE: `streamlit run app.py` starts with no errors and all eight pages open and show their titles; `pytest` runs (0 tests is fine).
```

---

## PROMPT 1: Synthetic data generator

```
ROLE: Data engineer.
TASK: Implement data/generate_data.py following Spec sections 5.1 to 5.3.
- generate(seed=42, n_accounts=500, current_period="2026-11", rates=None) returns dict(customers, meters, readings, truth) and also writes
  customers.csv, meters.csv, readings.csv, truth.csv into data/.
- 400 Residential and 100 Commercial accounts, 1 meter each. zones: invent 8 synthetic zone names.
- 12 prior monthly cycles (2025-11 to 2026-10) plus the current cycle (2026-11). Cumulative readings: previous_reading of a cycle
  equals current_reading of the previous cycle. register_max = 99999.
- Units: Residential about 180 (spread 60), Commercial about 900 (spread 250); seasonal factor Apr-Jun x1.35, Dec-Feb x0.85, else x1.0;
  +/-8% noise; clean values always above 20.
- 3 meters start near 99,000 so a rollover is possible. Exactly 1 meter has install_date inside the current cycle.
  2 commercial accounts have a high November in BOTH years (Diwali season), so their current spike is genuine.
- Plant exactly 30 exceptions in the current cycle: 15 MISSING (12 single, 3 also missing last cycle), 5 NEGATIVE (2 rollover,
  1 meter replaced, 2 reading errors), 10 SPIKE (6 High at 4x to 8x average, 2 Medium at 3.0x to 3.9x, 2 seasonal-genuine).
  Record each in truth.csv with true_exception and true_subtype. All other current-cycle rows are clean and must not trip the rules
  in Spec section 6.1 (check this in a test).
- units_consumed = current_reading - previous_reading (null if current_reading is null; rollover rows keep the raw negative number).
- rates: dict {missing, negative, spike} as fractions of accounts (defaults 0.03, 0.01, 0.02). Counts for 500 accounts must equal 15 / 5 / 10 by default. Sub-splits stay proportional (negative: 40% rollover, 20% replaced, 40% reading error; spike: 60% High, 20% Medium, 20% seasonal-genuine). Always plant at least 1 of each type. n_accounts can be 100 to 1000 (keep 80/20 Residential/Commercial).
ACCEPTANCE: same seed gives identical output; custom rates give counts matching the rates; counts exactly match; 13 rows per meter; a test asserts every planted row's truth label.
```

---

## PROMPT 2: Knowledge repository (the four knowledge files plus scenarios)

```
ROLE: Utility domain writer and data modeller.
TASK: Create the files in knowledge/ per Spec section 13. Plain, accurate, beginner-friendly language. No real company data.
1. domain.md: a glossary with short notes for: billing cycle, meter register, rollover, meter replacement, tariff slab, estimated bill,
   exception, MDMS, CIS, smart meter, consumption, average consumption. Each term: one-sentence definition, one "why it matters for the bill" line.
   Format each as "## Term" followed by the text so the app can look terms up by heading.
2. process.md: the five meter-to-bill steps (meter data received; anomalies detected; exceptions flagged; operations team validates;
   billing runs), what happens in each, who does it, and what is manual today. Then a short section on service requests and field
   operations as "next workflows".
3. technical.json: the data dictionary (every field in customers, meters, readings, truth, billing with type and example) and
   "rules" with thresholds: spike_multiplier 3, spike_std_multiplier 3, spike_floor_units 100, seasonal_tolerance 1.3,
   high_ratio 4, high_impact_inr 5000, rollover_prev_fraction 0.9, rollover_curr_fraction 0.1, consecutive_missing_high 2, register_max 99999,
   plus the tariff slabs and fixed charges from Spec 5.4 labelled "simulated".
4. decision.json: exactly the structure in Spec section 7.1. Keep placeholder names unchanged.
5. scenarios.json: the seven scenarios in Spec 11.2. Each scenario: id, title, customer_type, history (12 monthly units), current_reading info,
   previous_reading, current_reading, correct {exception_type, cause_id, action_id}, domain_note, explanation. Make the numbers consistent
   with the table (S3: 99,880 -> 95, true use 215; S7: average 780, now 2,480, last November 2,390).
ACCEPTANCE: JSON validates; every action id referenced in scenarios.json exists in decision.json; every placeholder in decision.json
is listed in a comment file knowledge/PLACEHOLDERS.md so the explanation engine can fill all of them.
```

---

## PROMPT 3: Detection engine

```
ROLE: Backend engineer (data logic).
TASK: Implement engine/detect.py and engine/knowledge.py per Spec section 6 and the decision tree.
- load_knowledge() reads all files in knowledge/ and returns the dict in the contract. Cache it.
- detect_exceptions(readings, customers, meters, knowledge, current_period) works only on the current cycle but uses the 12 prior cycles
  for avg_units, std_units and same-month-last-year units.
- Rules exactly as in Spec 6.1: missing (with consecutive_missing), negative (rollover, meter replacement, reading error, with
  corrected_units for rollover), spike (3x average or mean+3std, floor 100, seasonal pattern match within 1.3x of last year, severity High
  if ratio >= 4 or impact >= 5000 else Medium). All thresholds come from knowledge["technical"]["rules"].
- estimated_impact_inr uses engine.billing.tariff_bill (import it; if billing.py is not ready yet, write the tariff function in billing.py first).
- Output columns exactly as in the contract. exception_id like EX-0001, assigned after sorting by severity (High, Medium, Low) then
  estimated_impact_inr descending. status = "Pending".
- Optional: anomaly_score from sklearn IsolationForest on [units_consumed, ratio] (0 to 1, higher = more unusual), fixed random_state=42.
  If sklearn is missing, return null. It must NOT change the rule-based exception type.
TESTS: on generate(seed=42): recall of the 30 planted exceptions is 100%; at most 3 false positives; the 2 rollover rows get POSSIBLE_ROLLOVER
with correct corrected_units; the replaced meter gets POSSIBLE_METER_REPLACEMENT; the 2 festival accounts get SEASONAL_PATTERN_MATCH (Low);
severity counts are sensible; running twice gives identical output.
```

---

## PROMPT 4: Explanation engine

```
ROLE: Backend engineer (explainability).
TASK: Implement engine/explain.py per Spec section 7.2.
- explain(exception_row, readings, knowledge) returns dict(why, impact, next, causes, actions, recommended_action_id, confidence).
- Pick the wording from knowledge["decision"]["exception_types"][type] using the subtype block if present, else the default block.
- Fill every placeholder ({meter_id}, {billing_period}, {consecutive_text}, {previous_reading}, {current_reading}, {register_max},
  {corrected_units}, {avg_units}, {units_consumed}, {ratio}, {units_last_year}, {install_date}, {impact_inr}). Format numbers with thousands
  separators, ratio to one decimal ("4.6"), money as ₹ with separators. consecutive_text: "It was also missing last cycle." when consecutive_missing >= 2, else "".
- causes: from the type's causes list; mark "Most likely" for the cause that matches the subtype (ROLLOVER, REPLACED, ENTRY_ERROR, SEASONAL), others "Possible".
- actions: the list for the subtype or default, recommended one flagged. recommended_action_id is the one with recommended=true.
- confidence: High for rollover, seasonal match and reading error; Medium for the rest.
- Template-based by default. Add rewrite_with_llm(text) that only runs if ANTHROPIC_API_KEY or OPENAI_API_KEY is set, falls back to the original text on any error,
  and must keep every number unchanged (validate by comparing digits before returning). Do not call it unless the app setting "Use AI rewrite" is on. rewrite_with_llm must call engine.llm.generate (Prompt 16) and never call a provider directly; if llm.py is not ready, return the original text.
TESTS: no unfilled {placeholders} in any output across all 30 planted exceptions; the example in Spec 7.2 (1,860 vs 405, Residential) gives impact ₹22,995.
```

---

## PROMPT 5: Billing and decision-log backend

```
ROLE: Backend engineer (business logic).
TASK: Implement engine/billing.py and engine/decisions.py per Spec sections 5.4, 8 (W5, W6) and 9.
billing.py:
- tariff_bill(units, customer_type): Residential slabs 1-100 at 5, 101-300 at 9, 301-500 at 13, above 500 at 16, fixed 120; Commercial 11 per unit, fixed 350.
  Read slabs from knowledge technical.json. Test: tariff_bill(1860,"Residential") == 26780 and tariff_bill(405,"Residential") == 3785.
- can_release(exceptions_df): False with a reason if any status is Pending, else True.
- build_billing_run(...): billable = clean readings + Resolved. Units billed: as read (RELEASE), corrected_units (rollover correction), or avg_units (ESTIMATE, mark "Resolved (estimated)").
  excluded = Held + Escalated (+ Pending) with a reason column. Return both DataFrames; billable columns: account_id, meter_id, billing_period, units_billed, estimated_bill, exception_status.
decisions.py:
- apply_decision(...): Accept applies the recommended action; Edit applies chosen_action_id (validate it exists for that exception); Reject needs a non-empty note and sets Escalated.
  New status comes from the action's bill_treatment: RELEASE or ESTIMATE -> Resolved, HOLD -> Held. Append the log item with timestamp, ai_recommended_action_id, human_decision, chosen_action_id, note.
  Also provide mark_reread_done(exceptions_df, exception_id) (Held -> Resolved) and supervisor_decision(exceptions_df, exception_id) (Escalated -> Resolved).
  Return new objects, do not mutate inputs in place.
TESTS: all status transitions in Spec section 9; Reject without a note raises ValueError; log item keys exact; can_release false with pending; excluded list correct.
```

---

## PROMPT 6: Frontend, Home and Control Room, theme

```
ROLE: Frontend engineer (Streamlit).
TASK: Build app.py (Home and Control Room, Workflow W1) and the shared look.
- Use engine/ui.py helpers. Clean, purple and white, large readable text. Show the Utilix logo (assets/utilix_logo.png) at the top and in the sidebar, on white.
- Top: product name "Utilix", the tagline "Detect the Flaw, Transform the Flow.", a one-line purpose, and the five-step meter-to-bill stepper
  (Meter data received, Anomalies detected, Exceptions flagged, Operations team validates, Billing runs), steps 2 to 4 labelled "Manual today".
- Control Room: an expander "Simulation settings" with accounts (100 to 1000, default 500), seed, and sliders for missing, negative and spike rates.
  A "Generate new cycle" button calls generate(..., rates=...) then detect_exceptions. A default "Load cycle" button uses the defaults. Show a spinner.
  Store everything in session state (cycle_loaded, readings, customers, meters, exceptions, decision_log=[]).
- Expander "Inject a live exception": pick a meter and a type (Missing, Negative, Spike), click Inject; call engine.simulation.inject_exception, re-run detection, keep existing decisions
  for unchanged exceptions, and show the new exception. (If engine.simulation is not ready, build the UI and disable the button with a note.)
- After loading: tiles for records received, valid records, clean readings, exceptions flagged, and a small table of exceptions by type and severity. Expander "Show first 15 raw readings".
- "Start reviewing exceptions" button (st.switch_page to the queue).
- Sidebar: short help text, the "Reset demo" button (clears session state), and a "Learner mode" toggle (writes session key learner_mode, default False).
ACCEPTANCE: with defaults, tiles show 500 records and 30 exceptions; changing rates changes counts; injecting a spike on a clean meter adds exactly one exception; Reset clears everything; works offline.
```

---

## PROMPT 7: Frontend, exception queue and exception detail (the exception workflow)

```
ROLE: Frontend engineer (Streamlit), the most important screens.
TASK: Build pages/1_Exception_Queue.py (W2) and pages/2_Exception_Detail.py (W3, W4, W5) per Spec section 8.
Queue:
- Call require_cycle_loaded(). Filters: type, severity, status, zone, and a meter ID search. Counts bar for Pending, Resolved, Held, Escalated.
- Table: exception ID, meter, type (+ subtype), severity badge, units, average, impact in rupees, status badge. Sorted by severity then impact.
- Each row has an "Open" action that sets selected_exception_id and switches to the detail page.
Detail:
- Header: meter, account, customer type, zone, severity, status.
- Three clear blocks: WHY, IMPACT, NEXT STEP, from engine.explain.explain(). Under them: likely causes (with "Most likely") and recommended action highlighted.
- Plotly bar chart of the last 12 months of units with the current cycle highlighted in purple and the 12-month average as a dashed line. Reading facts panel
  (previous, current, units, average, ratio, corrected units, AI anomaly score if present).
- Decision panel: buttons Accept, Edit, Reject. Edit shows a dropdown of the available actions. Reject requires a reason text; block with a message if empty.
  Call engine.decisions.apply_decision and update session state (exceptions, decision_log). Show a toast and a "Next pending exception" button.
- Learner mode: if session key learner_mode is True and the exception is Pending, do NOT show Why, Impact, Next step, causes or the recommended action. Show only reading facts and the chart, plus three questions (likely cause, best action, billing treatment Release / Estimate / Hold) and Submit. On submit call engine.scoring.score_decision, show the points and feedback, reveal the AI explanation, then show the normal decision panel. Append the result to learn_state["shadow_results"].
- A small "Ask Utilix about this exception" button that stores selected_exception_id and opens pages/7_Ask_Utilix.py.
- If the exception is no longer Pending, show its status and the decision that was taken, and allow "Mark re-read done" for Held items.
ACCEPTANCE: Accept on a HOLD action gives Held, on RELEASE gives Resolved; Reject without a reason is blocked; decision_log grows; the chart renders for all 30 exceptions; in learner mode the recommendation is hidden until the learner submits.
```

---

## PROMPT 8: Frontend, billing gate

```
ROLE: Frontend engineer (Streamlit).
TASK: Build pages/3_Billing_Gate.py (W6) per Spec section 8 and 9.
- require_cycle_loaded(). Tiles: total accounts, clean, resolved, held, escalated, pending.
- A clear statement: "Only validated data goes to billing." Show can_release() result; the "Release to billing" button is disabled while exceptions are Pending and
  the reason is shown ("12 exceptions are still pending").
- On release: call build_billing_run, show the billing preview (account, units billed, estimated bill, status with "Resolved (estimated)" labelled) and a separate table of
  excluded accounts with reasons. Show totals: accounts billed, total estimated billing in rupees, accounts excluded.
- A "Download billing run (CSV)" button.
- Add a "Simulate: resolve all pending with AI recommendation" demo button in an expander labelled "Demo shortcuts" that applies Accept to every pending exception
  (useful for a quick demo). It must write to the decision log like normal decisions.
ACCEPTANCE: release disabled with any Pending; after shortcut, release works; excluded list contains exactly the Held and Escalated items; CSV downloads.
```

---

## PROMPT 9: Dashboard

```
ROLE: Frontend/data-viz engineer.
TASK: Build pages/6_Dashboard.py per Spec section 12.
- If no cycle is loaded, show a friendly message with a link to Home.
- KPI tiles: records processed, clean %, exceptions, rupees at risk (sum of estimated_impact_inr of unresolved), rupees cleared (resolved), pending count.
- Plotly charts in the purple palette (#4A36C2, #2A1A80, #8E7CF0, #D4CBFA): exceptions by type, by severity, by zone, and a status funnel. Large readable labels, no gridline clutter.
- Human-AI agreement: percentage of decisions where chosen_action_id equals ai_recommended_action_id; show the decision log table with columns time, exception, AI recommended,
  human decision, note. Handle the empty log gracefully.
- Learning panel: latest pre and post competency scores from learn_state if present, plus the learner-mode (shadow) average score and count from learn_state["shadow_results"].
ACCEPTANCE: works before any decisions exist; numbers match the exceptions DataFrame; charts readable at presentation size.
```

---

## PROMPT 10: Before vs After challenge

```
ROLE: Full-stack engineer.
TASK: Implement engine/challenge.py and pages/4_Before_vs_After.py per Spec section 8 (W7).
engine/challenge.py:
- build_challenge(readings, exceptions_df, customers, seed=7) returns 40 current-cycle rows, shuffled: exactly 3 faulty (one MISSING_READING, one NEGATIVE reading error,
  one High ABNORMAL_SPIKE) and 37 clean. Columns: meter_id, customer_type, previous_reading, current_reading, units_consumed, is_faulty, exception_type.
- score_challenge(selected_meter_ids, challenge_df) -> dict(found, false_alarms, missed).
Page:
- Intro line: "Can you spot the faulty readings?". Manual mode: a plain table (no flags, no averages) with a checkbox column, a Start button that stores the start time, a Submit button.
  Show time taken, faults found, false alarms, missed.
- Assisted mode: the same 40 rows with the faulty ones flagged and the Why and Next step for each (use engine.explain). A "Done reviewing" button measures the time.
- Comparison card: manual vs assisted: time, found, false alarms. Use ONLY measured values from session state; if a mode has not been run yet, show "Not tried yet".
- A "Try again with a new sample" button (different seed).
ACCEPTANCE: exactly 3 faulty rows every time; scoring is correct; no hard-coded times anywhere.
```

---

## PROMPT 11: Learning mode (fresher guided practice)

```
ROLE: Full-stack engineer with an education focus.
TASK: Implement engine/scoring.py and pages/5_Learning_Mode.py per Spec section 11.
- Load scenarios from knowledge/scenarios.json (7 scenarios) and the domain notes from domain.md.
- Page flow per scenario: a customer card (type, zone), a 12-month usage chart, the readings (current may be blank). Three dropdowns: exception type, most likely cause,
  best action (options from decision.json). A Submit button.
- After submit: show which choices were right, the AI reasoning (explanation text), the domain note, and the points (0 to 3). Then "Next scenario".
- After the last scenario: total, competency percentage, level (Beginner under 50%, Practitioner 50 to 79%, Ready 80% and above), per-scenario breakdown.
  This first round is saved as "pre" in learn_state. "Try again" starts a second round saved as "post", then show the improvement in percentage points.
- Also implement engine.scoring.score_decision(learner_answer, explanation): 1 point each for cause_id, action_id and treatment matching the explanation's most likely cause, recommended action and that action's bill_treatment; return points, max_points (3) and one feedback sentence per wrong item. This powers learner mode in the detail page.
- A progress bar, friendly wording, and a hint button that reveals a one-line hint (the teaching point).
- Scoring: score_scenario(answer, scenario) gives 1 point each for type, cause, action; summarise(results) returns total, max (21), percent, level.
ACCEPTANCE: seven scenarios work end to end; scores and levels match the thresholds; pre and post stored; wrong answers still teach (feedback shows the correct reasoning).
```

---

## PROMPT 15: Simulation engine (Control Room backend)

```
ROLE: Backend engineer (simulation).
TASK: Implement engine/simulation.py per Spec W1 and section 5.
- inject_exception(readings, meters, customers, meter_id, exception_type, period, seed=1) returns a NEW readings DataFrame (never mutate the input).
  Choose a clean meter if meter_id is None. exception_type in {MISSING_READING, NEGATIVE_CONSUMPTION, ABNORMAL_SPIKE}.
  MISSING: set current_reading to null. NEGATIVE: set current_reading below previous_reading (a reading error, not a rollover). SPIKE: set current_reading so units are 4x to 6x the meter's 12-month average.
  Recompute units_consumed. Raise ValueError for an unknown meter or type.
- advance_cycle(data) (optional): generate the next month from existing history using the same generator rules.
- Helper list_clean_meters(readings, exceptions_df) -> list of meter ids that are not currently flagged (for the UI dropdown).
TESTS: after inject_exception, detect_exceptions returns exactly one new exception of the chosen type for that meter; the input DataFrame is unchanged; same seed gives same result; invalid input raises ValueError.
ACCEPTANCE: the Control Room injection in Prompt 6 works end to end.
```

---

## PROMPT 16: Optional LLM layer and copilot logic

```
ROLE: Backend engineer (AI integration, safety first).
TASK: Implement engine/llm.py and engine/copilot.py per Spec W10 and section 7.
engine/llm.py:
- generate(system, prompt, max_tokens=300) -> str | None. Uses ANTHROPIC_API_KEY (preferred) or OPENAI_API_KEY from the environment. Returns None if no key, no network,
  a timeout (8 seconds) or any error. Never raises. Never logs keys. Provider libraries are imported lazily inside the function.
engine/explain.py (small change): rewrite_with_llm(text) uses llm.generate with the system prompt "Rewrite for clarity in at most 3 sentences. Do not change any number, ID or unit.
Do not add facts." and accepts the result only if the set of numbers in the output equals the set in the input; otherwise return the original.
engine/copilot.py:
- build_index(knowledge): split domain.md by "## " headings, process.md by step, each decision.json cause/action entry, technical.json data dictionary rows and scenario domain notes into
  chunks {chunk_id, source, text}.
- retrieve(question, index, k=4): TF-IDF (scikit-learn if available, else simple keyword overlap) ranking; ties broken by chunk order. Exact term matches on glossary headings rank first.
- answer(question, knowledge, exception_row=None, readings=None): collect retrieved chunks, add the exception facts and explain() output when exception_row is given, then if llm.generate is available
  call it with this system prompt: "You are Utilix, an assistant for a utility digital operations team. Answer ONLY from the facts and knowledge provided. Never invent numbers. If the answer is not in the
  provided material say: I don't have that in the Utilix knowledge base. Maximum 120 words. You only advise; humans decide." If the LLM returns None, compose the answer from the top chunks and the
  template explanation. Return dict(answer, sources, used_llm).
TESTS: no key set -> llm.generate is None and answer() still returns text with sources; retrieve("what is a rollover") ranks the rollover glossary chunk first; a question outside the domain
("who won the cricket match") returns the "don't have that" message in fallback mode; number-guard test for rewrite_with_llm using a fake llm.
ACCEPTANCE: everything works with no API key and no internet.
```

---

## PROMPT 17: Ask Utilix and Knowledge pages

```
ROLE: Frontend engineer (Streamlit).
TASK: Build pages/7_Ask_Utilix.py (W10) and pages/8_Knowledge.py (W11) per Spec.
Ask Utilix:
- Chat UI with st.chat_message and st.chat_input; history in session key chat_history. Suggested-question chips: "Why was this exception flagged?", "What is a rollover?", "What should I check first?",
  "How would a fresher verify this?". If selected_exception_id is set, show a banner with that exception and pass its row to copilot.answer.
- Under each answer, a "Sources" line (source names). A badge "AI rewrite: on/off" tied to the use_llm toggle in the sidebar (default off; disabled with a note if no API key).
- A "Clear chat" button. A note: "Utilix advises. People decide."
Knowledge:
- Tabs: Glossary (domain.md terms as expanders), Process (five steps as a stepper with who/manual-today), Data dictionary (technical.json as a table), Decision rules (decision.json as a readable table:
  exception type, cause, action, bill treatment). A search box filters all tabs.
ACCEPTANCE: the copilot answers with no API key; every answer shows sources; the Knowledge tabs render all four repositories; no crashes on empty state.
```

---

## PROMPT 12: Diagrams (for the pitch deck and the canopy)

```
ROLE: Technical illustrator.
TASK: Produce clean diagrams from the Mermaid sources in the spec (the six diagrams: system flow, detection decision tree, exception lifecycle, learning loop, architecture,
before/after challenge flow). Export each as PNG (2x scale) and SVG using mermaid-cli (mmdc) with a purple and white theme:
primaryColor #EFEBFF, primaryBorderColor #4A36C2, lineColor #4A36C2, text #171044, font Inter or Arial, white background.
Also create two simple slide-friendly versions: (a) the meter-to-bill flow with steps 2 to 4 highlighted as "manual today", (b) a before/after two-column graphic.
Keep labels short and readable at slide size. Save into docs/diagrams/ with names d1_system_flow ... d6_challenge, plus a README listing where each diagram belongs in the deck.
ACCEPTANCE: all files render without clipped text; every diagram fits a 16:9 slide without shrinking below readable size.
```

---

## PROMPT 13: QA and tests

```
ROLE: QA engineer.
TASK: Write and run the test suite and the manual QA checklist from Spec section 15.
- tests/test_generator.py, test_detect.py, test_billing.py, test_scoring.py, test_decisions.py, test_challenge.py covering acceptance tests 1 to 20 (add test_simulation.py, test_copilot.py, test_llm.py).
- Add an app smoke test using streamlit.testing.v1.AppTest that opens app.py and each page (with and without a loaded cycle) and asserts there are no exceptions.
- Produce QA_REPORT.md: a table of each acceptance test, PASS or FAIL, and for failures the exact reproduction steps and the file and line to fix.
- Check the UI manually: theme is purple and white, text is readable at 100% zoom, no unfilled placeholders, no crashes on Reset demo, works with no internet.
Do not fix other agents' code silently: report the problem and propose the smallest change.
ACCEPTANCE: pytest passes; QA_REPORT.md is complete and honest.
```

---

## PROMPT 14: Pitch and demo preparation

```
ROLE: Demo producer.
TASK: Prepare the live demo and the pitch material.
1. Write DEMO_SCRIPT.md: a 3-minute script following Spec section 16 with exact clicks, what to say at each step, and fallback lines if something fails.
2. Capture clean screenshots (1920x1080, browser zoom 100%) of: Home after loading, the queue, the exception detail for the High spike, a rollover exception, the billing gate before and after release,
   the dashboard, the challenge result card, the learning mode result, learner mode, Ask Utilix with sources, and the Control Room after a live injection. Save to docs/screenshots/ with descriptive names.
3. List the exact edits needed in the pitch deck: rename GridReady to Utilix everywhere, replace mock visuals with these screenshots, and make sure every number on the slides matches
   what the app shows (500 records, 30 exceptions, etc.).
4. Write a one-page FAQ with answers to the likely judge questions in Spec section 16, including the honest answer about how the "AI" works.
5. Explain how to record a 2-minute backup screen recording and how to run the app offline on a laptop with no internet (virtualenv steps, pre-generated CSVs, browser opened to localhost:8501).
ACCEPTANCE: someone who has never seen the app can run the demo from DEMO_SCRIPT.md alone.
```
