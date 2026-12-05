# Research on Sandeep’s message and Utilix

Prepared 5 December 2026 for Team Incognito Mode. This document paraphrases every substantive point in Sandeep’s message, compares it with public utility-software and training sources, and maps it to the current prototype. His message was supplied by the team. Proposed interface details are our interpretations, and utility-specific practice should be validated with a professional.

## Main finding

The requested core is a synthetic meter-to-bill exception simulator. A person playing a Digital Operations Manager, supported by analyst capabilities, should investigate an unusual or missing reading, understand its potential impact, choose a response, and see the billing consequence. A fresher should be able to learn and practise this workflow with AI assistance.

The four role titles from the team’s notes are possible learning categories. Sandeep explicitly prioritized the Digital Operations Manager, supported by analyst capabilities, and emphasized the business workflow. He did not prescribe four distinct workers or a fixed sequence of handoffs.

## Research method and boundaries

- Read Sandeep’s complete supplied message, from the introductory context through the closing. Each substantive sentence and each item in his field lists and evaluation criteria is mapped below.
- Compared Bynry SMART360, Oracle Utilities, Itron and Landis+Gyr public product and training documentation, plus public utility job descriptions.
- Inspected the local combined Streamlit branch at commit 7078e1a. The branch may differ from other copies or later commits.
- Public material supports representative workflows. It does not disclose Bynry’s private configuration, customer data or the exact responsibilities at a particular utility. Vendor results are vendor-reported and are not results for Utilix.
- Distinguish Sandeep’s requirements, documented industry examples, the current implementation, and our proposed design. Fictional tariffs, thresholds and records must be labelled as simulation assumptions.

## 1. His message, point by point

### Industry context

