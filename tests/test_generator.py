import pandas as pd
import pytest

import data.generate_data as generator


def _is_missing(value):
    return pd.isna(value)


def _current_frame(data):
    current_period = data["truth"]["billing_period"].iloc[0]
    readings = data["readings"]
    current = readings[readings["billing_period"] == current_period].copy()
    labels = data["truth"].set_index("meter_id")
    current["true_exception"] = current["meter_id"].map(labels["true_exception"])
    current["true_subtype"] = current["meter_id"].map(labels["true_subtype"])
    return current, current_period


def _history_for_meter(readings, meter_id, current_period):
    periods = sorted(
        readings.loc[
            (readings["meter_id"] == meter_id)
            & (readings["billing_period"] < current_period),
            "billing_period",
        ].unique()
    )
    history = readings[
        (readings["meter_id"] == meter_id)
        & (readings["billing_period"].isin(periods))
    ].sort_values("billing_period")
    return history


def test_default_data_is_reproducible_complete_and_rule_clean(tmp_path, monkeypatch):
    monkeypatch.setattr(generator, "DATA_DIR", tmp_path)
    first = generator.generate()
    second = generator.generate()

    for name in ("customers", "meters", "readings", "truth"):
        pd.testing.assert_frame_equal(first[name], second[name])
        assert (tmp_path / f"{name}.csv").is_file()

    customers = first["customers"]
    meters = first["meters"]
    readings = first["readings"]
    truth = first["truth"]

    assert len(customers) == 500
    assert customers["customer_type"].value_counts().to_dict() == {
        "Residential": 400,
        "Commercial": 100,
    }
    assert customers["zone"].nunique() == 8
    assert len(meters) == 500
    assert meters["account_id"].is_unique
    assert meters["register_max"].eq(99999).all()
    assert len(readings) == 500 * 13
    assert readings.groupby("meter_id").size().eq(13).all()
    assert len(truth) == 500
    assert sorted(readings["billing_period"].unique()) == [
        f"{year:04d}-{month:02d}"
        for year, month in (
            [(2025, month) for month in range(11, 13)]
            + [(2026, month) for month in range(1, 12)]
        )
    ]

    exceptions = truth[truth["true_exception"] != "NONE"]
    assert exceptions["true_exception"].value_counts().to_dict() == {
        "MISSING_READING": 15,
        "ABNORMAL_SPIKE": 10,
        "NEGATIVE_CONSUMPTION": 5,
    }
    assert exceptions["true_subtype"].value_counts().to_dict() == {
        "SINGLE_MISSING": 12,
        "CONSECUTIVE_MISSING": 3,
        "HIGH": 6,
        "MEDIUM": 2,
        "SEASONAL_PATTERN_MATCH": 2,
        "POSSIBLE_ROLLOVER": 2,
        "POSSIBLE_METER_REPLACEMENT": 1,
        "READING_ERROR": 2,
    }

    current, current_period = _current_frame(first)
    truth_by_meter = truth.set_index("meter_id")
    by_meter = readings.sort_values(["meter_id", "billing_period"])
    for _, meter_readings in by_meter.groupby("meter_id", sort=False):
        meter_readings = meter_readings.reset_index(drop=True)
        for index in range(1, len(meter_readings)):
            previous_cycle_value = meter_readings.loc[index - 1, "current_reading"]
            cycle_previous_value = meter_readings.loc[index, "previous_reading"]
            if _is_missing(previous_cycle_value):
                current_meter = meter_readings.loc[index, "meter_id"]
                if (
                    meter_readings.loc[index, "billing_period"] == current_period
                    and truth_by_meter.loc[current_meter, "true_subtype"] == "CONSECUTIVE_MISSING"
                ):
                    assert cycle_previous_value == meter_readings.loc[index - 2, "current_reading"]
                else:
                    assert _is_missing(cycle_previous_value)
            else:
                assert cycle_previous_value == previous_cycle_value

        for _, reading in meter_readings.iterrows():
            if _is_missing(reading["current_reading"]) or _is_missing(
                reading["previous_reading"]
            ):
                assert _is_missing(reading["units_consumed"])
            else:
                assert reading["units_consumed"] == (
                    reading["current_reading"] - reading["previous_reading"]
                )

    current_install_count = meters["install_date"].str.startswith(current_period).sum()
    assert current_install_count == 1
    assert set(meters["install_date"].str[:7]).intersection(
        {current_period}
    ) == {current_period}

    rollover_rows = current[current["true_subtype"] == "POSSIBLE_ROLLOVER"]
    assert len(rollover_rows) == 2
    assert rollover_rows["previous_reading"].ge(99800).all()
    assert rollover_rows["current_reading"].lt(10000).all()
    assert current["previous_reading"].ge(99000).sum() == 3

    replacement_meter = meters[
        meters["install_date"].str.startswith(current_period)
    ].iloc[0]
    replacement_row = current[current["meter_id"] == replacement_meter["meter_id"]].iloc[0]
    assert replacement_row["true_subtype"] == "POSSIBLE_METER_REPLACEMENT"
    assert replacement_row["current_reading"] < replacement_row["previous_reading"]

    for _, label in truth.iterrows():
        reading = current[current["meter_id"] == label["meter_id"]].iloc[0]
        if label["true_exception"] == "MISSING_READING":
            assert _is_missing(reading["current_reading"])
            prior_period = f"{int(current_period[:4])}-{int(current_period[5:]) - 1:02d}"
            if label["true_subtype"] == "CONSECUTIVE_MISSING":
                previous = readings[
                    (readings["meter_id"] == label["meter_id"])
                    & (readings["billing_period"] == prior_period)
                ].iloc[0]
                assert _is_missing(previous["current_reading"])
                assert not _is_missing(reading["previous_reading"])
            else:
                previous = readings[
                    (readings["meter_id"] == label["meter_id"])
                    & (readings["billing_period"] == prior_period)
                ].iloc[0]
                assert not _is_missing(previous["current_reading"])
        elif label["true_exception"] == "NEGATIVE_CONSUMPTION":
            assert reading["current_reading"] < reading["previous_reading"]
            if label["true_subtype"] == "POSSIBLE_ROLLOVER":
                assert reading["previous_reading"] >= 0.9 * 99999
                assert reading["current_reading"] < 0.1 * 99999
            elif label["true_subtype"] == "READING_ERROR":
                assert reading["units_consumed"] < 0
                assert not meters.loc[
                    meters["meter_id"] == label["meter_id"], "install_date"
                ].iloc[0].startswith(current_period)
        elif label["true_exception"] == "ABNORMAL_SPIKE":
            assert reading["units_consumed"] > 0
        else:
            assert label["true_exception"] == "NONE"

    for _, reading in current.iterrows():
        if reading["true_exception"] != "NONE":
            continue
        assert not _is_missing(reading["current_reading"])
        assert reading["current_reading"] >= reading["previous_reading"]
        assert reading["units_consumed"] > 20

        history = _history_for_meter(readings, reading["meter_id"], current_period)
        history_units = history["units_consumed"].dropna().astype(float)
        average = history_units.mean()
        standard_deviation = history_units.std(ddof=1)
        spike_threshold = max(3 * average, average + 3 * standard_deviation)
        assert not (
            reading["units_consumed"] > spike_threshold
            and reading["units_consumed"] >= 100
        )

    for _, reading in current[current["true_exception"] == "ABNORMAL_SPIKE"].iterrows():
        history = _history_for_meter(readings, reading["meter_id"], current_period)
        history_units = history["units_consumed"].dropna().astype(float)
        average = history_units.mean()
        standard_deviation = history_units.std(ddof=1)
        assert reading["units_consumed"] > max(
            3 * average, average + 3 * standard_deviation
        )
        if reading["true_subtype"] == "HIGH":
            assert 4 <= reading["units_consumed"] / average <= 8
        elif reading["true_subtype"] == "MEDIUM":
            assert 3 <= reading["units_consumed"] / average <= 3.9
        else:
            last_year_period = f"{int(current_period[:4]) - 1:04d}-{current_period[5:]}"
            last_year_units = history.loc[
                history["billing_period"] == last_year_period, "units_consumed"
            ].iloc[0]
            assert reading["units_consumed"] <= 1.3 * last_year_units

    festival_rows = current[
        current["true_subtype"] == "SEASONAL_PATTERN_MATCH"
    ]
    assert len(festival_rows) == 2
    for _, row in festival_rows.iterrows():
        account = customers[
            customers["account_id"]
            == meters.loc[meters["meter_id"] == row["meter_id"], "account_id"].iloc[0]
        ].iloc[0]
        assert account["customer_type"] == "Commercial"
        assert row["billing_period"].endswith("-11")
        previous_november = f"{int(current_period[:4]) - 1:04d}-11"
        previous_row = readings[
            (readings["meter_id"] == row["meter_id"])
            & (readings["billing_period"] == previous_november)
        ].iloc[0]
        assert row["units_consumed"] == previous_row["units_consumed"]


