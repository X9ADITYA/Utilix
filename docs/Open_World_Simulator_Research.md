# Utilix: research for an explorable utility simulator

Research date: 5 December 2026. This is a product recommendation, not a claim that Utilix reproduces SMART360 or any utility's private configuration. Public vendor examples describe products and reported projects; synthetic training rules require industry validation. Owner-message interpretation is grounded in `Sandeep_Message_Research.md`.

## What the owner prioritized

The primary learner is the Digital Operations Manager working through a meter-to-bill exception with analyst support. The owner asks for a usable synthetic environment, data validation, an exception queue, explainable recommendations, human decisions and the billing consequence. The other role descriptions from the team are useful extensions, not proof the owner mandated four independent jobs or that a specific utility divides duties that way.

## What public software tells us

- [Bynry's electric distribution case](https://www.bynry.com/customer-stories/south-asian-electric-distribution-utility) describes meter reading, billing automation and commercial operations with MRBD and SMART360 functions. This is a useful meter-to-bill example; Bynry explicitly distinguishes the engagement from a SMART360 Next deployment.
- [Bynry's municipal implementation](https://www.bynry.com/customer-stories/iowa-municipal-utility-selects-smart360) lists billing, meter management, work orders, assets, customer portal, reporting and communication hub; it describes a small team covering multiple functions. It is a multi-service, mid-implementation example, not a reason to present unmeasured outcomes as achieved.
- [Bynry's Island Water case](https://www.bynry.com/customer-stories/island-water-authority) reports role- and module-based practice in sandbox environments. This supports training through linked workflows, though the published case does not disclose the sandbox's interface or assessment mechanics.
- [Oracle Customer to Meter](https://docs.oracle.com/en/industries/energy-water/advanced-meter/242000/c2m-user-guides/Topics/X1_C2MOverivew_Overview.html) separates customer service, billing, meter data, pre-billing calculations and field work orchestration, linked by shared transactions. [Oracle field activity documentation](https://docs.oracle.com/en/industries/utilities/billing-cloud-service/264/bcs-user-guides/Topics/D1_AG_Understanding_Field_Activities.html) describes requests going to field work systems for crew assignment. This supports modelling handoffs rather than implying a single manager performs every field task.

## Proposed open-world simulator

One fictional electricity utility, with persistent connected records, provides an explorable workday. It is a software sandbox, not necessarily a walkable 3D game. A dashboard, queue, account, meter, work order and bill all refer to the same records. The learner can explore without starting a mission; an optional mission injects an event into the same world and provides goals without forcing a linear route. Every simulated action has visible status, an event log and a reset; no real services, payments or messages are affected.

### One case seen from several perspectives

1. A missing or high usage reading arrives; validation creates a review item. The operations manager opens an account, inspects evidence, holds or resolves it and records why.
2. An analyst view compares historical data, displays the precise rule and possible impact, and offers explanations or recommendations, never a diagnosis or automatic approval. A recommendation is visible to the manager and can be accepted, rejected or deferred.
3. When the evidence warrants it, a field work order is created and appears in an infrastructure/field queue. The specialist assigns and records a simulated result; the manager reviews it. The role and permissions are illustrative, not asserted to be universal.
4. Billing shows eligibility and simulated consequences under a stated training policy. Customer-service staff can see the issue and explain a delay. An automation view can test an explicit condition/action and display execution history and failures; it must not silently alter policy or submit real messages.

Show relationships: customer -> account -> service point -> meter -> reading -> exception -> evidence -> decision -> work order if needed -> billing readiness -> simulated bill. Use a clock/event timeline so the learner can see what changed, why, who acted and which view received the handoff. Example outcomes should include an accurate high reading, a missing read, and an unverified change; flagging alone never proves theft.

### Learning design

Keep Asha's guided module and the exploratory workspace connected to the same case model. Guided mode highlights actual controls, lets learners explain decisions and compare alternatives, and discusses evidence and consequences. Free mode offers searches, filters, queues and connected records without a forced mission. The movable robot explains selected objects and the current screen; it must accurately distinguish rule output, hosted AI and local guidance. Provide explicit role switch labels, training permissions, fictional data, assumptions and a reset. Do not promise real-time collaboration unless built.

## Current prototype versus the proposal

- The React sample contains an explorable, small fictional dashboard for two situations, contextual explanations and a guided module. It is not a shared connected utility world and its state is separate from Streamlit.
- The Streamlit operations console creates a synthetic cycle for three missions; in a live check, starting high usage generated a queue alert and opened an investigation screen. The existing application also includes decisions, field-work and billing-gate code. This check does not independently prove every branch or role works end to end.
- It is primarily a meter-to-bill learning console today, not complete analyst, infrastructure, customer service and automation workspaces. Those capabilities need design, implementation and verification, not merely role labels.
- Streamlit and React currently do not share a runtime model or persistence. The coach bridge and Streamlit sessions are local development components; public deployment requires a proper hosted backend, secure authentication and server-side secrets.

## Technology recommendation

Use React for the main immersive software and guided experience, and retain the existing Python rules and workflow logic behind an API. This is a design judgment: React better supports the requested fine-grained drag interactions, context menus, animated characters and persistent multi-pane interface. Streamlit remains valuable for the existing operations console, team prototypes, analysis and an optional embedded tool.

[Streamlit's execution-flow documentation](https://docs.streamlit.io/develop/api-reference/execution-flow) says scripts rerun on interaction by default; forms, fragments and custom components can change the scope or extend the interface. [Session State documentation](https://docs.streamlit.io/develop/concepts/architecture/session-state) says state is scoped to a session and persists across multipage reruns. Thus Streamlit is capable of functional dashboards, and the current application demonstrates that; the recommendation reflects the specific immersive UX and shared state requested, not a claim that Streamlit cannot implement it.

## Suggested build sequence

1. Define and test a shared fictional-world data model, event log and isolated learner session, with reset and synthetic fixture versioning.
2. Expose existing detection, decisions, field orders and billing readiness as backend operations; enforce training policy server-side, not in React alone.
3. Build manager queue, account, meter, exception and billing views against that shared state. Deliver one end-to-end case with branching consequences first.
4. Add analyst recommendations and field-work handoffs using the same records, then explore customer-service and automation perspectives only with explicit scope and permission assumptions.
5. Let guided Asha modules and free exploration use the same underlying case, provide contextual robot help, and verify errors, keyboard use, small screens and recovery.
6. Validate representative workflows with a utility professional. Add authentication, persistence, safe deployment configuration and hosted AI verification before describing the product as ready to ship.
