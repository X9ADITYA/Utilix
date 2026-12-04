# Utilix: Project Specification and Workflows

**Team Incognito Mode · BizFest 2.0 · Problem 26 (Bynry): The Changing Nature of Utility Jobs**
Build target: a small, working simulator of the meter-to-bill exception workflow, with explanations, human review, a before/after comparison and a fresher learning mode.

---

## 1. The one-line answer

Utilix is an interactive workflow simulator. It loads simulated meter readings, flags missing, negative and abnormal readings, explains **why** each was flagged, **what the business impact is** and **what to do next**, lets a person **accept, edit or reject** the recommendation, and releases only validated data to billing. It also gives the user an **AI copilot (Ask Utilix)** that answers questions from a structured knowledge repository, a **Control Room** to simulate a utility's billing cycle and inject faults live, and a **learner mode** where a fresher practises the same workflow with AI-assisted guidance.

**Primary user:** Digital Operations Manager, supported by AI-analyst features. **Learner:** a fresher who knows code or ML but not how a meter reading changes a bill.

## 2. What the industry contact asked for, and where we deliver it

| He asked for | We deliver it in |
|---|---|
| A simulated utility operations environment | Workflow 1 (load a billing cycle), synthetic data generator |
| Data ingestion from sample meter readings | Workflow 1, ingestion summary |
| Identify abnormal readings and billing exceptions | Workflow 2, detection engine |
| AI-assisted explanation of why it was flagged | Workflow 4, Exception detail (Why, Impact, Next step) |
| Suggested corrective actions | Decision knowledge, recommended action per exception |
| Human-in-the-loop: review, accept or reject | Workflow 5, decision log |
| Before-and-after demonstration | Workflow 7, manual vs assisted challenge |
| AI-assisted intelligence, not just data display | Explanation engine, anomaly score, Ask Utilix copilot (W10) |
| A simulated operations environment you can play with | Control Room: simulation settings and live fault injection (W1) |
| A fresher learns the workflow with AI guidance | Workflow 8 (scenarios) and learner mode (shadow decisions on real exceptions) |
| Own structured knowledge repository (4 parts) | Section 13 |
| Synthetic but realistic data | Section 5 |
| Small, functional, grounded | Scope rules in Section 3 |

His five judging dimensions: Domain Understanding, Intelligence, Practical Application, Human-AI Collaboration, Scalability of Learning. Every feature below maps to at least one of them.

## 3. Scope

**In scope (build):** one workflow (meter-to-bill exceptions), three exception types, human review, billing gate, dashboard, manual vs assisted challenge, learning mode (7 scenarios plus learner mode on live exceptions), Control Room with fault injection, Ask Utilix copilot, Knowledge page, four knowledge files plus scenarios.

**Out of scope (do not build):** real authentication, a real database server, real utility data, payments, field-service scheduling, real ML training, mobile layouts. Mention them only as "next workflows".

**Rule:** depth of understanding beats number of features. Make the three exception types excellent.

## 4. System overview

![System flow](diagrams/d1_system_flow.png)

![Architecture](diagrams/d5_architecture.png)

## 5. Data specification (all synthetic)

### 5.1 Tables

| Table | Columns |
|---|---|
| `customers.csv` | `customer_id`, `account_id`, `customer_type` (Residential, Commercial), `zone` (synthetic area names), `tariff_category` |
| `meters.csv` | `meter_id`, `account_id`, `meter_type` (Smart single-phase, Smart three-phase), `install_date`, `register_max` (99999) |
| `readings.csv` | `meter_id`, `billing_period` (YYYY-MM), `reading_date`, `previous_reading`, `current_reading` (nullable), `units_consumed` (= current − previous, nullable, may be negative) |
| `truth.csv` | `meter_id`, `billing_period`, `true_exception` (NONE, MISSING_READING, NEGATIVE_CONSUMPTION, ABNORMAL_SPIKE), `true_subtype` |

`avg_units` and billing fields are computed at run time by the engine (not stored). Billing fields: `billing_period`, `estimated_bill`, `exception_status`.

### 5.2 Generator rules (`data/generate_data.py`)

