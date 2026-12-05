"""Compare manual and assisted review of the same synthetic readings."""

import time

import streamlit as st

from engine.challenge import build_challenge, detector_flags, score_challenge
from engine.explain import explain
from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, require_cycle_loaded, show_logo


st.set_page_config(page_title="Before vs After | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.title("Manual or assisted: try both")
st.write("Review the same 40 synthetic readings twice and mark those that need investigation.")
st.caption("Rules flag unusual readings; a flag does not prove a meter is faulty. Your selections and system flags are scored separately against the sample's planted labels.")
st.info("The second review uses the same readings, so familiarity can affect time and accuracy. This is a learning exercise, not proof of productivity gains.")
state = st.session_state.challenge_state
state.setdefault("seed", 7)
cycle = st.session_state.get("challenge_cycle")
if cycle is None:
    st.info("Generate a new cycle to start the comparison.")
    st.page_link("app.py", label="Go to case setup")
    st.stop()
readings = cycle["readings"]
exceptions = cycle["exceptions"]
customers = st.session_state.customers
base_columns = ["meter_id", "customer_type", "previous_reading", "current_reading", "units_consumed"]
column_labels = {
    "meter_id": "Meter",
    "customer_type": "Customer type",
    "previous_reading": "Previous reading",
    "current_reading": "Current reading",
    "units_consumed": "Units used",
}
type_labels = {
    "MISSING_READING": "Missing reading",
    "NEGATIVE_CONSUMPTION": "Negative use",
    "ABNORMAL_SPIKE": "Unusually high use",
}


def show_review(mode, sample):
    """Run one timed review and score the actual rows selected by the trainee."""
    started_key = f"{mode}_started"
    result_key = f"{mode}_result"
    assisted = mode == "assisted"
    if assisted and state.get("manual_result") is None:
        st.info("Finish the manual review first to unlock the assisted review.")
        return

    result = state.get(result_key)
    if result is not None:
        st.success(
            f"{result['found']} planted exceptions found · {result['false_alarms']} false alarms · "
            f"{result['missed']} missed · {result['seconds']:.1f} seconds"
        )
        return

    if state.get(started_key) is None:
        if st.button(f"Start {mode} review"):
            state[started_key] = time.monotonic()
            st.rerun()
        return

    view = sample[base_columns].rename(columns=column_labels).copy()
    if assisted:
        flags = detector_flags(sample, exceptions)
        view["Flagged"] = view["Meter"].isin(flags)
        view["Reading type"] = view["Meter"].map(flags).map(type_labels).fillna("Not flagged")
        knowledge = load_knowledge()
        with st.expander("Why the detector flagged these readings"):
            for _, fault in exceptions[exceptions["meter_id"].isin(flags)].iterrows():
                details = explain(fault, readings, knowledge)
                st.write(f"**{fault['meter_id']}** · {details['why']}")
                st.write(f"**Next step:** {details['next']}")

    view.insert(0, "Select", False)
    st.caption("Timer running. Select readings you think need investigation, then submit.")
    with st.form(f"{mode}-review-{state['seed']}"):
        responses = st.data_editor(
            view,
            key=f"{mode}-responses-{state['seed']}",
            column_config={"Select": st.column_config.CheckboxColumn("Select")},
            disabled=view.columns[1:].tolist(),
            hide_index=True,
            width="stretch",
        )
        submitted = st.form_submit_button(
            "Done reviewing" if assisted else "Submit manual review", type="primary"
        )
    if submitted:
        result = score_challenge(responses.loc[responses["Select"], "Meter"].tolist(), sample)
        result["seconds"] = max(0.0, time.monotonic() - state[started_key])
        state[result_key] = result
        state.pop(started_key)
        st.rerun()


try:
    if "sample" not in state:
        state["sample"] = build_challenge(readings, cycle["truth"], customers, seed=state["seed"])
    sample = state["sample"]
except ValueError as error:
    st.info(f"This cycle cannot supply a practice sample. {error}")
    st.page_link("app.py", label="Go to case setup")
    st.stop()

manual_tab, assisted_tab = st.tabs(["Manual review", "Assisted review"])
with manual_tab:
    st.caption("Review the readings without flags or explanations.")
    show_review("manual", sample)
with assisted_tab:
    st.caption("Review the same readings with flags and plain-language reasons.")
    show_review("assisted", sample)

st.markdown("### What changed?")
for column, mode in zip(st.columns(2), ("manual", "assisted")):
    result = state.get(f"{mode}_result")
    column.markdown(f"**{mode.title()}**")
    if result is None:
        column.info("Not tried yet")
    else:
        column.write(f"Time: {result['seconds']:.1f} seconds")
        column.write(f"Planted exceptions found: {result['found']}")
        column.write(f"False alarms: {result['false_alarms']}")
        column.write(f"Missed: {result['missed']}")
if state.get("assisted_result") is not None:
    detector = score_challenge(detector_flags(sample, exceptions), sample)
    st.markdown("**Rule-based detector on this sample**")
    st.write(
        f"{detector['found']} planted exceptions detected · {detector['false_alarms']} false flags · "
        f"{detector['missed']} missed"
    )
    st.caption("The trainee reviewed these readings once before seeing assistance.")

if st.button("Try again with a new sample"):
    state["seed"] += 1
    for key in ("sample", "manual_result", "assisted_result", "manual_started", "assisted_started"):
        state.pop(key, None)
    st.rerun()
