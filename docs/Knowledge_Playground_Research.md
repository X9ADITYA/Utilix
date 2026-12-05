# Mini utility playground research

This playground is an educational model, not a copy of a vendor product. It uses synthetic numbers, a flat illustrative tariff and simplified checks.

- The [U.S. Department of Energy AMI report](https://www.energy.gov/sites/default/files/2024-02/01-03-2019_doe-voe-leveraging-ami-networks-and-data-report_508_0.pdf) describes the connection between meters, communication networks, collection systems and meter data management. The playground makes a communication failure visible and keeps a missing reading distinct from zero.
- [Oracle initial measurement documentation](https://docs.oracle.com/en/industries/energy-water/rate-cloud/23a/rcs-user-guides/Topics/D1_BG_About_Initial_Measurement_Data.html) describes receiving measurements, validation and usage calculation. The playground applies the existing Utilix training rules; real checks and exceptions vary.
- [Bynry SMART360 meter data management](https://www.bynry.com/features/meter-data-management) describes validation, exception queues and audit history. The playground shows a reviewer, suggested next step and activity log, not Bynry's proprietary interface or rules.
- [Oracle functional overview](https://docs.oracle.com/en/industries/energy-water/market-settlements-management-cloud-service/24c/msmcs-user-guides/Topics/D1_AG_Overview.html) describes field-related activities. This fictional scenario models a re-read followed by human review; it does not connect to field crews.
- The [Institute of Education Sciences practice guide](https://ies.ed.gov/ncee/WWC/PracticeGuide/1/Published) recommends combining concrete representations and explanatory questions with worked examples and practice. This informs the hands-on controls and contextual coach, but does not prove learning gains for this prototype.

For a missing remote reading, this toy simulation allows a field re-read to report the current fictional register value. It does not infer the real-world cause of a missing reading or perform an actual visit. Expert validation and utility-specific policies remain necessary.
