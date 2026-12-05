# Utilix: product to-do list based on Sandeep’s message

Working product plan for discussion, 5 December 2026. The point numbers below match [the message-by-message research](Sandeep_Message_Research.md). These are proposed tasks, not claims that the features are already implemented or approved. Check existing behavior before changing it. Sandeep’s core request is the meter-to-bill experience; interface ideas and educational additions are our proposed design.

## Product direction

**Build the Digital Operations Manager experience fully under Explore Roles.** A fresher opens the role, understands the job, observes a realistic case, and enters the simulated utility software to do the work. The simulator is a real interactive product experience, not just a role description or quiz.

**Keep the workflow central.** Explore Roles is an entry point; the learner’s work is the meter-to-bill workflow inside the simulated software. The AI-enabled Utility Analyst supports the manager in that workspace by surfacing patterns, evidence and recommendations. We can explain the analyst as a capability and explore a dedicated role later; do not assume a separate analyst is required on every case.

**One connected journey:** Explore Roles → Digital Operations Manager → role introduction / shadowing → open simulated operations software → receive and validate readings → investigate exception with analyst assistance → choose and explain an action → see field or billing consequences → review feedback → practise another case. Knowledge and a contextual coach are available throughout. The exact navigation and visuals remain proposals for review.

## Point-by-point product to-do

### Context and target user

**1. Sandeep’s SMART360 experience**
- [ ] Use his guidance to frame a utility-operations learning product and research publicly documented workflows.
- [ ] Cite sources in the knowledge hub. Do not present Utilix as an official Bynry product or partnership.

**2. Connected utility operations**
- [ ] Create a simple visual map from meter / reading source → meter-data validation → exception review → billing.
- [ ] Let the user open each stage to see what information enters and leaves it.

**3. Domain understanding plus intelligent decisions**
- [ ] Set an outcome: learner identifies the issue, uses evidence, chooses an action and explains its customer and business impact.
- [ ] Connect every recommendation to case facts so the trainee learns the reasoning.

**4. Digital Operations Manager as primary role**
- [ ] Fully develop this role under **Explore Roles**: responsibilities, a day at work, software used, decisions, handoffs and consequences.
- [ ] Give it a guided learning path, shadowing, a practical simulator and assessment linked to the same case.
- [ ] Show a manager workspace with a queue, case details and billing readiness; explain that real titles and authority vary by utility.
- [ ] Done when a fresher can enter through the role and complete a coherent meter-to-bill case.

**5. AI-enabled Utility Analyst support**
- [ ] Place analyst support inside the simulated software: historical comparison, anomaly explanation, prioritisation and suggested next steps.
- [ ] Make it clear which outputs come from rules, optional anomaly scoring or a language model; show the supporting facts.
- [ ] The manager makes and records the decision; an analyst role page can be an expansion, not a mandatory separate handoff.

**6. Workflow before job titles**
- [ ] Design the screens and state changes around the job to be done: evidence → decision → status → downstream effect.
- [ ] Keep role exploration connected to that workflow, with no artificial sequence requiring four roles in each case.

### Meter-to-bill workflow and simulator

**7. Receive meter data**
- [ ] Build or verify a load/generate readings step displaying cycle, reading date, source, meter, linked account and incoming value.
- [ ] Show missing expected readings separately from readings received with a value of zero.

**8. Detect missing, abnormal and inconsistent data**
- [ ] Run explainable configured checks for missing reads, negative consumption and high usage; show which check triggered and its inputs.
- [ ] Say a spike is an exception to investigate, not proof of theft or meter failure.

**9. Flag cases for review**
- [ ] Provide a searchable exception queue with account, meter, exception type, reason, priority and current status.
- [ ] Open a complete case from the queue and return to the same place after review.

**10. Investigate and resolve**
- [ ] Present relevant history and case evidence, then permit appropriate actions: accept, request verification, hold, estimate, correct or escalate according to simulator policy.
- [ ] Require a reason and track the decision, actor, status and timestamp; preserve the original incoming reading.

