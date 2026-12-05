"""A fictional utility operations console driven by real simulated data."""

import pandas as pd
import streamlit as st

from engine.missions import MISSIONS, prepare_mission
from engine.ui import apply_theme_css, show_coach, show_logo


st.set_page_config(page_title="Operations Console | Utilix", page_icon="⚡", layout="wide")
apply_theme_css()
show_logo()

st.markdown("""
<style>
.console-top {border:1px solid #ddd7f7;background:linear-gradient(110deg,#f0edff,#fff);
border-radius:18px;padding:21px 24px;margin-bottom:14px}
.console-overline{font-size:.72rem;letter-spacing:.1em;font-weight:800;color:#6041c3}
.console-top h1{font-size:2rem;margin:.35rem 0}.console-top p{margin:0;color:#5c557a}
.console-strip{display:flex;flex-wrap:wrap;gap:9px;margin:12px 0 18px}
.console-strip span{padding:8px 12px;border-radius:10px;background:#f1edff;color:#40318b;font-size:.82rem;font-weight:650}
.alert-card{border:1px solid #e0d8f8;border-left:5px solid #6b43d7;border-radius:14px;
background:#fff;padding:18px;margin:.5rem 0 1rem;box-shadow:0 6px 18px #3b21800a}
.alert-tag{color:#6542c6;font-weight:800;font-size:.7rem;letter-spacing:.08em}
.alert-card h3{margin:.4rem 0;color:#171044}.alert-card p{margin:.25rem 0;color:#554d75}
.event-flow{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:.75rem 0 1rem}
.event-flow div{background:#f4f1ff;border-radius:10px;padding:11px;font-size:.78rem;color:#514282;font-weight:650}
.event-flow .active{background:#e4dbff;color:#30168d;border:1px solid #c8b8fb}
@media(max-width:760px){.event-flow{grid-template-columns:repeat(2,1fr)}}
</style>
<div class="console-top"><div class="console-overline">UTILIX · SIMULATED UTILITY SOFTWARE</div>
<h1>Operations console</h1><p>Your workspace for receiving readings, reviewing alerts and checking billing readiness.</p></div>
<div class="console-strip"><span>● Training environment</span><span>Electricity operations</span><span>You decide what happens next</span></div>
""", unsafe_allow_html=True)
st.caption("This is a fictional training utility. All accounts, readings, rules and actions are simulated.")


def start_mission(mission):
    """Create a new synthetic cycle and stop at its detected alert."""
    with st.spinner("Preparing the utility's simulated readings and running checks…"):
        data, detected, selected_id = prepare_mission(mission["id"])
    st.session_state.cycle_loaded = True
    for key in ("readings", "customers", "meters", "service_points"):
        st.session_state[key] = data.get(key)
    st.session_state.exceptions = detected
    st.session_state.decision_log = []
    st.session_state.selected_exception_id = selected_id
    st.session_state.challenge_state = {}
    st.session_state.challenge_cycle = {"readings": data["readings"], "truth": data["truth"], "exceptions": detected}
    st.session_state.learn_state.pop("shadow_results", None)
    st.session_state.learn_state.pop("submitted_exceptions", None)
    st.session_state.pop("learner_replay_id", None)
    st.session_state.sim_mission_id = mission["id"]
    st.session_state.sim_mission_phase = "alert"
    st.rerun()


cycle_loaded = st.session_state.cycle_loaded
mission_id = st.session_state.get("sim_mission_id")
phase = st.session_state.get("sim_mission_phase")
active_mission = next((mission for mission in MISSIONS if mission["id"] == mission_id), None)
selected_id = st.session_state.get("selected_exception_id")
selected = None
if cycle_loaded and selected_id:
    matching = st.session_state.exceptions[st.session_state.exceptions["exception_id"] == selected_id]
    if not matching.empty:
        selected = matching.iloc[0]

