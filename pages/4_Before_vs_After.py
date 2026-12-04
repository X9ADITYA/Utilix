"""Measure a real manual-versus-assisted reading review."""

import time

import streamlit as st

from engine.challenge import build_challenge, score_challenge
from engine.explain import explain
from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, require_cycle_loaded, show_logo


st.set_page_config(page_title="Before vs After | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.title("Before vs After")
st.write("Can you spot the faulty readings? Compare what you actually find and how long each review takes.")
state = st.session_state.challenge_state
state.setdefault("seed", 7)
state.setdefault("manual_result", None)
state.setdefault("assisted_result", None)
state.setdefault("manual_started", None)
state.setdefault("assisted_started", None)

def new_sample(seed):
    """Build one deterministic challenge sample for a review mode."""
    return build_challenge(
        st.session_state.readings, st.session_state.exceptions,
        st.session_state.customers, seed=seed,
    )

manual_sample = state.get("manual_sample")
if manual_sample is None:
    manual_sample = new_sample(state["seed"])
    state["manual_sample"] = manual_sample
manual_tab, assisted_tab = st.tabs(["Manual review", "Assisted review"])
with manual_tab:
    st.caption("Review the readings without flags or averages.")
    if st.button("Start manual review"):
        state["manual_started"] = time.time()
        state["manual_result"] = None
    manual_view = manual_sample[
        ["meter_id", "customer_type", "previous_reading", "current_reading", "units_consumed"]
    ].copy()
    manual_view.insert(0, "Select", False)
    selected_rows = st.data_editor(
        manual_view,
        key=f"manual-challenge-{state['seed']}",
        column_config={
            "Select": st.column_config.CheckboxColumn(
                "Select", help="Tick readings you think are faulty."
            )
        },
        disabled=[
            "meter_id", "customer_type", "previous_reading",
            "current_reading", "units_consumed",
        ],
        hide_index=True,
        width="stretch",
    )
    if state["manual_started"] is not None and state["manual_result"] is None:
        st.caption("Timer running. Submit when you are ready.")
        if st.button("Submit manual review"):
            selected = selected_rows.loc[selected_rows["Select"], "meter_id"].tolist()
            result = score_challenge(selected, manual_sample)
            result["seconds"] = max(0.0, time.time() - state["manual_started"])
            state["manual_result"] = result
            state["manual_started"] = None
            st.rerun()
    if state["manual_result"] is not None:
        result = state["manual_result"]
        st.success(
            f"{result['found']} faults found · {result['false_alarms']} false alarms · "
            f"{result['missed']} missed · {result['seconds']:.1f} seconds"
        )

with assisted_tab:
    st.caption("Review a fresh sample with flags and plain-language reasons.")
    assisted_sample = state.get("assisted_sample")
    if assisted_sample is None:
        assisted_sample = new_sample(state["seed"] + 1)
        state["assisted_sample"] = assisted_sample
    if st.button("Start assisted review"):
        state["assisted_started"] = time.time()
        state["assisted_result"] = None
    assisted_view = assisted_sample.rename(columns={
        "is_faulty": "Flagged",
        "exception_type": "Reading type",
        "previous_reading": "Previous reading",
        "current_reading": "Current reading",
        "units_consumed": "Units used",
        "customer_type": "Customer type",
        "meter_id": "Meter",
    }).copy()
    assisted_view["Reading type"] = assisted_view["Reading type"].map({
        "MISSING_READING": "Missing reading",
        "NEGATIVE_CONSUMPTION": "Negative use",
        "ABNORMAL_SPIKE": "Unusually high use",
    }).fillna("No fault")
    st.dataframe(assisted_view, hide_index=True, width="stretch")
    if state["assisted_started"] is not None and state["assisted_result"] is None:
        st.caption("Timer running. Finish your review when ready.")
        knowledge = load_knowledge()
        for _, fault in assisted_sample[assisted_sample["is_faulty"]].iterrows():
            matching = st.session_state.exceptions[
                st.session_state.exceptions["meter_id"] == fault["meter_id"]
            ]
            if not matching.empty:
                details = explain(
                    matching.iloc[0], st.session_state.readings, knowledge
                )
                st.write(f"**{fault['meter_id']} — WHY:** {details['why']}")
                st.write(f"**NEXT STEP:** {details['next']}")
        if st.button("Done reviewing"):
            result = score_challenge(
                assisted_sample.loc[assisted_sample["is_faulty"], "meter_id"].tolist(),
                assisted_sample,
            )
            result["seconds"] = max(0.0, time.time() - state["assisted_started"])
            state["assisted_result"] = result
            state["assisted_started"] = None
            st.rerun()
    if state["assisted_result"] is not None:
        result = state["assisted_result"]
        st.success(
            f"{result['found']} faults found · {result['false_alarms']} false alarms · "
            f"{result['missed']} missed · {result['seconds']:.1f} seconds"
        )

st.markdown("### What changed?")
comparison = st.columns(2)
for column, label, key in (
    (comparison[0], "Manual", "manual_result"),
    (comparison[1], "Assisted", "assisted_result"),
):
    result = state[key]
    column.markdown(f"**{label}**")
    if result is None:
        column.info("Not tried yet")
    else:
        column.write(f"Time: {result['seconds']:.1f} seconds")
        column.write(f"Faults found: {result['found']}")
        column.write(f"False alarms: {result['false_alarms']}")
if st.button("Try again with a new sample"):
    state["seed"] += 1
    state["manual_sample"] = new_sample(state["seed"])
    state["assisted_sample"] = new_sample(state["seed"] + 1)
    state["manual_result"] = None
    state["assisted_result"] = None
    state["manual_started"] = None
    state["assisted_started"] = None
    st.rerun()