- `generate(seed=42, n_accounts=500, current_period="2026-11", rates=None)` returns a dict of DataFrames and writes the CSVs. Same seed, same data. `rates` is a dict `{missing: 0.03, negative: 0.01, spike: 0.02}` (these are the defaults). Sub-splits stay proportional: negative = 40% rollover, 20% meter replaced, 40% reading error; spike = 60% High, 20% Medium, 20% seasonal-genuine (seasonal only while festival accounts exist). Always plant at least 1 of every type.
- **500 accounts:** 400 Residential, 100 Commercial. One meter per account.
- **History:** 12 prior cycles (2025-11 to 2026-10) plus the current cycle (2026-11). Readings are cumulative, so `previous_reading` of a cycle equals `current_reading` of the one before.
- **Monthly units:** Residential about 180 (spread about 60), Commercial about 900 (spread about 250). Seasonal factor: Apr to Jun ×1.35, Dec to Feb ×0.85, otherwise ×1.0. Add ±8% random noise per month. Keep every clean value positive and above 20.
- **Opening reading:** random between 1,000 and 60,000, except 3 meters that start near 99,000 so a rollover can happen.
- **Install dates:** mostly 2018 to 2024. Exactly 1 meter has `install_date` inside the current cycle (a replacement).
- **Festival-season commercial accounts:** 2 commercial accounts have a high November in both years (Diwali season), so their November spike is genuine.

### 5.3 Planted exceptions in the current cycle (30 in total, recorded in `truth.csv`)

| Type | Count | Detail |
|---|---|---|
| MISSING_READING | 15 | 12 with only this cycle missing, 3 also missing last cycle (consecutive) |
| NEGATIVE_CONSUMPTION | 5 | 2 rollover (previous ≥ 99,800, current small), 1 meter replaced, 2 reading errors (e.g. current = previous − 30, or transposed digits) |
| ABNORMAL_SPIKE | 10 | 6 High (4× to 8× average), 2 Medium (3.0× to 3.9×), 2 seasonal-genuine (festival commercial, within 1.3× of last November) |

### 5.4 Simulated tariff (state clearly that it is not a real tariff)

- **Residential:** units 1 to 100 at ₹5; 101 to 300 at ₹9; 301 to 500 at ₹13; above 500 at ₹16. Fixed charge ₹120.
- **Commercial:** ₹11 per unit flat. Fixed charge ₹350.
- `tariff_bill(units, customer_type) -> float` in `engine/billing.py`.

## 6. Detection engine (`engine/detect.py`)

![Detection decision tree](diagrams/d2_detection_tree.png)

### 6.1 Precise rules (thresholds live in `knowledge/technical.json`, never hard-coded)

- `avg_units` = mean of `units_consumed` over the 12 prior cycles.
- `std_units` = standard deviation of the same.
- **Missing:** `current_reading` is null. Severity Medium; High if the previous cycle was also missing (`consecutive_missing >= 2`).
- **Negative:** `current_reading < previous_reading`.
  - **POSSIBLE_ROLLOVER** if `previous_reading >= 0.9 * register_max` and `current_reading < 0.1 * register_max`. Corrected units = `(register_max + 1 - previous_reading) + current_reading`. Severity Low.
  - **POSSIBLE_METER_REPLACEMENT** if `install_date` falls within the current cycle. Severity Medium.
  - **READING_ERROR** otherwise. Severity High.
- **Spike:** `units > max(3 * avg_units, avg_units + 3 * std_units)` and `units >= 100` (floor).
  - If `units <= 1.3 * units_same_month_last_year`: subtype **SEASONAL_PATTERN_MATCH**, severity Low.
  - Else severity High if `units / avg_units >= 4` or `estimated_impact_inr >= 5000`, otherwise Medium.
- **Estimated impact (₹):**
  - Missing: `tariff_bill(avg_units)` (billing delayed or estimated).
  - Negative: `tariff_bill(avg_units)` (billing blocked).
  - Spike: `tariff_bill(units) - tariff_bill(avg_units)` (possible overbilling).

### 6.2 Output record (one row per exception, DataFrame returned by `detect_exceptions`)

`exception_id` (e.g. `EX-0001`), `meter_id`, `account_id`, `customer_type`, `zone`, `billing_period`, `exception_type`, `subtype` (or null), `severity`, `previous_reading`, `current_reading`, `units_consumed`, `avg_units`, `ratio` (units / avg, null if missing), `corrected_units` (rollover only), `consecutive_missing`, `estimated_impact_inr`, `anomaly_score` (optional, 0 to 1), `status` (starts as `Pending`).

Sort order for the queue: severity (High, Medium, Low), then `estimated_impact_inr` descending.

**Optional second signal:** an Isolation Forest `anomaly_score` on `[units, ratio]` using scikit-learn. Show it as "AI anomaly score" next to the rule result. The rules decide the exception type, the score is only supporting evidence.