main, side = st.columns([2.3, 1], gap="medium")
with main:
    st.markdown("### Your operations overview")
    if cycle_loaded:
        frame = st.session_state.exceptions
        status_counts = frame["status"].value_counts()
        columns = st.columns(3)
        columns[0].metric("Readings in this cycle", len(st.session_state.customers))
        columns[1].metric("Awaiting review", int(status_counts.get("Pending", 0)))
        columns[2].metric("Held for follow-up", int(status_counts.get("Held", 0)))
        st.caption("These counts come from the currently loaded synthetic cycle.")
    else:
        st.info("The console is ready. Start a mission below to receive a simulated event and see it appear in the software.")

    st.markdown("### Live activity")
    if active_mission and phase == "alert" and selected is not None and selected["status"] == "Pending":
        st.markdown("""<div class="event-flow"><div>1 · Reading received</div><div class="active">2 · Alert created</div><div>3 · Your review</div><div>4 · Billing outcome</div></div>""", unsafe_allow_html=True)
        st.markdown('<div class="alert-card"><div class="alert-tag">NEW ALERT · NEEDS YOUR REVIEW</div>'
                    '<h3>' + active_mission["title"] + '</h3><p>' + active_mission["event"] + '</p></div>',
                    unsafe_allow_html=True)
        st.write(f"**Account:** {selected['account_id']} · **Meter:** {selected['meter_id']} · **Status:** {selected['status']}")
        st.write("The software has detected a reading that needs attention. Open the alert to inspect the evidence and decide what to do; a flag alone is not proof of a faulty meter.")
        if st.button("Open alert and investigate →", type="primary", width="stretch"):
            st.session_state.learner_mode = True
            st.session_state["_learner_mode_target"] = True
            st.switch_page("pages/2_Exception_Detail.py")
    elif selected is not None:
        st.write(f"Your current case: **{selected['account_id']}** · {selected['status']}. Open your workspace to continue reviewing it.")
        if st.button("Continue current case →", type="primary"):
            st.switch_page("pages/2_Exception_Detail.py")
    else:
        st.caption("No mission event has arrived yet. Select one to see what changes in the operations software.")

    if cycle_loaded and selected is not None:
        with st.popover("Restart this case review"):
            st.write("Answer this case again while keeping utility decisions and other learning progress.")
            if st.button("Restart case review", key="restart-current-case"):
                learning = st.session_state.learn_state
                learning["submitted_exceptions"] = [
                    value for value in learning.get("submitted_exceptions", []) if value != selected_id
                ]
                learning["shadow_results"] = [
                    result for result in learning.get("shadow_results", [])
                    if result.get("exception_id") != selected_id
                ]
                st.session_state.learner_replay_id = selected_id
                st.session_state.learner_mode = True
                st.session_state["_learner_mode_target"] = True
                st.switch_page("pages/2_Exception_Detail.py")

    if cycle_loaded:
        links = st.columns(2)
        with links[0]:
            st.page_link("pages/1_Exception_Queue.py", label="Open exception queue →", icon="📋")
        with links[1]:
            st.page_link("pages/3_Billing_Gate.py", label="View billing readiness →", icon="🧾")

    st.divider()
    st.markdown("### Choose a mission")
    st.write("Pick an event to bring into the console. Each mission starts a fresh fictional cycle and replaces the current practice cycle.")
    mission_options = {mission["id"]: mission for mission in MISSIONS}
    choice = st.radio("Which situation would you like to explore?", list(mission_options),
                      format_func=lambda value: mission_options[value]["title"], horizontal=False)
    mission = mission_options[choice]
    with st.container(border=True):
        st.markdown(f"**{mission['title']}**")
        st.write(mission["brief"])
        if st.button("Start this mission →", key="start-console-mission", type="primary"):
            try:
                start_mission(mission)
            except ValueError as error:
                st.error(f"Could not prepare this mission: {error}")

with side:
    show_coach(thinking=bool(active_mission and phase == "alert"))
    with st.container(border=True):
        st.markdown("### ✦ Your operations guide")
        if active_mission and selected is not None and selected["status"] == "Pending":
            st.write("The reading has reached the utility software and triggered an alert. Open it, review the facts, and choose what you think should happen next.")
        elif active_mission and selected is not None:
            st.write(f"Your case is now {selected['status'].lower()}. Open it to continue the workflow or check billing readiness.")
        else:
            st.write("Welcome to your desk. Start a mission and watch an event appear in this software, then work through it at your own pace.")
        st.caption("Need context first? You can follow the team through a guided example or look up a term at any time.")
        st.page_link("pages/0_Explore_Roles.py", label="Learn about the role →", icon="👤")
        st.page_link("pages/8_Knowledge.py", label="Open Knowledge Hub →", icon="📚")
        st.page_link("pages/7_Ask_Utilix.py", label="Ask the coach →", icon="💬")