**11. Control billing readiness**
- [ ] Show each account’s billing eligibility and the cycle’s readiness separately.
- [ ] State the simulator policy clearly: pending cases block cycle release; held or escalated accounts stay out as configured. Do not imply all real utilities follow this rule.
- [ ] Recalculate eligibility after a decision and show why billing can or cannot proceed.

**12. Teach manual and assisted work**
- [ ] Offer a manual review where learners inspect readings and make choices, followed by an assisted review with evidence and flags.
- [ ] Explain that real utilities vary in how much is manual; avoid claiming measured savings without evidence.

**13. Actionable intelligence**
- [ ] Show the actual detector output separately from the learner’s review and ground each suggested action in evidence.
- [ ] Track recommendations, human choices and outcomes without presenting the system as autonomous.

**14. Interactive AI-assisted simulator**
- [ ] Build a usable workspace where the learner loads a cycle, opens a case, investigates, acts and sees resulting state changes.
- [ ] Provide contextual assistance for questions and reasoning. If an AI provider is unavailable, clearly show any local fallback and its limits.
- [ ] Verify the whole path works in one session, including returning to the queue and billing screen.

**15. Simulated utility environment**
- [ ] Populate connected synthetic accounts, service points, meters, histories, cycles, exceptions, statuses, work orders and billing records.
- [ ] Label simulated tariffs, thresholds and assumptions; keep data consistent across every screen.
- [ ] Support reset or replay and optionally introduce a controlled new event to observe its effect.

**16. Ingest sample readings**
- [ ] Let the user select a prepared data set or generate one and see counts received, expected and missing.
- [ ] Validate fields and meter/account links before running checks; report malformed input clearly.

**17. Identify reading and billing exceptions**
- [ ] Provide distinct cases for missing, negative and unusually high readings with understandable status and next steps.
- [ ] Where useful distinguish a reading-validation problem from a later billing/usage problem.

**18. Explain the flag**
- [ ] Display previous and current registers, usage calculation, historic average, reference period and exact triggered condition.
- [ ] For a synthetic example, show 8,844 − 8,100 = 744 kWh, compared with 240 kWh average = 3.1×.

**19. Suggest defensible next steps**
- [ ] For each recommendation explain what evidence supports it and what information is still missing.
- [ ] Offer possible routes such as accept genuine use, re-read, hold, escalate or approved estimation; avoid claiming a root cause without proof.

**20. Human review of recommendations**
- [ ] Allow accept, modify or reject, with an explanation and audit record of the suggested and chosen actions.
- [ ] Separate a practice answer from an actual simulated operational decision so users know when state changes.

**21. Explain why, business impact and next step**
- [ ] On each case show the triggered rule, likely customer/utility impact and proposed next action together.
- [ ] Label projected amounts as estimates, show the synthetic tariff and calculation, and never call possible exposure confirmed loss.

### Software research and knowledge repository

**22. Study CIS, MDMS and utility management software**
- [ ] Teach CIS as customer/billing context and MDMS as meter-data processing; describe an integrated platform’s possible connections.
- [ ] Use Bynry, Oracle, Itron and Landis+Gyr public materials to inform representative flows, with citations in the hub.

**23. SMART360 breadth and first-case scope**
- [ ] Show where meters, customer accounts, field work and billing fit in a broader platform map.
- [ ] Complete the meter-to-bill case first. Mark payment, assets and other modules as possible future work rather than pretending they are already operational.

**24. Ground research in public sources**
- [ ] Link relevant sources next to descriptions, separate vendor examples from our fictional simulator and record assumptions.
- [ ] Avoid copying private screens or claiming knowledge of Bynry’s internal business rules.

**25. Structured knowledge repository**
- [ ] Provide a searchable, browsable knowledge hub with domain, process, technical and decision sections.
- [ ] Open the relevant entry directly from the current case; link sources and simulator assumptions.