### 6.3 Acceptance numbers
On the seeded dataset the engine must flag the 30 planted exceptions (recall 100%) and at most 3 clean rows (false-positive rate under 1%).

## 7. Decision knowledge and explanations

### 7.1 `knowledge/decision.json` (source of truth for causes, actions and wording)

```json
{
  "version": 1,
  "exception_types": {
    "MISSING_READING": {
      "label": "Missing reading",
      "causes": [
        {"id": "ACCESS", "text": "Meter not accessible when the reader visited"},
        {"id": "COMMS", "text": "Communication failure on a smart meter"},
        {"id": "SKIPPED", "text": "Route skipped by the meter reader"}
      ],
      "default": {
        "actions": [
          {"id": "RE_READ", "label": "Schedule a field re-read", "bill_treatment": "HOLD", "recommended": true},
          {"id": "BILL_ESTIMATE", "label": "Bill an estimate from the 12-month average", "bill_treatment": "ESTIMATE"},
          {"id": "CHECK_COMMS", "label": "Check the communication module", "bill_treatment": "HOLD"}
        ],
        "why": "No reading was received for {meter_id} in {billing_period}. {consecutive_text}",
        "impact": "The bill cannot be based on actual use. About ₹{impact_inr} of billing is delayed.",
        "next": "Schedule a field re-read. If the customer cannot wait, bill an estimate and mark the bill as estimated."
      }
    },
    "NEGATIVE_CONSUMPTION": {
      "label": "Negative consumption",
      "causes": [
        {"id": "ROLLOVER", "text": "Meter register passed its maximum and restarted from zero"},
        {"id": "REPLACED", "text": "Meter was replaced and the opening reading is not updated"},
        {"id": "ENTRY_ERROR", "text": "Reading entered or transmitted incorrectly"}
      ],
      "subtypes": {
        "POSSIBLE_ROLLOVER": {
          "actions": [
            {"id": "CORRECT_ROLLOVER", "label": "Apply the rollover correction", "bill_treatment": "RELEASE", "recommended": true},
            {"id": "RE_READ", "label": "Schedule a field re-read", "bill_treatment": "HOLD"}
          ],
          "why": "The reading dropped from {previous_reading} to {current_reading}, but the previous value was close to the register maximum of {register_max}.",
          "impact": "Billing as read would give negative units. With the rollover correction the use is {corrected_units} units, in line with the usual {avg_units}.",
          "next": "Apply the rollover correction and release the bill."
        },
        "POSSIBLE_METER_REPLACEMENT": {
          "actions": [
            {"id": "CONFIRM_REPLACEMENT", "label": "Verify the meter-change record and set the new opening reading", "bill_treatment": "HOLD", "recommended": true},
            {"id": "RE_READ", "label": "Schedule a field re-read", "bill_treatment": "HOLD"}
          ],
          "why": "The meter was installed on {install_date}, during this cycle, and the reading is lower than the old meter's last value.",
          "impact": "Billing is blocked until the old and new meter readings are reconciled. About ₹{impact_inr} is at risk.",
          "next": "Check the meter-change record and set the new opening reading, then rebill."
        },
        "READING_ERROR": {
          "actions": [
            {"id": "RE_READ", "label": "Schedule a field re-read", "bill_treatment": "HOLD", "recommended": true},
            {"id": "ESCALATE", "label": "Escalate to a supervisor", "bill_treatment": "HOLD"}
          ],
          "why": "The reading fell from {previous_reading} to {current_reading}. There is no rollover and no meter change to explain it.",
          "impact": "Negative units cannot be billed. About ₹{impact_inr} of billing is blocked.",
          "next": "Schedule a field re-read. Check for a transposed digit or a data-entry mistake."
        }
      }
    },
    "ABNORMAL_SPIKE": {
      "label": "Abnormal spike",
      "causes": [
        {"id": "LEAK_OR_LOAD", "text": "Leak, new equipment or genuinely higher use"},
        {"id": "METER_FAULT", "text": "Faulty meter or wrong reading"},
        {"id": "SEASONAL", "text": "Normal seasonal pattern"}
      ],
      "default": {
        "actions": [
          {"id": "RE_READ", "label": "Hold the bill and schedule a field re-read", "bill_treatment": "HOLD", "recommended": true},
          {"id": "CONTACT_CUSTOMER", "label": "Contact the customer about a leak or new load", "bill_treatment": "HOLD"},
          {"id": "APPROVE_AS_GENUINE", "label": "Approve as genuine use", "bill_treatment": "RELEASE"}
        ],
        "why": "Use was {units_consumed} units against a 12-month average of {avg_units} ({ratio} times higher).",
        "impact": "The bill may be overstated by about ₹{impact_inr} and could cause a customer dispute.",
        "next": "Hold the bill, schedule a field re-read and check the account for a meter fault or a leak."
      },
      "subtypes": {
        "SEASONAL_PATTERN_MATCH": {
          "actions": [
            {"id": "APPROVE_AS_SEASONAL", "label": "Approve as a seasonal pattern", "bill_treatment": "RELEASE", "recommended": true},
            {"id": "RE_READ", "label": "Schedule a field re-read", "bill_treatment": "HOLD"}
          ],
          "why": "Use was {units_consumed} units, {ratio} times the average, but the same month last year was {units_last_year} units.",
          "impact": "Likely genuine seasonal use, so the risk of overbilling is low.",
          "next": "Approve as seasonal after a quick look at the account history."
        }
      }
    }
  }
}
```

