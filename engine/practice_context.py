"""Evidence and fresh transfer exercises for the synthetic practice cases."""


CONTEXT = {
    "S1": ("This manually read meter has no received reading for the current cycle. The route log shows the reader could not access the premises; this does not establish whether other issues exist.",
           "A missing reading delays a reliable bill. A permitted estimate is still an estimate, not proof of zero use."),
    "S2": ("The smart meter has missed two consecutive scheduled uploads. Its communications status shows repeated connection failures.",
           "Repeated missing reads can delay bills and create additional follow-up work. A communication failure does not by itself prove a faulty meter."),
    "S3": ("The register has five digits, from 00000 through 99999, and no replacement is recorded. The preceding read was near the maximum.",
           "A direct subtraction would suggest negative use; accounting for the confirmed register capacity avoids an incorrect bill."),
    "S4": ("A meter-exchange record confirms that a new meter was installed during the period. The old final and new opening reads are available for review.",
           "Comparing values from different meters directly can understate or overstate use. The two meter segments need reconciliation."),
    "S5": ("The current register is slightly lower than the previous one. There is no documented meter change and this value is not near a known rollover boundary.",
           "Using the difference as consumption would create a negative charge. Verification prevents billing an unsupported reading."),
    "S6": ("The reading is in sequence, but account notes do not explain the increase. No independent re-read or other confirmation is yet available.",
           "An unverified high read could produce an unexpectedly high bill. Holding for verification can delay billing but protects the customer from an unsupported charge."),
    "S7": ("The first historical bar is the comparable month last year. A verified register read and account notes confirm the business is operating a seasonal installation.",
           "A justified increase may result in a higher bill. Replacing a valid reading with an average would underbill the customer."),
}

TRANSFER = {
    "MISSING_READING": {
        "title": "Fresh case · a missing smart-meter upload",
        "facts": "A meter with three recent missed uploads shows repeated connection failures. The current reading is absent; past consumption averaged 210 kWh.",
        "question": "What would you investigate first?",
        "choices": ["Check meter communications and arrange an appropriate follow-up", "Treat the missing reading as 0 kWh", "Bill 210 kWh as an actual reading"],
        "feedback": "Repeated upload failures support checking communications. Missing does not mean zero, and 210 kWh is an average, not a verified actual reading.",
    },
    "NEGATIVE_CONSUMPTION": {
        "title": "Fresh case · a different rollover",
        "facts": "A verified four-digit meter runs from 0000 to 9999. Its previous reading was 9,940 and its current reading is 120. No meter change is recorded.",
        "question": "What is the consumption if a single rollover is confirmed?",
        "choices": ["180 kWh", "120 kWh", "-9,820 kWh"],
        "feedback": "The rollover calculation is (10,000 − 9,940) + 120 = 180 kWh. Confirm the register capacity and history before applying it.",
    },
    "ABNORMAL_SPIKE": {
        "title": "Fresh case · a verified high reading",
        "facts": "An account normally uses 200 kWh. This month it used 600 kWh. A field re-read confirms the register and account notes show new equipment.",
        "question": "Which decision fits these facts?",
        "choices": ["Accept the verified reading and record the evidence", "Automatically change use to 200 kWh", "Conclude the customer committed theft"],
        "feedback": "The re-read and account notes support genuine higher use. Record the evidence; a spike alone does not establish theft.",
    },
}