**26. Domain knowledge**
- [ ] Write beginner explanations and examples for account, service point, register, kWh, meter, billing cycle, AMI, MDMS, CIS and VEE.
- [ ] Add contextual definitions beside unfamiliar terms without forcing a learner to leave the task.

**27. Process knowledge**
- [ ] Create step-by-step process maps for meter-to-bill, exceptions and optional field-work handoffs.
- [ ] At each step show owner/function, information in, action, status and output; describe where practices can differ.

**28. Technical knowledge**
- [ ] Add a data dictionary with field name, type, meaning, unit, source and synthetic example.
- [ ] Explain configured validation rules and show a sample Utilix data object without presenting it as a real vendor API.

**29. Decision knowledge**
- [ ] Document exception categories, evidence to inspect, possible actions, approval assumptions and resulting billing status.
- [ ] Present policy thresholds as configurable simulation choices and distinguish a hint from the solution.

**30. Customer data**
- [ ] Connect customer ID, account ID and customer type to the relevant service point and simulated tariff.
- [ ] Explain the distinction between a customer and an account in the interface.

**31. Meter data**
- [ ] Show meter ID, type, installation date and linkage to service point/account; include replacement context where relevant.
- [ ] Prevent a comparison across meter changes from appearing automatically valid without the needed context.

**32. Reading data and provenance**
- [ ] Show previous and incoming reading, reading date, source and billing period.
- [ ] Preserve the original incoming value, verified field result and any approved correction as separate, auditable events.

**33. Consumption and averages**
- [ ] Show current minus previous register with units and the period used for the historic average.
- [ ] Provide learning notes for rollover, replacement and multiplier cases, and avoid applying the simple formula blindly.

**34. Exception types**
- [ ] Build distinct learning scenarios for missing data, negative calculated use and a usage spike; explain possible causes and evidence.
- [ ] Add both genuine and erroneous spikes so a flag never means an automatic correction.

**35. Billing information**
- [ ] Display billing period, reading/exception status, account eligibility and estimated bill calculation.
- [ ] Clearly label actual, verified and estimated data and explain later reconciliation when estimation is used.

**36. Synthetic data only**
- [ ] Use fictional names, account numbers, meter records and tariffs; mark the whole environment as simulated.
- [ ] Check any imported demo data for real personal or confidential utility information.

**37. Realistic synthetic data**
- [ ] Generate coherent account–meter relationships and believable monthly variations, including seasons and different customer types.
- [ ] Include normal values, missing records and both genuine and erroneous anomalies; request practitioner review before claiming realism.

### Success criteria and learning outcomes

**38. Domain understanding**
- [ ] Check that a beginner can explain a meter register, derive consumption, identify an exception and describe its billing impact.
- [ ] Use a short written or spoken explanation plus a practical case, not only memorised definitions.

**39. Intelligence**
- [ ] Test detector accuracy against labelled synthetic cases and show explanations tied to actual evidence.
- [ ] Explain which parts use configured rules, optional anomaly scores and hosted AI; do not overstate capability.

**40. Practical application**
- [ ] Let an operator complete an identifiable task: inspect a case, record a decision, request follow-up when needed and see billing status.
- [ ] Ask an industry reviewer whether the scenario, actions, evidence and handoffs are credible.

**41. Human–AI collaboration**
- [ ] Provide evidence behind the recommendation and controls to accept, change or reject it.
- [ ] Record the human reason and result, with no automatic billing decision represented as human approval.

**42. Learning that scales**
- [ ] Reuse the same educational structure and feedback rubric across high-use, missing-read and rollover scenarios.
- [ ] Make scenarios data-driven where practical; consider other workflows only after the first is coherent.

**43. Before-and-after comparison**
- [ ] Verify both modes use the same 40 synthetic readings; show system flags separately from the trainee’s decisions.
- [ ] Explain that doing the same set twice introduces familiarity, so this is a demonstration rather than proof of productivity gains.