### 7.2 Explanation output (`engine/explain.py`)

`explain(exception_row, history_df, knowledge) -> dict` returns:
```json
{
  "why": "Use was 1,860 units against a 12-month average of 405 (4.6 times higher).",
  "impact": "The bill may be overstated by about ₹22,995 and could cause a customer dispute.",
  "next": "Hold the bill, schedule a field re-read and check the account for a meter fault or a leak.",
  "causes": [{"id": "LEAK_OR_LOAD", "text": "...", "likelihood": "Possible"}],
  "actions": [{"id": "RE_READ", "label": "...", "bill_treatment": "HOLD", "recommended": true}],
  "recommended_action_id": "RE_READ",
  "confidence": "High"
}
```
- **Template-based by default** so it works offline and never fails on stage. Fill placeholders from the exception row, format numbers with thousands separators and ₹.
- **Optional LLM rewrite:** a function `rewrite_with_llm(text)` that is only used if an API key exists. It must fall back to the template on any error. Never let it change the numbers.
- The ₹22,995 in the example is computed from the simulated Residential tariff: bill(1,860 units) = ₹26,780 and bill(405 units) = ₹3,785. Use this as a unit test for `tariff_bill`.
- `confidence`: High when the subtype is unambiguous (rollover, seasonal), Medium for default spikes and missing readings, Medium for replacement, High for reading error.

## 8. Workflows and screens

State is held in `st.session_state`: `cycle_loaded`, `readings`, `customers`, `meters`, `exceptions` (DataFrame), `decision_log` (list of dicts), `selected_exception_id`, `challenge_state`, `learn_state`.

**Theme:** purple and white. Primary `#4A36C2`, deep `#2A1A80`, lavender `#EFEBFF`, text `#171044`, white background. Put it in `.streamlit/config.toml`.
**Logo:** `assets/utilix_logo.png` (gear with a check mark and motion streaks, navy and blue, tagline "Detect the Flaw, Transform the Flow."). Show it on the Home page and at the top of the sidebar, always on a white background, never recoloured or stretched.

### W1. Load a billing cycle (Home, `app.py`)
- Title, one-line purpose, a workflow stepper showing the five meter-to-bill steps (from `process.md`).
- A cycle selector (only "2026-11" is enabled) and a **Load cycle** button. It runs the generator (or loads the CSVs), then the detection engine, and stores results in session state.
- Ingestion summary tiles: records received, valid fields, clean readings, exceptions flagged, by type.
- Show the first 15 rows of raw readings in an expander.
- **Control Room (simulation settings):** an expander with number of accounts (100 to 1,000, default 500), seed, and exception-rate sliders (missing, negative, spike, as percentages). A **Generate new cycle** button calls `generate(..., rates=...)`, then detection, and shows the planted counts from `truth`.
- **Inject a live exception:** an expander where the user picks a meter and a type (missing, negative, spike) and clicks Inject. `engine.simulation.inject_exception` edits that meter's current-cycle reading, detection re-runs, and the new exception appears in the queue. This is the "watch the system react" moment on stage.
- Optional (nice to have): **Advance to next cycle** generates the following month from the existing history.
- Acceptance: with default settings, tiles show 500 records and 30 exceptions; injecting a spike on a clean meter adds exactly one new exception for that meter.

### W2. Exception queue (`pages/1_Exception_Queue.py`)
- Filters: type, severity, status, zone. Search by meter ID.
- Table columns: exception ID, meter, type (+ subtype), severity badge, units, average, impact (₹), status.
- Counts bar: Pending, Resolved, Held, Escalated.
- Clicking a row (or an "Open" button) sets `selected_exception_id` and opens the detail page.

