"""Prepare a consistent synthetic shadowing case in an operational cycle."""

def prepare_shadow_case(data, period):
    """Place the 8,100 → 8,844 teaching case on one otherwise-clean meter.

    Returns independent copies plus the chosen meter ID. Prior registers and
    usage are made consistent so the 240 kWh average is real evidence.
    """
    result = {name: frame.copy(deep=True) for name, frame in data.items()}
    truth = result["truth"]
    candidates = truth[(truth["billing_period"] == period) & (truth["true_exception"] == "NONE")]
    if candidates.empty:
        raise ValueError("The training cycle needs an unflagged meter for the shadow case.")
    meter_id = candidates.iloc[0]["meter_id"]
    readings = result["readings"]
    indices = readings.index[readings["meter_id"] == meter_id].tolist()
    indices.sort(key=lambda index: readings.loc[index, "billing_period"])
    current_index = next((index for index in indices if readings.loc[index, "billing_period"] == period), None)
    previous_indices = [index for index in indices if readings.loc[index, "billing_period"] < period]
    if current_index is None or len(previous_indices) != 12:
        raise ValueError("The shadow case requires a current reading and 12 historical periods.")
    previous_register = 8100 - 240 * len(previous_indices)
    for index in previous_indices:
        readings.loc[index, "previous_reading"] = previous_register
        readings.loc[index, "current_reading"] = previous_register + 240
        readings.loc[index, "units_consumed"] = 240
        previous_register += 240
    readings.loc[current_index, ["previous_reading", "current_reading", "units_consumed"]] = [8100, 8844, 744]
    for column, value in (("reading_source", "Smart meter"), ("reading_status", "Received")):
        if column in readings.columns:
            readings.loc[[*previous_indices, current_index], column] = value
    truth_index = candidates.index[0]
    truth.loc[truth_index, "true_exception"] = "ABNORMAL_SPIKE"
    truth.loc[truth_index, "true_subtype"] = "HIGH"
    return result, meter_id
