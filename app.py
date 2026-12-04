"""Utilix home page and interactive billing-cycle Control Room."""

import pandas as pd
import streamlit as st

from data.generate_data import generate
from engine.detect import detect_exceptions
from engine.knowledge import load_knowledge
from engine.simulation import inject_exception, list_clean_meters
from engine.ui import apply_theme_css, prioritise_exceptions, show_logo


st.set_page_config(page_title="Utilix", page_icon="⚡", layout="wide")
apply_theme_css()

for key, default in (
    ("cycle_loaded", False),
    ("readings", None),
    ("customers", None),
    ("meters", None),
    ("exceptions", pd.DataFrame()),
    ("decision_log", []),
    ("selected_exception_id", None),
    ("challenge_state", {}),
    ("learn_state", {}),
    ("learner_mode", False),
    ("chat_history", []),
    ("use_llm", False),
):
    if key not in st.session_state:
        st.session_state[key] = default

show_logo()
st.sidebar.caption("Rules flag readings, and people make billing decisions.")
if st.sidebar.button("Reset demo", width="stretch"):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

st.image("assets/utilix_logo.png", width=340)
st.title("Utilix")
st.subheader("Detect the Flaw, Transform the Flow.")
st.write(
    "Your shift starts as a utility billing cycle closes. Investigate a flagged reading, "
    "decide what to do, and release only validated data to billing."
)
cycle_period = st.selectbox("Billing cycle", ["2026-11"], index=0, disabled=True)

st.markdown(
    """
    <div class="workflow-stepper">
      <div>1 · Meter data received</div><div>2 · Anomalies detected<br><small>Manual today</small></div>
      <div>3 · Exceptions flagged<br><small>Manual today</small></div><div>4 · Operations team validates<br><small>Manual today</small></div>
      <div>5 · Billing runs</div>
    </div>
    """,
    unsafe_allow_html=True,
)

case_entry = st.container()

with st.expander("Simulation settings", expanded=False):
    accounts = st.slider("Number of synthetic accounts", 100, 1000, 500, step=100)
    seed = st.number_input("Seed", min_value=0, max_value=999999, value=42)
    missing_rate = st.slider("Missing readings (%)", 0.0, 15.0, 3.0, 0.5) / 100
    negative_rate = st.slider("Negative readings (%)", 0.0, 10.0, 1.0, 0.5) / 100
    spike_rate = st.slider("Abnormal spikes (%)", 0.0, 15.0, 2.0, 0.5) / 100
    generate_button = st.button("Generate new cycle", type="primary")
load_button = not st.session_state.cycle_loaded and st.button("Load cycle", type="primary")

def load_cycle(seed_value, account_count, rates):
    """Generate a synthetic billing cycle and store its detected exceptions."""
    with st.spinner("Generating synthetic readings and checking for exceptions..."):
        data = generate(
            seed=seed_value, n_accounts=account_count, current_period=cycle_period,
            rates=rates, write_csv=False,
        )
        detected = detect_exceptions(
            data["readings"], data["customers"], data["meters"],
            load_knowledge(), cycle_period,
        )
    st.session_state.cycle_loaded = True
    st.session_state.readings = data["readings"]
    st.session_state.customers = data["customers"]
    st.session_state.meters = data["meters"]
    st.session_state.exceptions = detected
    st.session_state.decision_log = []
    st.session_state.selected_exception_id = None
    st.session_state.pop("learner_replay_id", None)
    st.session_state.challenge_state = {}
    st.session_state.challenge_cycle = {
        "readings": data["readings"],
        "truth": data["truth"],
        "exceptions": detected,
    }
    # Lab practice is independent of the case IDs a new cycle generates.
    st.session_state.learn_state.pop("shadow_results", None)
    st.session_state.learn_state.pop("submitted_exceptions", None)
    st.toast(f"Cycle loaded: {len(data['customers'])} accounts and {len(detected)} exceptions.")


def open_case(use_current_case=False):
    """Enter the learner review at the current or highest-priority pending case."""
    exceptions = st.session_state.exceptions
    selected_id = st.session_state.selected_exception_id if use_current_case else None
    if selected_id not in set(exceptions["exception_id"]):
        pending = prioritise_exceptions(exceptions[exceptions["status"] == "Pending"])
        selected_id = pending.iloc[0]["exception_id"] if not pending.empty else None
    st.session_state.selected_exception_id = selected_id
    if selected_id is None:
        st.info("There are no pending cases in this cycle. Open the queue to review earlier decisions.")
        return
    st.session_state.learner_mode = True
    st.session_state["_learner_mode_target"] = True
    st.switch_page("pages/2_Exception_Detail.py")


if load_button:
    load_cycle(42, 500, None)
if generate_button:
    load_cycle(
        int(seed), int(accounts),
        {"missing": missing_rate, "negative": negative_rate, "spike": spike_rate},
    )

