# Utilix: current 52-point coverage

This maps the numbered points in [the research](Sandeep_Message_Research.md) to the current prototype. A working synthetic example does not establish that a utility's actual policy, data or job title is identical. External validation and optional hosted-provider verification are noted below.

| Point | Current implementation or remaining limitation |
|---|---|
| 1 | Owner guidance and public sources are recorded in the research; no endorsement is claimed. |
| 2 | The hub's interactive meter-to-bill map shows inputs, actors, outputs and handoffs. |
| 3 | Case review links evidence, human action and simulated customer or billing effects. |
| 4 | Explore Roles has a manager introduction, shadowing, transfer question and link to the same case in the simulator. |
| 5 | The case guide provides rule-grounded evidence and suggestions; the human decides. |
| 6 | The workflow is the main journey; additional roles join only when a case calls for them. |
| 7 | Synthetic cycle intake validates IDs, dates and links and shows received, missing and zero-use counts separately. |
| 8 | Missing, negative and high readings are flagged by configurable rules; a spike is not proof of wrongdoing. |
| 9 | The queue filters and searches by meter or account, displays status and impact, and opens a case. |
| 10 | Human decisions have a reason, actor and audit event; a field result requires separate approval. |
| 11 | The training billing gate blocks pending cases and excludes held/escalated accounts. |
| 12 | Manual and assisted rounds use the same sample; familiarity is disclosed. |
| 13 | Rule flags and learner selections are scored separately; recommendations do not automatically decide the case. |
| 14 | The learner loads a synthetic cycle, investigates, acts, checks billing, and can ask a contextual coach. |
| 15 | Synthetic accounts, service points, meters, readings, exceptions, work orders and billing previews are represented; user-controlled backup is available. |
| 16 | A prepared default cycle or generated cycle is validated before detection. The app does not offer arbitrary CSV ingestion. |
| 17 | Missing, negative and spike cases are distinct; a separate downstream billing-exception lifecycle is not modelled. |
| 18 | Case history, register values, average and the computed configured high-use threshold are shown. |
| 19 | Case guidance offers actions and notes that the cause is unconfirmed. Evidence is synthetic. |
| 20 | A learner can accept, change or reject a rule recommendation and record a reason; practice feedback precedes the separate operational decision. |
| 21 | Case details show why, possible impact, next step and synthetic tariff comparison. |
| 22 | The hub explains CIS, MDMS and VEE, with links to public utility-software material. |
| 23 | The hub maps meter, communications, MDMS, CIS and field-work functions; the working scenario focuses on meter-to-bill. |
| 24 | Research and hub cite public sources and label fictional policy assumptions. |
| 25 | The Knowledge Hub is searchable; a case links to its relevant topic and contextual coach. |
| 26 | The glossary and contextual help explain common meter, account and billing terms. |
| 27 | The process map describes stages and handoffs, with a field-work example. |
| 28 | The knowledge repository provides a data dictionary and synthetic field examples. |
| 29 | Decision guides cover exceptions, evidence and possible actions; real approval rights require validation. |
| 30 | Synthetic customer, account and service-point records are linked to meters and tariffs. |
| 31 | Case details show meter type, installation and service-point relationship. |
| 32 | Reading date, source and status are shown; original values and field results are retained in the session/audit. |
| 33 | Usage and historical average appear in the case; rollover and replacement have dedicated explanations and scenarios. |
| 34 | Practice includes missing, negative, rollover, replacement, unexplained high and genuine seasonal-use examples. |
| 35 | The billing preview labels estimates; later actual evidence can be reviewed against an estimate without changing a real invoice. |
| 36 | Customer records, tariffs and scenarios are synthetic. |
| 37 | Synthetic data includes history, customer types and variations. Its realism still needs an industry review. |
| 38 | Beginners practise reading calculations, exceptions and consequences with hints and written reflection. |
| 39 | Automated tests compare rule output with planted synthetic labels; this is not production accuracy evidence. |
| 40 | A simulated operator can investigate, record decisions, arrange follow-up and see billing status. An industry review remains outstanding. |
| 41 | Rule recommendations, human actions, reasons and actors are separate in the case and log. |
| 42 | Seven data-driven practice cases reuse a question/feedback structure with transfer questions. |
| 43 | Manual and assisted reviews share 40 readings and separately report detector and learner results. |
| 44 | Learning cases connect technical readings to potential customer and business consequences. |
| 45 | The hub, inline explanations and hints support learners who are new to utilities. |
| 46 | Synthetic tariff comparisons and estimated-versus-actual examples explain bill effects; they are not invoices. |
| 47 | Projected amounts and their assumptions are shown as illustrative, not confirmed loss. |
| 48 | A work order can be requested, dispatched, returned, rejected or approved; a field visit is not mandatory for every case. |
| 49 | The React module uses the same interactive software component as the explorable sample: Asha guides the learner through a displayed alert, actual clicks, evidence and a fictional outcome. A different missing-reading assessment follows. Characters have static poses with simple transitions, not full character animation. |
| 50 | Learners can write explanations, receive deterministic feedback and optionally request hosted robot coaching. Selectable case items provide explanations and contextual follow-up questions. |
| 51 | The core workflow has automated checks and a local deployment path; independent utility review is still required. |
| 52 | Research records assumptions and questions for the owner; no partnership or approval is implied. |

## Before relying on or publicly presenting the prototype

- Ask a utility professional to validate the scenario, permissions, data assumptions and billing policy.
- Configure and test a rotated Runware credential in the deployment environment if hosted AI is required; local knowledge remains available without a key.
- The app is a synthetic training prototype without production authentication or a shared multi-user database. Session backup is a user-controlled download, not automatic account storage.
- The explorable React sample and the full Streamlit operations workspace use separate state. The right-click coach explains supported controls, not every area on every page.