**1. His experience and SMART360.** Sandeep speaks from utility technology and involvement with Bynry’s SaaS platform. That gives context to his recommendations. The message does not establish a partnership, certification, or access to private software documentation. [Bynry SMART360](https://www.bynry.com/utility-management-software)

**2. Utility operations are becoming connected, automated and data-driven.** Show how information moves from a meter or reading source into software and then billing. Oracle describes raw measurements, validation, final measurements and usage calculation as distinct stages. [Oracle initial measurements](https://docs.oracle.com/en/industries/energy-water/billing-cloud-service/24c/bcs-user-guides/Topics/D1_BG_About_Initial_Measurement_Data.html)

**3. People need domain understanding and the ability to use intelligent systems for business outcomes.** The learner should explain how the evidence connects to an action and its effect on the customer and billing. A proposed learning outcome is that a fresher can review a reading, justify a decision, and describe what happens next.

### Target user and priority workflow

**4. Digital Operations Manager is the primary user.** Provide a practical operations workspace with a review queue, case evidence, recorded decisions and billing readiness. Actual job titles and approval rights vary. A public billing-manager description illustrates supervisory and billing responsibilities. [City of Coppell utility billing manager](https://www.coppelltx.gov/DocumentCenter/View/8685/SFE--Utility-Billing-Manager)

**5. AI-enabled Utility Analyst capabilities support the manager.** The software can compare history, prioritize and explain anomalies. This does not require a separate person called an AI analyst to touch every case. Itron trains operators and super-users to monitor and resolve validation exceptions. [Itron functional training](https://na.itron.com/w/itron-enterprise-edition-functional-basics-training)

**6. Understand the workflow rather than designing only around a title.** Model the task, evidence, system state, human decision and outcome first. A single worker may perform several functions in a small utility.

**7. Meter data is received.** Show the meter, account or service point, date, source and value. Sources can include smart meters and field reads. Data must match the correct meter and account. [Bynry meter-data overview](https://www.bynry.com/learn/what-is-meter-data-management)

**8. The system identifies missing, abnormal or inconsistent readings.** Show the configured check and inputs behind the flag. A spike needs investigation; it does not establish theft, a faulty meter, or an incorrect reading. Oracle documents comparison with historical statistics and other VEE checks. [Oracle validation rules](https://docs.oracle.com/en/industries/utilities/billing-cloud-service/2610/bcs-user-guides/d1_bg_about_imd_validations.html)

**9. Exceptions are flagged for investigation.** Provide an actionable queue with the account, meter, issue, status and evidence, and let the operator open the case. Landis+Gyr describes processing exceptions that its rules have not resolved automatically. [Landis+Gyr MDMS](https://www.landisgyr.com/product/core-mdms/?download=178957&filename=%2Fwebfoo%2Fwp-content%2Fuploads%2F2013%2F04%2FGridstream_MDMS_Product_Sheet.pdf)

**10. Operations validates and resolves exceptions.** A person checks the evidence and records the appropriate outcome. Depending on the evidence and configured policy, the person may accept a genuine read, request verification, estimate, correct, hold or escalate. Oracle documents high/low review and requesting a field re-read. [Oracle high/low review](https://docs.oracle.com/en/industries/energy-water/customer-care-billing/24c/ccbcs-user-guides/Topics/C1_BP03MeterRead_Review_High_Low.html)

**11. Only validated data moves into billing.** Utilix can explicitly use its rule that pending cases block cycle release and held/escalated accounts stay out. Real-world settings differ. Oracle documents a configuration in which some flagged reads remain usable unless an operator disallows them. Identify the Utilix gate as the simulated utility’s policy. [Oracle high/low checks](https://docs.oracle.com/en/industries/utilities/customer-care-billing/2610/ccbcs-user-guides/c1_bp03meterread_high_low_checks.html)

**12. Existing operations involve manual intervention, domain knowledge and repetitive checks.** The training task should let the trainee inspect relevant context and then compare the assisted version. What is manual depends on the utility.

**13. Intelligence should identify exceptions, recommend actions and improve decisions.** Display the rule and evidence, the recommendation and the human decision. Measure detector flags separately from the learner’s choices.

### Nature of the deliverable

**14. Interactive software simulator with AI-assisted intelligence.** A user loads or selects data, investigates, decides and sees a result. Sandeep’s task calls for a usable workflow, with AI as support for the person doing it.

**15. Simulated utility environment.** Include a cycle, accounts, meters, exception queue, statuses and billing gate. Fault injection can show how changes affect the workflow. Label the data and tariff synthetic.

**16. Ingest sample meter readings.** Load or generate readings and show the cycle, received readings and missing records. The message does not require an integration to a live utility.

**17. Identify abnormal readings and billing exceptions.** Make missing, negative and high usage actionable cases. In real platforms, measurement exceptions and downstream usage-calculation exceptions can arise at different stages. [Oracle functional overview](https://docs.oracle.com/en/industries/energy-water/market-settlements-management-cloud-service/24c/msmcs-user-guides/Topics/D1_AG_Overview.html)

**18. Explain why the particular exception was flagged.** Show the rule, current and previous readings, calculated usage, reference period and average. Example: 8,844 minus 8,100 is 744 kWh; against a 240 kWh average that is 3.1 times the average. These are synthetic teaching values.

**19. Suggest corrective actions or next steps.** Explain what evidence would support acceptance, a re-read, estimation or holding. A recommendation should not be represented as a confirmed cause. A field request is one possible outcome. [Oracle field activity creation](https://docs.oracle.com/en/industries/energy-water/customer-care-billing/23a/ccbcs-user-guides/Topics/C1_BP04FieldWork_How_Are_Field_Activities_Created_.html)

**20. A human reviews, accepts or rejects the recommendation.** Preserve the recommendation, actual decision, reason and status. A learner’s practice answer and the operational action should be understandable as distinct steps.

**21. Explain why, business impact and next step together.** A high inaccurate reading can overstate a customer’s bill. A delayed or understated reading can affect the utility’s billing or revenue. Show an estimated amount only with its synthetic tariff and assumptions. Do not present estimated risk as a realized loss.

**22. Study CIS, MDMS and smart utility management platforms.** A CIS manages customer and billing context. An MDMS receives and processes meter data for downstream use. An integrated platform connects operational activities; boundaries differ across utilities. [Itron glossary](https://apps.itron.com/ItronGlossary/ItronGlossary.pdf#page=143) · [Landis+Gyr MDMS](https://www.landisgyr.com/nam/en/home/software/meter-data-management-system)

**23. SMART360 is an example covering customer information, billing, meters, field service, assets, payments and self-service.** Use public information as workflow inspiration. The complete platform scope is broader than Sandeep’s first meter-to-bill scenario. [Bynry platform](https://www.bynry.com/utility-management-software)

**24. Use publicly available product information.** This research uses published vendor documentation and utility job descriptions. It does not assume access to internal Bynry screens, rules or data.

### Knowledge repository and data schema

**25. Build your own structured knowledge repository.** Make it visible and usable from a case. Attribute external concepts and identify simulator-specific assumptions.

**26. Domain knowledge covers terminology, metering, billing cycles, customer accounts and operations.** Teach meter register, service point, account, kWh, billing cycle, AMI, MDMS, CIS and VEE in plain language. [Oracle glossary](https://docs.oracle.com/en/industries/utilities/meter-solution-cloud-service/2610/mscs-user-guides/d1_bg_glossary_of_terms.html)

**27. Process knowledge covers meter-to-bill, exception handling, service requests and field operations.** Explain what each step receives and produces and where a handoff happens. A field visit is one possible path when the available evidence is insufficient. [Oracle service-order field activities](https://docs.oracle.com/en/industries/utilities/billing-cloud-service/264/bcs-user-guides/Topics/D1_AG_Understanding_Field_Activities.html)

**28. Technical knowledge covers dictionaries, field definitions, validation rules and API-like structures.** Give each field a type, unit, purpose and synthetic example. Any example API objects should be described as Utilix examples rather than Bynry’s private interfaces.

**29. Decision knowledge covers business rules, categories, resolution guidelines and actions.** State which evidence supports an action, what status it produces and how billing is affected. Thresholds and permitted actions in Utilix are configurable simulation choices.

**30. Customer fields include customer ID, account ID and customer type.** Explain their relationship and the tariff selected by customer type. A simplified simulator need not imply it covers every production account arrangement.

**31. Meter fields include meter ID, meter type and installation date.** Link the correct meter to the account or service point. Installation and replacement information can affect how previous and current readings are compared.

**32. Reading fields include previous reading, current reading and reading date.** Preserve the originally received value when a field result or authorized correction changes it. Show source and period when relevant.

**33. Consumption fields include units and average consumption.** Make the calculation and averaging period visible. Register rollover, meter replacement or meter multipliers can require extra context. [Oracle measurement data](https://docs.oracle.com/en/industries/energy-water/billing-cloud-service/24c/bcs-user-guides/Topics/D1_BG_About_Initial_Measurement_Data.html)

**34. Exception examples are missing reading, negative consumption and abnormal spike.** Missing is different from a verified zero. A negative difference may indicate rollover, replacement or error. A spike may be genuine.

**35. Billing fields include period, estimated bill and exception status.** Show account eligibility and cycle readiness separately. Clearly label actual, verified and estimated values. Bynry describes reconciling estimates with later actual readings. [Bynry VEE](https://www.bynry.com/learn/what-is-vee-in-meter-data-management)

**36. Use synthetic records and no confidential customer information.** All names, IDs, readings and tariff examples in the demonstration should be synthetic.

**37. Make simulated data realistic.** Use consistent meter/account relations, plausible historical variation, missing data, seasonal highs and both genuine and erroneous exceptions. These are plausible scenarios, not a claim of validation against a real utility.

### Success criteria

**38. Domain understanding.** A fresher should be able to explain how meter readings become usage and how an exception can affect a bill.

**39. Intelligence.** The system should find exceptions and give meaningful evidence and explanations. State which logic is rules, which is an anomaly score and which uses a hosted language model.

**40. Practical application.** A utility professional should be able to carry out an identifiable task using the simulator: inspect an exception, record a decision, request follow-up and inspect billing status. An industry professional should validate whether the task and choices are credible.

**41. Human–AI collaboration.** Make the recommendation inspectable and let a person accept, edit or reject it. Record the outcome. Meaningful oversight requires that evidence be available to the reviewer.

**42. Scalability of learning.** Reuse the learning structure across a spike, rollover and missing-reading scenario. Extension to another workflow is a future design option.

**43. Before-and-after demonstration.** The current combined build uses the same synthetic 40 readings in manual and assisted rounds and scores trainee choices and detector flags separately. The second review benefits from familiarity with the data, so it demonstrates the workflow without establishing a controlled productivity gain.

### Employability and learning

**44. Industry practices and academic preparation can differ.** Teach how a technical reading affects an operational and financial outcome. Sandeep identifies the skills gap without quantifying it in his message.

**45. A graduate may know software but not utility processes.** Explain the physical and business meaning of each piece of data before expecting a decision.

**46. A reading affects a customer’s bill.** Show how the reading becomes consumption and how a simulated tariff translates consumption into an estimated bill.

**47. An exception can affect revenue.** Explain possible overbilling, underbilling or delayed billing based on the case. Keep estimated impact distinct from a confirmed financial loss.

**48. A field activity connects with customer operations.** Show a work request and returned result when needed. An office review can also resolve a case from existing evidence.

**49. Experiential learning bridges the gap.** A possible design is to observe, try with hints, see the consequence, receive feedback, and practise a fresh case. Bynry describes role-based sandbox training; its Island Water case describes sandbox practice before go-live. The latter is a water utility example. [Bynry training](https://www.bynry.com/training-and-adoption) · [Island Water case](https://www.bynry.com/customer-stories/island-water-authority)

**50. A fresher should learn, understand and execute a real workflow with AI guidance.** The trainee should act and explain why. Free-text responses, a coach avatar and shadowing are team design ideas that could support this expectation; the message does not specify their interface.

**51. Build something small, functional and grounded.** Complete and verify a credible case before expanding breadth. Ask an operations professional to review its evidence, choices and outcomes.

**52. His closing conveys encouragement and interest in seeing the build.** It does not add a technical requirement or establish a formal partnership.

## 2. Software research in practical terms

**Bynry.** Its public MDMS material describes collection, configured VEE, exception queues, estimated reads where allowed and later reconciliation. Its field-service material describes dispatchers, supervisors and technicians as well as downstream billing. The South Asian electric-distribution case combines MRBD software, SMART360 functions and Bynry-operated services. [Meter-data management](https://www.bynry.com/learn/what-is-meter-data-management) · [VEE](https://www.bynry.com/learn/what-is-vee-in-meter-data-management) · [Field service](https://www.bynry.com/features/work-orders-field-service-management) · [South Asian electric case](https://www.bynry.com/customer-stories/south-asian-electric-distribution-utility)

**Oracle Utilities.** Initial measurements go through validation, estimation and editing. A system may create review work, and authorized users can inspect a high/low read or request a re-read. Field activities carry status, service-point and device information to a field-work system. [Oracle VEE](https://docs.oracle.com/en/industries/energy-water/meter-data-management/25011/mdm-user-guides/Topics/D1_BG_About_VEE.html) · [High/low review](https://docs.oracle.com/en/industries/energy-water/customer-care-billing/24c/ccbcs-user-guides/Topics/C1_BP03MeterRead_Review_High_Low.html) · [Field activities](https://docs.oracle.com/en/industries/utilities/billing-cloud-service/264/bcs-user-guides/Topics/D1_AG_Understanding_Field_Activities.html)

**Itron and Landis+Gyr.** Itron’s training covers VEE queues, AMI concepts, import troubleshooting and billing-export exceptions. Landis+Gyr describes consolidating meter data, applying utility rules and preparing billing determinants. [Itron training](https://na.itron.com/w/itron-enterprise-edition-functional-basics-training) · [Landis+Gyr MDMS](https://www.landisgyr.com/nam/en/home/software/meter-data-management-system)

## 3. Roles and handoffs

| Function | Documented work | Utilix interpretation |
| --- | --- | --- |
| Operations or billing manager | Oversees billing operations, exceptions and staff. | Main role requested by Sandeep. Review queue and cycle readiness. |
| Meter-data operator or analyst | Reviews VEE exceptions and investigates reading history. | The first hands-on investigation, supported by rule-based or AI-assisted explanations. |
| AMI or device specialist | Monitors device and communications performance, including missing reads. | A specialist can be involved when evidence points to communications or device issues. |
| Dispatcher | Receives and assigns field activity. | Show a work order when the case requires field evidence. |
| Field technician | Visits a service point, checks equipment or reads a meter, and returns a result. | Present a simulated report for the office reviewer to inspect. |
| Rules or automation owner | Configures and tests validations and workflows. | A possible separate exercise. This person is not necessarily involved in every case. |

Job titles overlap and differ by utility. An actual electric-utility AMI technician description includes monitoring communications and investigating missing reads. Oracle describes an operator requesting a re-read, after which a field activity is dispatched. [Electric AMI technician](https://www.governmentjobs.com/careers/charlevoix/jobs/newprint/5361354) · [Oracle field orders](https://docs.oracle.com/en/industries/energy-water/customer-care-billing/23a/ccbcs-user-guides/Topics/C1_BP04FieldWork_How_Are_Field_Activities_Created_.html) · [Itron advanced VEE training](https://na.itron.com/in/w/utilityiq-quickstart-training-copy-)

## 4. A proposed first synthetic case

1. A residential account’s prior register is 8,100 and the incoming register is 8,844. The simulated cycle usage is 744 kWh against a 240 kWh historical average.
2. The configured high-use rule flags it. The learner sees the meter, account, period, history and reason for the flag.
3. The learner checks for seasonality, account changes, meter replacement and reading errors in the simulated evidence. The coach can offer a hint before the learner gives an action and reason.
4. If evidence remains insufficient, the person holds the account and requests a field re-read. A simulated report returns a verified register of 8,350, giving 250 kWh.
5. The reviewer compares original and verified data, records the reason and approves the correction. The audit record should preserve both values.
6. Show the estimated bill difference using an explicitly synthetic tariff. The account becomes eligible after review; whole-cycle release still follows Utilix’s pending-exception rule.
7. Add a second case with a genuine seasonal spike so the learner experiences another evidence-based outcome.

These are teaching values and proposed behaviors. They are not a real Bynry customer case.

## 5. Current combined prototype and gaps

The following comes from source inspection of local branch codex/combined-utilix at 7078e1a. Running state and later changes may differ.

| Expectation | Existing evidence | Work to validate or improve |
| --- | --- | --- |
| Synthetic cycle and exceptions | Generator, loading, queue and fault injection exist. | Explain the data at the point a beginner encounters it. |
| Why, impact, next step | Exception Detail displays these after learner review. | Connect each statement to evidence and label estimated impact. |
| Human decision and billing | Accept/edit/reject and a billing gate exist. | Verify the decision appears in the audit trail and downstream status. Separate account eligibility from whole-cycle release. |
| Field re-read | Held cases accept a confirmed reading and can be resolved. | The current flow updates the reading while resolving. Verify original-value preservation, field evidence and explicit correction approval. |
| Four knowledge areas | Knowledge page and teammate’s quick guides exist. | Link a case to the specific guide needed without revealing the assessment answer. |
| AI help | Local knowledge plus optional Gemini and Runware fallback exist. | Distinguish hosted responses and local fallback. Verify selected-case facts and useful coaching. |
| Before vs after | Same 40 readings and separate trainee/detector scores exist. | Show the familiarity caveat and validate the exercise end to end. |
| Fresher learning | Learner mode and seven structured scenarios exist. | Test whether a beginner can explain and execute an end-to-end case. |
| Shadowing | Rich multi-person shadowing was discussed and visualized. | Treat it as a proposed feature until implemented and checked. |

## 6. Learning design and evaluation

Bynry describes role-based, hands-on sandbox training. Itron publishes staged training for meter-data concepts, VEE queues and billing exports. These are evidence that practical sandbox training is relevant, not proof that our proposed interface has measured learning outcomes. [Bynry training](https://www.bynry.com/training-and-adoption) · [Itron training](https://na.itron.com/w/itron-enterprise-edition-functional-basics-training)

A suggested assessment rubric checks whether the learner identifies the issue, cites evidence, chooses an action and explains the billing consequence. Provide timely, specific feedback, then use a fresh comparable case to test transfer. The same 40 readings in both review rounds show the workflow, while prior exposure limits any inference about time saved. [U.S. Institute of Education Sciences practice guide](https://ies.ed.gov/ncee/wwc/Docs/PracticeGuide/wwc-using-tech-postsecondary.pdf) · [IES pre/post assessment guidance](https://ies.ed.gov/sites/default/files/migrated/rel/regions/central/pdf/REL_2015080.pdf)

## 7. Questions for a utility professional

1. Who owns a high-use exception at the target utility, and who can approve or disallow its use for billing?
2. What evidence is enough to accept a genuine spike, and when is a field re-read requested?
3. Which meter, reading, account, configuration and history fields does the reviewer see?
4. How are estimates approved, labelled and reconciled with later actual readings?
5. Does the utility hold one account, a whole cycle, or apply different controls by severity and configuration?
6. How does a field request reach dispatch, and what information returns to the office?
7. Which region, training tariff and assumptions should the synthetic examples use?
8. Would the case and its actions feel credible to a utility operator and teachable to a fresher?

These are validation questions. They are not conditions for using the existing prototype.

## 8. What is established and what remains a choice

- Sandeep explicitly asks for the meter-to-bill workflow, realistic synthetic data, AI-assisted explanation, human decisions, four knowledge areas, a before-and-after demonstration and fresher learning.
- Public documentation establishes that validation queues, field activities and billing handoffs exist. It does not establish Bynry’s private rules or a single universal organizational structure.
- The particular UI, avatar, animation, free-text assessment, 3D scene, and four-role sequence are design choices for the team to review.
- Bynry’s South Asian electricity case and Samoa water training case are different engagements. Their reported outcomes cannot be attributed to Utilix.
- The simulator’s tariff, thresholds and billing-gate policy are teaching assumptions. They should be shown as such and validated with an appropriate utility professional.
