"""Utilix home page and interactive billing-cycle Control Room."""

import pandas as pd
import streamlit as st
from base64 import b64encode
from pathlib import Path

from data.generate_data import generate
from engine.detect import detect_exceptions
from engine.knowledge import load_knowledge
from engine.simulation import inject_exception, list_clean_meters
from engine.scenario import prepare_shadow_case
from engine.persistence import BACKUP_KEYS, make_backup, read_backup
from engine.intake import validate_cycle
from engine.llm import configured_provider
from engine.ui import apply_theme_css, prioritise_exceptions, show_logo


st.set_page_config(page_title="Utilix", page_icon="⚡", layout="wide")
apply_theme_css()

for key, default in (
    ("cycle_loaded", False),
    ("readings", None),
    ("customers", None),
    ("meters", None),
    ("service_points", None),
    ("exceptions", pd.DataFrame()),
    ("decision_log", []),
    ("selected_exception_id", None),
    ("challenge_state", {}),
    ("learn_state", {}),
    ("learner_mode", False),
    ("chat_history", []),
    ("use_llm", bool(configured_provider())),
):
    if key not in st.session_state:
        st.session_state[key] = default

show_logo()
st.sidebar.caption("Rules flag readings, and people make billing decisions.")
if st.sidebar.button("Reset demo", width="stretch"):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

hero_main, hero_side = st.columns([2.35, 1], gap="medium")
hero_image = b64encode((Path(__file__).parent / "assets" / "utility_world.png").read_bytes()).decode("ascii")
with hero_main:
    st.markdown(
    '<div class="utilix-hero"><div class="utilix-hero-copy">'
    '<div class="utilix-eyebrow">WELCOME TO YOUR UTILITY LEARNING JOURNEY</div>'
    '<h1>Your first shift<br>starts here.</h1>'
    '<p>New to utilities? You’re in the right place. Meet your team, learn how '
    'electricity readings become bills, then practise a real work situation with guidance.</p>'
    '<div class="utilix-hero-tags"><span>NO EXPERIENCE NEEDED</span><span>LEARN BY DOING</span>'
    '<span>SAFE PRACTICE</span></div></div>'
    f'<img class="utility-world" src="data:image/png;base64,{hero_image}" '
    'alt="Illustration of a community connected to electricity infrastructure"></div>',
        unsafe_allow_html=True,
    )
    st.page_link("pages/0_Explore_Roles.py", label="Begin your first shift →", icon="▶️")
with hero_side:
    with st.container(border=True):
        st.markdown("### Your learning journey")
        shadow_step = st.session_state.get("role_shadow", {}).get("step", 0)
        journey = [
            ("Explore the role", shadow_step > 0),
            ("Practise a case", bool(st.session_state.learn_state.get("shadow_results"))),
            ("Record a decision", bool(st.session_state.decision_log)),
            ("Review the billing outcome", "billing_preview" in st.session_state.challenge_state),
        ]
        complete = sum(bool(done) for _, done in journey)
        st.progress(complete / len(journey), text=f"{complete} of {len(journey)} milestones")
        for label, done in journey:
            st.write(("✓  " if done else "○  ") + label)
        st.caption("These mark activities completed in this session; they are not a qualification or a mastery score.")
        st.page_link("pages/7_Ask_Utilix.py", label="Ask the learning coach →")

st.subheader("Your learning journey")
st.caption("Start with the introduction. We’ll explain each part before asking you to make a decision.")
explore_col, learn_col, practise_col = st.columns(3)
with explore_col:
    with st.container(border=True):
        st.markdown('<div class="start-icon">◎</div><div class="start-tag">YOUR ROLE</div>', unsafe_allow_html=True)
        st.markdown("### 1. Meet your team")
        st.write("Discover what a utility does, who you are in the story and why your work matters.")
        st.page_link("pages/0_Explore_Roles.py", label="Start the introduction →")
with learn_col:
    with st.container(border=True):
        st.markdown('<div class="start-icon">⌘</div><div class="start-tag">KNOWLEDGE HUB</div>', unsafe_allow_html=True)
        st.markdown("### 2. Learn as you go")
        st.write("Explore meters, readings and bills in plain language. Your coach can help.")
        st.page_link("pages/8_Knowledge.py", label="Open Knowledge Hub →")
with practise_col:
    with st.container(border=True):
        st.markdown('<div class="start-icon">▷</div><div class="start-tag">SIMULATOR</div>', unsafe_allow_html=True)
        st.markdown("### 3. Try the work")
        st.write("Follow a guided situation, inspect the evidence and see what your decisions change.")
        st.page_link("pages/0_Explore_Roles.py", label="See your first situation →")