### W3/W4. Exception detail (`pages/2_Exception_Detail.py`), the most important screen
- Header: meter, account, customer type, zone, severity, status.
- **Why / Impact / Next step** blocks from `explain()`.
- Likely causes list. Recommended action highlighted.
- A 12-month usage bar chart (Plotly) with the current cycle highlighted and the average as a line.
- Reading facts: previous, current, units, average, ratio, corrected units where relevant, anomaly score if present.
- Decision panel (W5).

### W5. Human in the loop (inside the detail page)
- **Accept:** applies the recommended action.
- **Edit:** choose a different action from the list (and optionally enter a corrected reading).
- **Reject:** the reason is required (a text box). Status becomes Escalated.
- Every decision appends to `decision_log`: `timestamp`, `exception_id`, `ai_recommended_action_id`, `human_decision` (Accept, Edit, Reject), `chosen_action_id`, `note`.
- Status update comes from the action's `bill_treatment`: RELEASE or ESTIMATE means Resolved, HOLD means Held, Reject means Escalated.
- Show a confirmation toast and a "Next pending exception" button.

### W6. Billing gate (`pages/3_Billing_Gate.py`)
![Exception lifecycle](diagrams/d3_lifecycle.png)
- Tiles: total accounts, clean, resolved, held, escalated, pending.
- **Billable** = clean readings + Resolved. **Not billable** = Held, Escalated, Pending.
- **Release to billing** button is disabled while any exception is Pending. The reason is displayed.
- After release: a billing preview table with `account_id`, `billing_period`, `units_billed`, `estimated_bill`, `exception_status` (Clean, Resolved, Resolved (estimated)), and a list of excluded accounts with reasons. Offer a CSV download of the billing run.
- Resolved bills use: as-read units (RELEASE), corrected units (rollover), or `avg_units` (ESTIMATE, marked "Estimated").

### W7. Before vs After (`pages/4_Before_vs_After.py`)
![Challenge flow](diagrams/d6_challenge.png)
- `engine/challenge.py: build_challenge(seed) -> DataFrame` picks 40 current-cycle rows: 3 faulty (one missing, one reading-error negative, one High spike) and 37 clean, shuffled.
- **Manual mode:** a plain table with `meter_id`, `customer_type`, `previous_reading`, `current_reading`, `units_consumed`. No flags, no average. A visible timer starts on "Start". The visitor ticks suspected rows and clicks "Submit".
- **Result:** time taken, faults found, false alarms, missed.
- **Assisted mode:** the same 40 rows with flags and the Why/Next step for each fault. A timer measures how long the person takes to review and click "Done".
- **Comparison card:** manual vs assisted: time, found, false alarms. Use the real measured numbers only.

### W8. Learning mode (`pages/5_Learning_Mode.py`)
Described fully in Section 11.

### W9. Dashboard (`pages/6_Dashboard.py`)
Described in Section 12.

### W10. Ask Utilix: the AI copilot (`pages/7_Ask_Utilix.py`)
- A chat interface for the operations manager or a fresher. Example questions: "Why was MTR-10482 flagged?", "What is a rollover?", "What should I check first?", "How would a fresher verify this?".
- **Pipeline:** (1) build an index from the knowledge files (glossary entries, process steps, decision entries, scenario notes); (2) retrieve the top 4 chunks by TF-IDF or keyword score; (3) add the facts of the selected exception and its `explain()` output when a meter ID is mentioned or an exception is selected; (4) if an LLM key is configured, send a grounded prompt and return the answer; otherwise compose the answer from the retrieved chunks and the template explanation.
- **Grounding rules (put them in the system prompt):** answer only from the supplied facts and knowledge; never invent numbers; say "I don't have that in the Utilix knowledge base" when unsure; stay on utility metering and billing; keep answers under 120 words; the copilot only advises and can never change a status or a decision.
- UI: suggested-question chips, a "Sources" line under each answer, a badge showing whether the AI rewrite is on, and a Clear chat button.

### W11. Knowledge page (`pages/8_Knowledge.py`)
- Read-only tabs: **Glossary** (domain.md), **Process** (process.md as a stepper), **Data dictionary** (technical.json as a table), **Decision rules** (decision.json as a readable table: type, cause, action, bill treatment). A search box filters all tabs. This shows judges the structured knowledge repository Sandeep suggested.