selected_id = st.session_state.selected_exception_id
if st.session_state.cycle_loaded and selected_id:
    case_column, restart_column = case_entry.columns([3, 2])
    if case_column.button("Resume case", type="primary"):
        open_case(use_current_case=True)
    with restart_column.popover("Restart case"):
        st.write("Answer this case again. Saved utility decisions and other training progress are kept.")
        if st.button("Restart case review"):
            learning = st.session_state.learn_state
            learning["submitted_exceptions"] = [
                value for value in learning.get("submitted_exceptions", []) if value != selected_id
            ]
            learning["shadow_results"] = [
                result for result in learning.get("shadow_results", [])
                if result["exception_id"] != selected_id
            ]
            st.session_state.learner_replay_id = selected_id
            open_case(use_current_case=True)
elif case_entry.button("Start case", type="primary"):
    if not st.session_state.cycle_loaded:
        load_cycle(42, 500, None)
    open_case()

with st.expander("Inject a live exception", expanded=False):
    if not st.session_state.cycle_loaded:
        st.info("Load a cycle before injecting a fault.")
    else:
        clean_meters = list_clean_meters(
            st.session_state.readings, st.session_state.exceptions
        )
        if not clean_meters:
            st.info("There are no clean meters available to select.")
        else:
            chosen_meter = st.selectbox("Clean meter", clean_meters)
            fault_label = st.selectbox(
                "Exception to inject",
                ["Missing reading", "Negative consumption", "Abnormal spike"],
            )
            fault_type = {
                "Missing reading": "MISSING_READING",
                "Negative consumption": "NEGATIVE_CONSUMPTION",
                "Abnormal spike": "ABNORMAL_SPIKE",
            }[fault_label]
            if st.button("Inject exception"):
                new_readings = inject_exception(
                    st.session_state.readings, st.session_state.meters,
                    st.session_state.customers, chosen_meter, fault_type, "2026-11",
                )
                refreshed = detect_exceptions(
                    new_readings, st.session_state.customers, st.session_state.meters,
                    load_knowledge(), "2026-11",
                )
                old = st.session_state.exceptions.set_index("meter_id")
                for index, exception in refreshed.iterrows():
                    if exception["meter_id"] in old.index:
                        previous = old.loc[exception["meter_id"]]
                        if isinstance(previous, pd.DataFrame):
                            previous = previous.iloc[0]
                        refreshed.loc[index, "exception_id"] = previous["exception_id"]
                        refreshed.loc[index, "status"] = previous["status"]
                existing_ids = set(st.session_state.exceptions["exception_id"])
                next_id = max(
                    [int(value.split("-")[1]) for value in existing_ids] or [0]
                ) + 1
                for index, exception in refreshed.iterrows():
                    if exception["meter_id"] == chosen_meter:
                        refreshed.loc[index, "exception_id"] = f"EX-{next_id:04d}"
                st.session_state.challenge_state.pop("billing_preview", None)
                st.session_state.readings = new_readings
                st.session_state.exceptions = refreshed
                injected_exception = refreshed.loc[
                    refreshed["meter_id"] == chosen_meter, "exception_id"
                ]
                st.session_state.selected_exception_id = (
                    injected_exception.iloc[0] if not injected_exception.empty else None
                )
                st.success(f"{fault_label} injected for {chosen_meter}.")

if st.session_state.cycle_loaded:
    exceptions = st.session_state.exceptions
    current = st.session_state.readings[
        st.session_state.readings["billing_period"] == "2026-11"
    ]
    available_readings = int(current["current_reading"].notna().sum())
    clean_count = len(current) - len(exceptions)
    columns = st.columns(4)
    columns[0].metric("Accounts in cycle", len(current))
    columns[1].metric("Readings received", available_readings)
    columns[2].metric("Clean readings", clean_count)
    columns[3].metric("Exceptions flagged", len(exceptions))
    if not exceptions.empty:
        counts = exceptions.groupby(["exception_type", "severity"]).size().rename("Count").reset_index()
        st.caption("Exceptions by type and severity")
        st.dataframe(counts, hide_index=True, width="stretch")
    with st.expander("Show first 15 raw readings"):
        st.dataframe(current.head(15), hide_index=True, width="stretch")
    if st.button("Start reviewing exceptions", type="primary"):
        st.switch_page("pages/1_Exception_Queue.py")
else:
    st.info("Load a synthetic billing cycle to begin. The default cycle contains 500 accounts and 30 planted exceptions.")

st.markdown(
    """
    <style>
    .workflow-stepper {display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:18px 0 24px}
    .workflow-stepper div {background:#EFEBFF;border:1px solid #D4CBFA;border-radius:12px;padding:14px;color:#171044;font-weight:650}
    .workflow-stepper small {color:#4A36C2;font-weight:500}
    </style>
    """,
    unsafe_allow_html=True,
)
