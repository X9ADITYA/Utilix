# Decision template placeholders

The explanation engine fills these placeholders from the selected exception,
its reading history, meter details, and the technical rules. Numeric readings
and usage values are formatted with thousands separators; `ratio` is formatted
to one decimal place, and `impact_inr` is shown as a rupee amount.

| Placeholder | Value used |
|---|---|
| `{meter_id}` | Meter identifier from the exception record. |
| `{billing_period}` | Billing period of the exception, in `YYYY-MM` format. |
| `{consecutive_text}` | “It was also missing last cycle.” when at least two consecutive cycles are missing; otherwise an empty string. |
| `{impact_inr}` | Estimated billing impact in rupees from the exception record. |
| `{previous_reading}` | Previous meter register value for the exception. |
| `{current_reading}` | Current meter register value for the exception. |
| `{register_max}` | Maximum value of the meter register from the technical rules. |
| `{corrected_units}` | Calculated units after correcting a meter-register rollover. |
| `{avg_units}` | Average units consumed over the prior 12 cycles. |
| `{install_date}` | Meter installation date from meter details. |
| `{units_consumed}` | Units used in the current cycle, calculated from its readings. |
| `{ratio}` | Current units divided by average units, rounded to one decimal place. |
| `{units_last_year}` | Units recorded for the same billing month in the previous year. |