### Learner mode (shadow decisions on real exceptions)
- A sidebar toggle "Learner mode" (default off). When on, the detail page **hides** Why, Impact, Next step and the recommended action. It shows only the raw facts and the 12-month chart, then asks three questions: likely cause, best action, billing treatment (Release, Estimate, Hold). On submit it reveals the AI explanation and scores 0 to 3 with `score_decision`, then unlocks the normal decision panel.
- Results are stored in `learn_state["shadow_results"]` and appear in the Dashboard learning panel.
- This is the direct answer to "how a fresher can learn, understand and execute a real-world workflow with AI-assisted guidance".

## 9. Exception lifecycle and billing rules

- Status values: `Pending`, `Resolved`, `Held`, `Escalated`.
- Pending moves to Resolved, Held or Escalated through a human decision. Held can move to Resolved with a "Mark re-read done" button (simulated). Escalated can move to Resolved through a "Supervisor decision" button (optional).
- Rule: **no exception may stay Pending when billing is released.**
- Rule: a Rejected recommendation always needs a typed reason.

## 10. Before vs After, measured honestly
Do not hard-code times. Store `time.time()` at start and submit, and show what actually happened. The pilot claim ("timed before-vs-after task with 100 students") is a plan, not a result.

## 11. Learning mode

![Learning loop](diagrams/d4_learning_loop.png)

### 11.1 Flow
Each scenario shows a customer card, a 12-month usage chart and the current reading (sometimes blank). The learner chooses (1) exception type, (2) most likely cause, (3) best action. After submitting, show the AI's reasoning (from `decision.json` wording) and a one-line domain note from `domain.md`. Score 0 to 3 per scenario (1 point for each correct choice). After all scenarios: total, a competency percentage, and a level: Beginner (under 50%), Practitioner (50 to 79%), Ready (80% and above). The first full round is the **pre** score. "Try again" starts a **post** round and shows the gain.

### 11.2 The seven scenarios (store in `knowledge/scenarios.json`)

| ID | Situation | Type | Cause | Best action | Teaching point |
|---|---|---|---|---|---|
| S1 | Residential, current reading blank, last cycle fine | MISSING_READING | ACCESS | RE_READ | A missing reading is not zero use |
| S2 | Smart meter, blank for two cycles in a row | MISSING_READING | COMMS | CHECK_COMMS | Repeated gaps point to a device or communication fault |
| S3 | Previous 99,880, current 95, average about 210 | NEGATIVE_CONSUMPTION | ROLLOVER | CORRECT_ROLLOVER | True use = (99,999 + 1 − 99,880) + 95 = 215 units |
| S4 | Meter installed this cycle, current below old reading | NEGATIVE_CONSUMPTION | REPLACED | CONFIRM_REPLACEMENT | A meter change needs a new opening reading |
| S5 | Previous 45,210, current 45,180 (−30 units) | NEGATIVE_CONSUMPTION | ENTRY_ERROR | RE_READ | No rollover and no replacement means check the reading |
| S6 | Residential, average 190, this cycle 1,520 (8×) | ABNORMAL_SPIKE | LEAK_OR_LOAD | RE_READ | Hold the bill to avoid a dispute |
| S7 | Commercial, average 780, this cycle 2,480; last November was 2,390 | ABNORMAL_SPIKE | SEASONAL | APPROVE_AS_SEASONAL | Not every spike is a fault, check last year |

Include 1 to 2 "domain notes" per scenario in `domain.md` format (a short paragraph).

### 11.3 Scoring (`engine/scoring.py`)
`score_scenario(answer, scenario) -> {points, max_points, feedback}` and `summarise(results) -> {total, max, percent, level}`. Save pre and post summaries in `learn_state`.

## 12. Dashboard (`pages/6_Dashboard.py`)

- KPI tiles: records processed, clean %, exceptions, ₹ at risk, ₹ cleared, pending count.
- Charts (Plotly, purple palette): exceptions by type (bar), by severity (bar), by zone (bar), status funnel (Pending → Resolved / Held / Escalated).
- **Human-AI agreement:** percentage of decisions where the human accepted the AI's recommended action. Table of the decision log with an AI-vs-human column.
- Learning panel: latest pre and post competency scores if available.
- If no cycle is loaded, show a friendly "Load a cycle first" message with a link.

## 13. Knowledge repository (`knowledge/`)