st.markdown('<div class="section-kicker">THE BIG PICTURE</div>', unsafe_allow_html=True)
st.subheader("What happens in a utility?")
st.write("A utility supplies electricity to customers. A meter records how much electricity is used; the utility checks that information before using it to prepare a bill. If something looks unusual, a person investigates so the customer can be billed fairly.")
st.caption("You’ll learn this one step at a time. All people, readings and bills in the practice environment are fictional.")
cycle_period = "2026-11"

with st.expander("Save or resume your learning"):
    st.caption("Download a portable backup of your synthetic cycle and learning progress. It does not include API keys or chat history. Billing previews and running timers are recalculated.")
    try:
        st.download_button("Download progress", make_backup(st.session_state),
                           file_name="utilix-synthetic-progress.json", mime="application/json")
    except ValueError as error:
        st.warning(f"Progress could not be exported: {error}")
    backup_file = st.file_uploader("Restore a Utilix progress file", type=["json"], key="progress_upload")
    if backup_file is not None and st.button("Restore progress"):
        try:
            restored = read_backup(backup_file.getvalue())
            for key in BACKUP_KEYS:
                st.session_state.pop(key, None)
            for key, value in restored.items():
                st.session_state[key] = value
            st.session_state.pop("learner_replay_id", None)
            st.session_state.pop("_learner_mode_target", None)
            st.rerun()
        except ValueError as error:
            st.error(f"Could not restore progress: {error}")

st.markdown(
    """
    <div class="workflow-stepper">
      <div>1 · Reading received</div><div>2 · Checks run</div>
      <div>3 · Exception flagged</div><div>4 · You investigate</div>
      <div>5 · Billing outcome</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("Advanced: prepare a different practice dataset", expanded=False):
    accounts = st.slider("Number of synthetic accounts", 100, 1000, 500, step=100)
    seed = st.number_input("Seed", min_value=0, max_value=999999, value=42)
    missing_rate = st.slider("Missing readings (%)", 0.0, 15.0, 3.0, 0.5) / 100
    negative_rate = st.slider("Negative readings (%)", 0.0, 10.0, 1.0, 0.5) / 100
    spike_rate = st.slider("Abnormal spikes (%)", 0.0, 15.0, 2.0, 0.5) / 100
    generate_button = st.button("Generate new cycle", type="primary")
    load_button = not st.session_state.cycle_loaded and st.button("Load cycle", type="primary")

def load_cycle(seed_value, account_count, rates, shadow_case=False):
    """Generate a synthetic billing cycle and store its detected exceptions."""
    with st.spinner("Generating synthetic readings and checking for exceptions..."):
        data = generate(
            seed=seed_value, n_accounts=account_count, current_period=cycle_period,
            rates=rates, write_csv=False,
        )
        shadow_meter = None
        if shadow_case:
            data, shadow_meter = prepare_shadow_case(data, cycle_period)
        receipt = validate_cycle(data["customers"], data["meters"], data["readings"], cycle_period)
        detected = detect_exceptions(
            data["readings"], data["customers"], data["meters"],
            load_knowledge(), cycle_period,
        )
    st.session_state.cycle_loaded = True
    st.session_state.receipt_summary = receipt
    st.session_state.readings = data["readings"]
    st.session_state.customers = data["customers"]
    st.session_state.meters = data["meters"]
    st.session_state.service_points = data.get("service_points")
    st.session_state.exceptions = detected
    st.session_state.decision_log = []
    shadow_rows = detected[detected["meter_id"] == shadow_meter] if shadow_meter else pd.DataFrame()
    st.session_state.selected_exception_id = shadow_rows.iloc[0]["exception_id"] if not shadow_rows.empty else None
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


if st.session_state.pop("prepare_shadow_case", False):
    load_cycle(42, 500, None, shadow_case=True)
    if st.session_state.pop("shadow_to_console", False):
        st.session_state["sim_mission_id"] = "usage_spike"
        st.session_state["sim_mission_phase"] = "alert"
        st.session_state["learner_mode"] = True
        st.session_state["_learner_mode_target"] = True
        st.switch_page("pages/9_Simulator.py")
    else:
        open_case(use_current_case=True)
if load_button:
    load_cycle(42, 500, None)
if generate_button:
    load_cycle(
        int(seed), int(accounts),
        {"missing": missing_rate, "negative": negative_rate, "spike": spike_rate},
    )

with st.expander("Advanced: create a simulated issue", expanded=False):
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
    st.page_link("pages/9_Simulator.py", label="Continue your practice →")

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
