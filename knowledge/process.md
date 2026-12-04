# Meter-to-bill process

## 1. Meter data received
Readings arrive from smart meters or field visits and are matched to accounts. Meter data or billing operations staff handle receipt. Matching and missing-data checks are often manual today.

## 2. Anomalies detected
Readings are compared with earlier use and meter limits. A data or operations analyst checks unusual patterns. Rule setup and first review are often manual today.

## 3. Exceptions flagged
Missing, negative, and unusually high readings are placed in a review queue. The operations team prioritises them by risk. Assigning and explaining each case is often manual today.

## 4. Operations team validates
A reviewer checks history, meter changes, and field information, then accepts, edits, or rejects a recommendation. Operations staff make the decision. Follow-up and decision recording are often manual today.

## 5. Billing runs
Validated readings are sent to billing; held or unresolved cases stay out. Billing operations release the cycle. Final checks and reconciliation are often manual today.

## Next workflows
Service requests and field operations could be connected later so a re-read request and its confirmed reading are tracked together. They are outside this simulator.

## First checks for a flagged reading
Confirm the meter ID, account, billing period, and reading date. Compare the prior and current register values and the same season in the usage history. Check for a communication failure, rollover, or meter replacement if the data points that way. Request a field re-read when the available evidence cannot explain the reading.

## Field re-read and work order
The operations reviewer records why a field re-read is needed and keeps the affected bill on hold. The technician confirms the meter identity, reading, and date. The reviewer compares the field result with the original record, records a correction if supported, and decides when to release the bill.

## Billing gate and human decision
Utilix keeps release blocked while any exception is pending. Held and escalated cases stay out of the billing run. An operator reviews the explanation, decides whether to accept, edit, or reject the recommendation, and records the outcome. Rules and optional AI wording help the reviewer understand the case.

## Utilix prototype walkthrough
Utilix is a training simulator for utility meter-to-bill work. Start case loads a synthetic billing cycle and opens a flagged reading for review. Learner mode lets you make your own judgment before seeing the recommendation. Before vs After uses the same readings in both rounds and reports trainee selections separately from detector flags.