| File | Contents | Used by |
|---|---|---|
| `domain.md` | Glossary and short notes: billing cycle, meter register, rollover, tariff slab, estimated bill, exception, MDMS, CIS | Learning mode notes, tooltips |
| `process.md` | The five meter-to-bill steps, exception handling, service requests and field operations (as next workflows) | Home stepper |
| `technical.json` | Data dictionary (fields, types, examples), validation rules and thresholds, API-like record shapes | Detection engine, docs page |
| `decision.json` | Section 7.1 | Explanation engine, billing, learning mode |
| `scenarios.json` | Section 11.2 | Learning mode |

**Scalability argument:** a new workflow (for example service requests) is added by adding a process description, its rules in `technical.json`, and its exception types and actions in `decision.json`, not by rewriting the app.

## 14. Tech and structure

Python 3.10+, Streamlit, pandas, numpy, plotly, scikit-learn (optional). Runs fully offline.

```
utillix/
  requirements.txt
  .streamlit/config.toml
  app.py
  pages/
    1_Exception_Queue.py
    2_Exception_Detail.py
    3_Billing_Gate.py
    4_Before_vs_After.py
    5_Learning_Mode.py
    6_Dashboard.py
    7_Ask_Utilix.py
    8_Knowledge.py
  assets/
    utilix_logo.png
  data/
    generate_data.py
    (generated CSVs)
  engine/
    detect.py  explain.py  billing.py  decisions.py  scoring.py  challenge.py  knowledge.py
    llm.py  copilot.py  simulation.py  ui.py
  knowledge/
    domain.md  process.md  technical.json  decision.json  scenarios.json
  tests/
    test_generator.py  test_detect.py  test_billing.py  test_scoring.py
```

Function contracts (all agents must follow exactly):
- `data.generate_data.generate(seed=42, n_accounts=500, current_period="2026-11") -> dict` with keys `customers`, `meters`, `readings`, `truth`.
- `engine.knowledge.load_knowledge() -> dict` with keys `technical`, `decision`, `scenarios`, `domain_md`, `process_md`.
- `engine.detect.detect_exceptions(readings, customers, meters, knowledge, current_period) -> DataFrame` (Section 6.2).
- `engine.explain.explain(exception_row, readings, knowledge) -> dict` (Section 7.2).
- `engine.billing.tariff_bill(units, customer_type) -> float`.
- `engine.decisions.apply_decision(exceptions_df, log, exception_id, decision, chosen_action_id, note, knowledge) -> (exceptions_df, log)`.
- `engine.billing.build_billing_run(readings, exceptions_df, customers, current_period) -> (billable_df, excluded_df)` and `can_release(exceptions_df) -> (bool, reason)`.
- `engine.challenge.build_challenge(readings, exceptions_df, customers, seed=7) -> DataFrame`.
- `engine.scoring.score_scenario(answer, scenario) -> dict` and `engine.scoring.summarise(results) -> dict`.
- `engine.scoring.score_decision(learner_answer, explanation) -> dict(points, max_points, feedback)` where `learner_answer = {cause_id, action_id, treatment}`.
- `data.generate_data.generate(..., rates=None)` as in 5.2.
- `engine.simulation.inject_exception(readings, meters, customers, meter_id, exception_type, period, seed=1) -> readings` (returns a new DataFrame).
- `engine.llm.generate(system, prompt, max_tokens=300) -> str | None` (None when no key is set or on any error; 8 second timeout; supports ANTHROPIC_API_KEY or OPENAI_API_KEY).
- `engine.copilot.build_index(knowledge) -> list[dict(chunk_id, source, text)]`, `engine.copilot.retrieve(question, index, k=4) -> list[dict]`, `engine.copilot.answer(question, knowledge, exception_row=None, readings=None) -> dict(answer, sources, used_llm)`.
- Extra session keys: `learner_mode`, `chat_history`, `use_llm`.

## 15. Acceptance tests (the QA checklist)

