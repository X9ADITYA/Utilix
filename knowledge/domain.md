# Meter-to-bill glossary

## Billing cycle
A billing cycle is the period of use covered by one bill.
Why it matters for the bill: the cycle sets which meter readings are compared and billed.

## Meter register
A meter register is the running number displayed by a meter.
Why it matters for the bill: the difference between two register readings gives the units used.

## Rollover
A rollover happens when a register reaches its maximum and starts again from zero.
Why it matters for the bill: the raw difference looks negative. Verify the meter register maximum and its previous and current readings. With a register that resets to zero, usage equals the maximum plus one, minus the previous reading, plus the current reading. Record the correction before billing.

## Zero usage
Zero usage means a reading arrived and equals the previous reading, so the units used are 0; it is not the same as a missing reading, and it can be genuine for a vacant property or point to a stuck meter or an estimated reading.
Why it matters for the bill: bill zero units as read only when a person confirms the reading is genuine; check unexplained zero use before billing.

## Field re-read
A field re-read is a new meter reading taken by a technician visiting the property.
Why it matters for the bill: the verified reading can replace an uncertain value before the account is billed.

## Hold bill
To hold a bill is to keep an account out of the billing run until its reading is verified.
Why it matters for the bill: it prevents an unresolved reading from creating an incorrect bill.

## Meter replacement
A meter replacement is the removal of one meter and installation of another.
Why it matters for the bill: the old final reading and new opening reading must be matched to avoid missing or duplicate use.

## Tariff slab
A tariff slab is a range of units charged at a set rate.
Why it matters for the bill: the rate can rise as more units are used.

## Estimated bill
An estimated bill uses typical or agreed usage when an actual reading is unavailable.
Why it matters for the bill: it keeps billing moving but must be clearly marked and checked later.

## Exception
An exception is a reading that needs a person to review it before billing.
Why it matters for the bill: acting on a wrong reading can delay or overstate a bill.

## MDMS
An MDMS is a system that collects and manages meter data.
Why it matters for the bill: missing or delayed data in this system can leave a billing cycle without a reading.

## CIS
A CIS is a customer information system that stores account and billing details.
Why it matters for the bill: readings must be matched to the correct account and tariff.

## Smart meter
A smart meter can send readings electronically.
Why it matters for the bill: communication problems may cause missing readings even when the meter is working.

## Consumption
Consumption is the units used between two meter readings.
Why it matters for the bill: it is the quantity used to calculate the energy charge.

## Average consumption
Average consumption is the typical use over a set of earlier billing cycles.
Why it matters for the bill: it helps spot unusual readings and supports a clearly marked estimate.

## AMI and AMR
Advanced Metering Infrastructure (AMI) connects smart meters to a utility's data systems and can support two-way communication. Automated Meter Reading (AMR) usually refers to one-way collection. If a reading is missing, check whether data was received before treating the account as having zero use. [U.S. Department of Energy](https://eere.energy.gov/energydataguide/step4.shtml)

## Head-end system and gateway
A head-end system receives reports from meters or their communication network and forwards readings and events to meter data management. Some deployments use gateways or collectors to relay readings from several meters. If many meters stop reporting together, check shared communication equipment. [Oracle Utilities MDM overview](https://docs.oracle.com/en/industries/utilities/rate-cloud/2610/rcs-user-guides/x1_c2moverivew_mdm_overview.html)

## VEE
VEE stands for validation, estimation, and editing. Validation checks received readings for problems. Estimation fills a gap using an approved method. Editing records a correction when evidence supports it. A review trail records what reached billing. [Oracle Utilities VEE](https://docs.oracle.com/en/industries/energy-water/meter-data-management/25011/mdm-user-guides/Topics/D1_BG_About_VEE.html)

## Interval data and cumulative readings
Interval data records use over successive time blocks and helps show when demand changed. A cumulative register records a running total. In Utilix, subtract the prior register reading from the new one to get cycle usage after verifying both came from the same meter and register. [U.S. Department of Energy](https://www.energy.gov/cmei/femp/energy-management-information-system-capabilities)

## Service point and account
The service point is the physical location where the utility delivers service and associates a meter. A customer account holds billing and tariff information. A meter can be replaced at the same service point while the customer account stays active. [Oracle Utilities overview](https://docs.oracle.com/en/industries/energy-water/meter-solution-cloud-service/2510/mscs-user-guides/Topics/D1_AG_Overview_181.html)

## Meter data management and customer information
The meter data management system (MDM or MDMS) maintains readings, validates use, and prepares usage for billing. The customer information system (CIS) maintains customer accounts and billing details. It uses validated usage and the account tariff to calculate the amount owed. [Oracle Utilities overview](https://docs.oracle.com/en/industries/energy-water/meter-solution-cloud-service/2510/mscs-user-guides/Topics/D1_AG_Overview_181.html)

## Missing reading versus zero usage
A missing reading means no usable value arrived for the cycle. Zero usage means the received and verified register reading is unchanged. Check communications or get a field re-read for a missing value. For a true zero, check whether the premises were inactive and whether the value matches the other evidence.

## Seasonal spike
Compare a spike with the same period last year and check for a change in operating hours or equipment. A similar seasonal pattern can explain a high reading. An unexplained increase needs verification before an operator releases it.

## Residential and commercial accounts
A utility can bill homes, businesses, and industrial sites. The tariff and operating pattern can differ by account. In Utilix, residential and commercial accounts and all displayed tariffs are synthetic.

## Distribution feeder and substation
A primary distribution feeder carries medium-voltage electricity from a distribution substation toward local distribution transformers. Those transformers lower the voltage for the circuits that serve homes and businesses. A feeder can affect a group of customers, while a billing exception refers to a particular reading or account. [U.S. Department of Energy](https://www.energy.gov/sites/prod/files/2015/12/f28/united-states-electricity-industry-primer.pdf#page=23)

## Voltage regulator
A voltage regulator helps keep voltage within the intended range as demand changes. A utility can use regulators at substations or along distribution feeders. For billing review, a voltage event can provide context, while the actual meter readings and their timestamps provide the evidence used to validate consumption. [U.S. Department of Energy](https://www.energy.gov/sites/prod/files/2015/12/f28/united-states-electricity-industry-primer.pdf#page=23)
