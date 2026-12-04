# Utilix live demo

## Before the audience arrives

1. Use a laptop with Python 3.10+ and the project dependencies already installed. No API key is needed.
2. From the project folder, start the app:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

3. Open `http://localhost:8501` in Edge or Chrome at 100% zoom and 1920 x 1080.
4. Confirm **Use AI rewrite** is off. Load the default cycle, then return to Home. The cycle is synthetic and repeatable.
5. Keep `docs/screenshots/` and `FAQ.md` ready as fallbacks. Use an updated capture for Before vs After once the team has recorded the repaired comparison.

## Three-minute walkthrough

### 0:00-0:15 - Load the cycle

- **Click:** **app** (Home) in the sidebar, then **Load cycle**.
- **Say:** "I'm the Digital Operations Manager, and the billing cycle is closing. This synthetic cycle has 500 accounts and 30 planted exceptions."
- **Show:** 500 accounts in the cycle, 485 readings received, 470 clean readings, and 30 exceptions.
- **Training entry:** On Home, **Start case** opens the first learner review directly. **Resume case** returns to the selected case.

### 0:15-0:35 - Find the highest-risk case

- **Click:** **Exception Queue** in the sidebar. Point out that High severity and higher impact are listed first.
- **Click:** Select `EX-0001` in **Open an exception**, then **Open detail**; use **Exception Detail** in the sidebar if needed.
- **Say:** "Rules and historical comparisons flag readings. An optional anomaly score adds context. The team still decides what happens to each case."
- **Show:** WHY, IMPACT, NEXT STEP, and the recommended action.

### 0:35-0:55 - Record human decisions

- **Click:** Leave **Accept** selected and click **Save decision** for the first case.
- **Click:** Return to Exception Queue, choose `EX-0002`, then **Open detail**.
- **Click:** Choose **Reject**, enter `Please verify the meter before closure.` in the reason field, and click **Save decision**.
- **Say:** "Accepting a Hold keeps the item out of billing. Rejecting requires a reason and escalates the case."
- **Click:** **Dashboard** and point to **Human and AI decisions** to show the recorded choices.

### 0:55-1:10 - Review a rollover

- **Click:** Return to Exception Queue, choose `EX-0029`, then open its detail.
- **Say:** "This drop is recognized as a possible register rollover. Utilix shows corrected units, but a person still reviews it."
- **Show:** Previous reading, current reading, corrected units, and the reason.

### 1:10-1:25 - Practise without changing the case

- **Click:** Turn on **Learner mode** in the sidebar. Choose `EX-0003` in the queue, open its detail, and answer the three questions under **Your review**.
- **Click:** **Submit my review**.
- **Say:** "This shadow answer gets a score and feedback. It does not change the exception status or billing data."

### 1:25-1:45 - Show the release control

- **Click:** **Billing Gate**. Point out that release is blocked while exceptions are Pending.
- **Click:** Expand **Demo shortcuts** and select **Simulate: resolve all pending with AI recommendation**. This is a demo acceleration; each acceptance is still logged.
- **Click:** **Release to billing**.
- **Say:** "There are no Pending cases now. Held and escalated cases remain excluded; only clean or reviewed billable rows enter the preview."

### 1:45-2:10 - Compare manual and assisted review

- **Click:** **Before vs After** -> **Manual review** -> **Start manual review**.
- **Click:** Select the readings you believe are faulty, then **Submit manual review**.
- **Click:** **Assisted review** -> **Start assisted review**. Review the detector’s flags and explanations, select the readings you would investigate, then click **Done reviewing**.
- **Say:** "Both rounds use the same 40 synthetic readings. We report the trainee’s selections and time for each round, and score the detector’s own flags separately against planted faults. The second round is a walkthrough on familiar data, so these results don’t prove time savings."

### 2:10-2:25 - Show learning feedback

- **Click:** **Learning Mode**. On the first scenario, choose **Missing reading**, meter access as the likely cause, and a field re-read as the next action. Select **Check my answer**.
- **Say:** "Each answer gets up to three points and a short explanation. The full competency level appears after completing all seven scenarios; that longer assessment can continue after this three-minute overview."