1. Generator: same seed gives identical output; 500 accounts; 400 Residential and 100 Commercial; 13 rows per meter.
2. `truth.csv` contains exactly 30 planted exceptions with the counts in 5.3.
3. Detection recall on planted exceptions is 100%; at most 3 false positives.
4. The 2 rollover cases are labelled POSSIBLE_ROLLOVER, the replaced meter POSSIBLE_METER_REPLACEMENT, the 2 festival accounts SEASONAL_PATTERN_MATCH.
5. Rollover corrected units for S3-style data equal `(99,999 + 1 − previous) + current`.
6. Impact formulas match Section 6.1.
7. Explanation text contains no unfilled `{placeholders}`.
8. Accept on a HOLD action gives Held; on RELEASE gives Resolved; Reject without a reason is refused and with a reason gives Escalated.
9. `can_release` is false while any exception is Pending.
10. Billing run excludes Held and Escalated, and marks estimated bills.
11. Challenge returns 40 rows with exactly 3 faults; scoring counts found, false alarms and missed correctly.
12. Learning scoring gives 0 to 3 per scenario; the level thresholds match 11.1.
13. App starts with `streamlit run app.py` offline; all six pages open without errors; theme is purple and white.
14. Dashboard works before any decisions are made.
15. `generate` with custom rates gives counts matching the rates (rounded) and at least 1 of every type.
16. `inject_exception` on a clean meter makes `detect_exceptions` return a new exception of the chosen type for that meter.
17. `copilot.retrieve("what is a rollover")` returns the rollover glossary chunk first; `copilot.answer` works with no API key and returns sources.
18. `llm.generate` returns None when no key is set; the AI rewrite keeps every number identical or falls back to the template text.
19. Learner mode hides the recommendation until submit; `score_decision` gives 0 to 3.
20. The logo shows on Home and in the sidebar; all four tabs of the Knowledge page render.

## 16. Demo script (about 3 minutes) and likely questions

**Script.** "You are a Digital Operations Manager and the billing cycle closes soon."
1. Home: load the cycle (500 records, 30 exceptions).
2. Queue: sorted by severity and money at risk.
3. Open the High spike: read Why, Impact, Next step.
4. Accept one, reject one with a reason; show the log.
5. Open a rollover: show it is a false alarm the system recognised.
6. Billing gate: only validated data goes through; release is blocked until nothing is pending.
7. Before vs After challenge: manual vs assisted result.
8. Learner mode: switch it on, make a shadow decision on one exception, see the score.
9. Learning mode: one scenario, then the competency score.
10. Ask Utilix: ask "What should I check first?" and show the sources.
11. Control Room: inject a spike live and watch the new exception appear.

**Likely judge questions.**
- *Is the AI real?* Detection is rules plus statistics with an Isolation Forest anomaly score as supporting evidence. Explanations come from our decision knowledge, and the Ask Utilix copilot answers from the knowledge repository (with an optional LLM that is told to use only that knowledge and never change a number). It is transparent and auditable, and the human always decides.
- *Why not a deep learning model?* Small data, and operations teams need explanations they can trust.
- *Can it extend?* Yes. New workflows come from new knowledge files and rules.
- *What if real data is unavailable?* The data is simulated on Sandeep's schema, realistic with rollovers, replacements and seasonality.
- *How do you measure success?* A timed before-vs-after task and pre/post competency scores in a pilot. The targets are goals, not results yet.

## 17. Build phases

Use the time the new deadline gives you, but finish each phase before starting the next. Every phase ends with passing tests and a short demo of what works.

**Phase 1, the core (must have):** data generator, knowledge files, the three detection rules, explanation templates, decision log and statuses, billing gate, Home, Exception queue and detail, basic theme and logo.
**Phase 2, intelligence:** polish the explanations, Isolation Forest anomaly score, `llm.py` with safe fallback, the AI rewrite toggle, the copilot and the Ask Utilix page.
**Phase 3, simulation and learning:** Control Room settings, live fault injection, the before/after challenge, learning mode scenarios, learner mode on live exceptions.
**Phase 4, polish:** dashboard, Knowledge page, README, full test suite and QA report, accessibility and readability pass.
**Phase 5, demo:** screenshots, DEMO_SCRIPT.md, backup recording, rename and update the pitch deck, rehearse twice.

Feature freeze before Phase 5. Rename GridReady to Utilix everywhere, and replace the mock visuals in the pitch deck with real screenshots.

## Corrections
- Rollover meters: set the current previous_reading at 99,800 or higher so that it rolls over this cycle, and work the 12-month history backwards.
- Medium spikes: use Residential meters with average 150 units or less, at 3.1x to 3.5x, so impact stays under Rs 5,000.
- Festival accounts: November at least 4x a normal month in both years, within 10% of each other.
- Consecutive missing: last cycle's current_reading is null; this cycle's previous_reading is the last actual reading. Recommend CHECK_COMMS (add this variant to decision.json).
- Learner mode cause: single missing reading accepts any listed cause; default spike accepts LEAK_OR_LOAD or METER_FAULT; consecutive missing is COMMS.
- Marking a re-read done requires a confirmed reading. Never bill negative or missing units.
- Before vs After: both trainee rounds use the same 40 readings. The comparison reports trainee selections and detector flags separately, using planted labels to score each.
