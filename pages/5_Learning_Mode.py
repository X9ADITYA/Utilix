"""Guide a fresher through seven synthetic utility exception scenarios."""

import plotly.graph_objects as go
import streamlit as st

from engine.knowledge import load_knowledge
from engine.practice_context import CONTEXT, TRANSFER
from engine.scoring import score_scenario, summarise
from engine.ui import apply_theme_css, require_cycle_loaded, show_logo


st.set_page_config(page_title="Learning Mode | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.markdown('<div class="utilix-eyebrow">PRACTICE LAB · SYNTHETIC CASES</div>', unsafe_allow_html=True)
st.title("Build your judgement")
st.write("Explore a reading, choose what you would do and compare your reasoning with the evidence. These practice cases use synthetic data.")
with st.expander("How to use this lab"):
    st.write("Start with the reading and history. Choose the most plausible working explanation and next step based on the facts provided, then compare your reasoning. A flag is a prompt to investigate, not proof of a cause.")
knowledge = load_knowledge()
scenarios = knowledge["scenarios"]
state = st.session_state.learn_state
state.setdefault("round", "pre")
state.setdefault("index", 0)
state.setdefault("results", [])
state.setdefault("complete", False)
state.setdefault("hint", False)
state.setdefault("answered", False)

if state["complete"]:
    summary = summarise(state["results"])
    st.success(f"Practice complete · {summary['total']} / {summary['max']} · {summary['percent']:.0f}%")
    st.caption("This practice score describes these exercises only; it is not a professional certification.")
    st.progress(min(1.0, summary["percent"] / 100))
    for scenario, result in zip(scenarios, state["results"]):
        st.write(f"**{scenario['id']} · {scenario['title']}** — {result['points']} / 3")
        for message in result["feedback"]:
            st.caption(message)
    if state["round"] == "pre":
        state["pre"] = summary
        if st.button("Try again"):
            state["round"] = "post"
            state["index"] = 0
            state["results"] = []
            state["complete"] = False
            state["hint"] = False
            state["answered"] = False
            st.rerun()
    else:
        state["post"] = summary
        st.metric(
            "Change on repeat attempt",
            f"{summary['percent'] - state.get('pre', summary)['percent']:+.0f} percentage points",
        )
        st.caption("This repeats the same cases, so familiarity may affect the result. It is not a measure of real-world productivity or independent skill transfer.")
    st.stop()

scenario = scenarios[state["index"]]
st.progress(state["index"] / len(scenarios))
st.caption(f"Scenario {state['index'] + 1} of {len(scenarios)} · {scenario['id']}")
st.subheader(scenario["title"])
st.write(f"**Customer:** {scenario['customer_type']} · **Zone:** {scenario['zone']}")
context, impact = CONTEXT[scenario["id"]]
with st.container(border=True):
    st.markdown("**What happened**")
    st.write(context)
    st.caption("Scenario facts are synthetic. Treat possible causes as working hypotheses until evidence confirms them.")
figure = go.Figure(go.Bar(
    x=[f"Month {index}" for index in range(1, 13)],
    y=scenario["history"],
    marker_color="#D4CBFA",
))
figure.add_hline(y=sum(value for value in scenario["history"] if value is not None) / max(
    1, sum(value is not None for value in scenario["history"])
), line_dash="dash", line_color="#2A1A80")
figure.update_layout(
    title="Recent monthly use", xaxis_title=None, yaxis_title="Units",
    showlegend=False, plot_bgcolor="white", paper_bgcolor="white",
)
st.plotly_chart(figure, width="stretch")
st.write(f"**Previous reading:** {scenario['previous_reading']:,}")
st.write(
    "**Current reading:** "
    + ("Not received" if scenario["current_reading"] is None else f"{scenario['current_reading']:,}")
)
if st.button("Show a hint"):
    state["hint"] = True
if state["hint"]:
    st.info(scenario["domain_note"])

decision = knowledge["decision"]["exception_types"]
type_labels = {
    name: definition["label"] for name, definition in decision.items()
}
cause_map = {
    cause["id"]: cause["text"]
    for exception in decision.values()
    for cause in exception["causes"]
}
action_map = {
    action["id"]: action
    for exception in decision.values()
    for block in [exception.get("default", {}), *exception.get("subtypes", {}).values()]
    for action in block.get("actions", [])
}
if not state["answered"]:
    with st.form(f"scenario-{scenario['id']}-{state['round']}"):
        exception_type = st.selectbox(
            "What needs review?",
            list(decision),
            format_func=lambda value: type_labels[value],
        )
        cause_id = st.selectbox(
            "Which possible explanation should you investigate?",
            list(cause_map),
            format_func=lambda value: cause_map[value],
        )
        action_id = st.selectbox(
            "What should happen next?",
            list(action_map),
            format_func=lambda value: action_map[value]["label"],
        )
        reasoning = st.text_area(
            "Why would you take that step? (optional)",
            placeholder="Describe the evidence and what you want to establish.",
            max_chars=600,
        )
        submitted = st.form_submit_button("Check my answer", type="primary")
    if submitted:
        answer = {
                "exception_type": exception_type,
                "cause_id": cause_id,
                "action_id": action_id,
            }
        result = score_scenario(answer, scenario)
        result["answer"] = answer
        result["reasoning"] = reasoning.strip()
        state["results"].append(result)
        state["answered"] = True
if state["answered"]:
    result = state["results"][-1]
    st.markdown(f"**Score: {result['points']} / 3**")
    expected = scenario["correct"]
    labels = {"exception_type": type_labels, "cause_id": cause_map,
              "action_id": {key: value["label"] for key, value in action_map.items()}}
    for index, (key, title) in enumerate((("exception_type", "Issue"), ("cause_id", "Working explanation"), ("action_id", "Next step"))):
        expected_label = labels[key].get(expected[key], expected[key])
        actual = result.get("answer", {}).get(key)
        if result["feedback"][index].endswith(": correct."):
            st.write(f"✓ **{title}:** {labels[key].get(actual, expected_label)}")
        else:
            st.write(f"**{title} to consider:** {expected_label}")
    st.info(scenario["explanation"])
    st.caption(scenario["domain_note"])
    with st.container(border=True):
        st.markdown("**Why this matters to the customer and the utility**")
        st.write(impact)
    if result.get("reasoning"):
        st.markdown("**Your reasoning**")
        st.write(result["reasoning"])
        st.caption("Your written explanation is saved for this session but is not automatically graded. Compare it with the case evidence and feedback above.")
    transfer = TRANSFER[expected["exception_type"]]
    st.divider()
    st.subheader(transfer["title"])
    st.write("Try the same principle on different facts before moving on.")
    st.info(transfer["facts"])
    transfer_key = f"{state['round']}-{scenario['id']}"
    with st.form(f"practice-transfer-{transfer_key}"):
        transfer_answer = st.radio(transfer["question"], transfer["choices"], index=None)
        transfer_reason = st.text_area("Why? (optional)", max_chars=400, key=f"reason-{transfer_key}")
        transfer_submit = st.form_submit_button("Review this decision")
    transfers = state.setdefault("transfer_results", {})
    if transfer_submit:
        if transfer_answer is None:
            st.warning("Choose an answer to review this decision.")
        else:
            transfers[transfer_key] = {"choice": transfer_answer, "reason": transfer_reason}
    if transfer_key in transfers:
        selected = transfers[transfer_key]
        if selected["choice"] == transfer["choices"][0]:
            st.success("This decision fits the information in the case.")
        else:
            st.warning("Revisit the evidence before deciding.")
        st.write(transfer["feedback"])
        if selected["reason"]:
            st.write("**Your reasoning:**", selected["reason"])
            st.caption("Your explanation is not automatically graded.")
    if state["index"] + 1 < len(scenarios):
        if st.button("Next scenario"):
            state["index"] += 1
            state["hint"] = False
            state["answered"] = False
            st.rerun()
    else:
        if st.button("See my results"):
            state["complete"] = True
            st.rerun()