**44. Bridge the academic–industry gap**
- [ ] Connect technical inputs to the business process and consequences in each exercise.
- [ ] Avoid inventing a quantified skills gap or job-placement claim.

**45. Support graduates new to utilities**
- [ ] Start with plain-language physical context: what a meter measures, what a register means and why a bill depends on it.
- [ ] Offer optional hints and a quick glossary throughout the simulator, while letting experienced users skip basics.

**46. Reading-to-bill consequences**
- [ ] Show the calculation from reading to kWh to a projected bill using a clearly stated synthetic tariff.
- [ ] Compare outcomes when evidence supports accepting versus correcting a reading; distinguish estimate from actual invoice.

**47. Business and customer impact**
- [ ] Show plausible overbilling, underbilling or delayed billing when supported by the scenario.
- [ ] Show formula and assumptions for potential exposure; do not equate a flag with confirmed revenue loss.

**48. Field and customer operations**
- [ ] When evidence warrants it, create a simulated field re-read request with meter, service point, reason and status.
- [ ] Show dispatch/technician return and let the office reviewer compare the original and verified readings before approval.
- [ ] Include an alternative case resolved without a visit to avoid teaching that every exception needs field work.

**49. Experiential learning**
- [ ] Implement a proposed learning sequence: watch a case, try it with hints, see consequences, receive specific feedback, then try a fresh case.
- [ ] Use a timeline or animation to make the event and its software consequences clear, while keeping actions and evidence functional.
- [ ] Assess transfer with a new comparable case; the visual format and coaching design are team proposals, not explicit requirements from Sandeep.

**50. Learn and execute with guidance**
- [ ] Ask the learner to choose an action and explain it in their own words, with optional multiple-choice support and staged hints.
- [ ] Give feedback on issue, evidence, action and impact; let the coach ask a follow-up instead of declaring every unconventional answer wrong.
- [ ] Keep AI grounded in the case and knowledge hub; clearly communicate when feedback is unavailable or uses a local fallback.

**51. Small, functional and grounded**
- [ ] Prioritise a complete end-to-end manager journey and reliable state changes before adding many modules or 3D features.
- [ ] Test load → detection → investigation → decision → handoff if needed → billing → feedback, then obtain utility expert review.

**52. Closing and collaboration**
- [ ] Keep a concise list of assumptions and targeted questions for Sandeep or another utility professional.
- [ ] Treat his encouragement as context, not another feature requirement or evidence of a partnership.

## Suggested delivery order

1. **Foundation:** stable synthetic records, configured checks, preserved source readings and correct state transitions (7–11, 15–18, 30–37).
2. **Complete the manager role:** Explore Roles entry, role introduction, integrated simulated workspace, analyst assistance and billing outcome (4–6, 13–14, 19–21, 40–41).
3. **Teach through the work:** contextual four-part knowledge hub, guided shadowing, hints, learner explanation and feedback (25–29, 38, 44–50).
4. **Validate and expand:** a second contrasting case, fair before/after exercise, practitioner review, and only then additional role/workflow depth (34, 42–43, 51–52).

These tracks overlap: build a thin end-to-end case early so users can review the actual journey. A screenshot or visual mock-up demonstrates proposed layout, not working functionality.

## Acceptance journey for the first complete case

- [ ] A learner opens Explore Roles → Digital Operations Manager and can explain the role’s purpose.
- [ ] The learner observes a synthetic high-reading event, opens the simulated software and sees the exception and source evidence.
- [ ] Analyst support explains the rule and potential impact, while the learner chooses a reasoned action.
- [ ] If requesting a field re-read, the simulator tracks the request, returns a simulated reading and preserves original and verified values.
- [ ] The learner approves or rejects a correction; the audit trail and account/cycle billing statuses reflect the decision.
- [ ] The learner sees calculated billing consequences, receives feedback and can find the relevant knowledge explanation.
- [ ] A contrasting genuine-spike case demonstrates that unusual usage does not always mean an incorrect read.