### 2:25-2:40 - Ask the copilot

- **Click:** **Ask Utilix** -> **What should I check first?**
- **Say:** "The answer is grounded in the local knowledge repository, and its sources are shown. Without a provider key, this still works offline."

### 2:40-3:00 - Inject a live fault

- **Click:** **app** (Home) in the sidebar, then expand **Inject a live exception**. Select `MTR-0001`, choose **Abnormal spike**, and click **Inject exception**.
- **Say:** "A new synthetic fault is injected live and added to the review queue. Utilix advises; people decide."
- **Show:** The success message and the updated exception count.

## If something goes wrong

- **The cycle will not load:** Click **Reset demo**, then **Load cycle** again. If it still fails, use `home_after_load.png` and the queue/detail screenshots while explaining that the app runs locally.
- **An exception is unavailable:** Use `EX-0001` or select any visible Pending exception. If a case has already been reviewed, choose another Pending row.
- **The release button is disabled:** This is the intended safety gate. Review the Pending count. Use the Demo shortcuts action only to accelerate the walkthrough, then release.
- **The LLM is unavailable or no key is configured:** Leave **Use AI rewrite** off. Say: "The deterministic rules, templates, and local knowledge search work without a hosted model."
- **The live injection is not available:** Confirm a cycle is loaded and select a meter from **Clean meter**. If no clean meter remains, use `control_room_live_injection.png`.
- **The app or browser fails:** Use the screenshots in `docs/screenshots/` and the two-minute recording if the team has prepared one. Do not claim that a screenshot is a live run.

## Pitch deck edits

No presentation file is included in this repository; apply these edits to the competition deck:

1. Replace every `GridReady` reference with `Utilix`; use the supplied logo and the exact tagline **"Detect the Flaw, Transform the Flow."**
2. Replace mock screens with the matching images in `docs/screenshots/`. Use `d1_system_flow` for the workflow, `d2_detection_tree` for detection, `d3_exception_lifecycle` for controls, `d4_learning_loop` for training, `d5_architecture` for architecture, `d6_challenge` for evaluation, `d7_manual_today` for the manual-work problem, and `d8_before_after` for the comparison.
3. Keep the default-cycle numbers consistent: **500 synthetic accounts; 400 Residential and 100 Commercial; 485 readings received; 470 clean readings; 30 planted exceptions (15 missing, 5 negative, 10 spikes).** Do not label these as production data.
4. Describe rule-based detection and the optional anomaly score. A person reviews and records decisions. Core checks, templates, and local knowledge search work offline. Hosted text rewriting requires a key. Refer to Sandeep’s feedback as industry input and keep partnership, production performance, and verified savings claims out of the deck.
5. Label challenge and competency results as prototype measurements on synthetic data. Keep the detector comparison separate from the two trainee rounds. Show pilot figures as targets.

## Two-minute backup recording

Before the event, record the same core sequence with a screen recorder such as OBS Studio:

1. Set the canvas/output to 1920 x 1080 and 30 fps; capture the browser window and keep the cursor visible.
2. Start on Home with the cycle loaded. Record Queue -> High spike detail -> Billing Gate -> one challenge result -> Ask Utilix with sources -> live injection.
3. Keep narration to the same short lines above. Stop at two minutes, review the recording once, and save it locally as `utilix-demo-backup.mp4`.
4. Copy the recording and screenshots onto the demo laptop. If OBS is unavailable, use the built-in Windows screen recorder available on that laptop.

## Run offline on a laptop

Prepare and install dependencies **before** disconnecting from the internet. From the project folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "from data.generate_data import generate; generate(seed=42)"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The generator writes synthetic `customers.csv`, `meters.csv`, `readings.csv`, and `truth.csv` files under `data/`. The app can also regenerate the cycle locally by clicking **Load cycle**. If the laptop has no internet at setup time, install dependencies from a prepared local wheelhouse with `pip --no-index --find-links <wheelhouse> -r requirements.txt`. Open `http://localhost:8501` in the browser. Leave **Use AI rewrite** off and do not configure external API keys; all core screens use local code and knowledge files.