def test_custom_rates_are_rounded_and_warn_above_twenty_percent(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(generator, "DATA_DIR", tmp_path)

    with pytest.warns(UserWarning, match="exceeds 20%"):
        data = generator.generate(
            n_accounts=100,
            rates={"missing": 0.12, "negative": 0.05, "spike": 0.05},
        )

    assert len(data["customers"]) == 100
    assert data["customers"]["customer_type"].value_counts().to_dict() == {
        "Residential": 80,
        "Commercial": 20,
    }
    assert data["truth"]["true_exception"].value_counts().to_dict() == {
        "NONE": 78,
        "MISSING_READING": 12,
        "NEGATIVE_CONSUMPTION": 5,
        "ABNORMAL_SPIKE": 5,
    }
    assert data["truth"]["true_subtype"].value_counts().to_dict() == {
        "SINGLE_MISSING": 10,
        "CONSECUTIVE_MISSING": 2,
        "POSSIBLE_ROLLOVER": 2,
        "POSSIBLE_METER_REPLACEMENT": 1,
        "READING_ERROR": 2,
        "HIGH": 3,
        "MEDIUM": 1,
        "SEASONAL_PATTERN_MATCH": 1,
    }
    assert len(data["readings"]) == 1300
    assert data["readings"].groupby("meter_id").size().eq(13).all()
    assert data["meters"]["install_date"].str.startswith("2026-11").sum() == 1
