"""Mission alerts must correspond to detected cases in the same data."""
import pytest

from engine.missions import MISSIONS, prepare_mission


@pytest.mark.parametrize("mission", MISSIONS, ids=lambda item: item["id"])
def test_mission_creates_a_real_pending_exception_in_its_cycle(mission):
    data, detected, selected_id = prepare_mission(mission["id"])
    case = detected.loc[detected["exception_id"] == selected_id].iloc[0]
    assert case["exception_type"] == mission["exception_type"]
    assert case["status"] == "Pending"
    reading = data["readings"].loc[
        (data["readings"]["meter_id"] == case["meter_id"])
        & (data["readings"]["billing_period"] == case["billing_period"])
    ]
    assert len(reading) == 1
    assert case["account_id"] in set(data["customers"]["account_id"])
    if mission["id"] == "usage_spike":
        row = reading.iloc[0]
        assert (row["previous_reading"], row["current_reading"], row["units_consumed"]) == (8100, 8844, 744)
        assert case["avg_units"] == 240


def test_mission_is_repeatable_and_unknown_ids_fail():
    first = prepare_mission("missing_reading")
    second = prepare_mission("missing_reading")
    assert first[2] == second[2]
    assert first[1].loc[first[1].exception_id == first[2], "meter_id"].iloc[0] == second[1].loc[second[1].exception_id == second[2], "meter_id"].iloc[0]
    with pytest.raises(ValueError, match="Unknown simulator mission"):
        prepare_mission("unknown")
