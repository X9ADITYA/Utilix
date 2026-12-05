# Utilix implementation status

This prototype implements the core meter-to-bill learning journey from the [52-point product plan](Utilix_Product_Todo.md). The React learning experience contains a shared fictional software screen for the guided module and an explorable sample; the existing Streamlit application remains available as the full operations workspace. It uses synthetic records, simulated rules and an optional hosted AI provider. It is not connected to a real utility.

## Available in the prototype

- **Explore and shadow:** A fictional Digital Operations Manager guides the learner through a large interactive software screen, an incoming alert and evidence. A different missing-reading assessment follows with a written-response option and robot feedback.
- **Simulation:** Validated synthetic customer, service-point, meter and reading data; rule-based exception detection; a searchable queue; case evidence; human decisions with reasons; a field work-order and separate review of returned evidence; a simulated billing gate.
- **Learning and knowledge:** Question-led, sourced utility lessons, a clickable process and handoff map, device and system explanations, decision guidance, seven practice scenarios, hints and transfer questions.
- **Assistance:** A violet robot coach, separate from the scripted human colleague, and local knowledge retrieval. Right-click or select marked case items to explain them and ask follow-up questions. Hosted AI prefers Runware when configured, with Gemini fallback; it can reword explanations or comment on written reasoning. Provider failures fall back or are disclosed. Human users retain control of operational decisions.
- **Billing:** Synthetic tariffs and bill comparisons, a gate that excludes held cases, labelled estimates and a later actual-reading comparison with a human review. No real invoice is issued or changed.
- **Progress and delivery:** Optional JSON download and restore of synthetic session state, excluding API credentials and chat history. Dependency pins, a Windows launcher and deployment instructions are included.

## Limits and work that needs outside validation

- This is a Streamlit training prototype, not a production utility system: there is no authentication, multi-user database, real utility integration or actual billing.
- An independent utility practitioner has not verified the scenarios, evidence, tariffs, handoffs or authority assumptions. They are teaching examples and should not be represented as Bynry's private processes.
- The robot changes between two expressions and has a gentle visual animation. It does not have full character animation, and the human illustration is static.
- Explain-this supports the labelled case hotspots; it does not intercept a right-click on every control or arbitrary area of the application.
- Hosted AI is optional and requires an independently configured provider and available quota. The prototype has not verified the user's credentials or provider availability.
- Save and restore is an explicit user-controlled file export; it is not automatic server-side account persistence.
- The React sample and the full Streamlit simulator use separate session state; actions in one do not change the other. The same React software component is reused visually in the guided lesson and explorative sample.
- The research checklist includes external validation and presentation decisions that software alone cannot complete. See the earlier [point-by-point audit](52_Point_Coverage.md) with its update note; the original checkboxes are a planning record, not a release certification.
