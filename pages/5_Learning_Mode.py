"""Guide a fresher through seven synthetic utility exception scenarios."""

import plotly.graph_objects as go
import streamlit as st

from engine.knowledge import load_knowledge
from engine.scoring import score_scenario, summarise
from engine.ui import apply_theme_css, require_cycle_loaded, show_logo


st.set_page_config(page_title="Learning Mode | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.title("Learning Mode")
st.write("Practise how readings become bills. Each answer includes a short explanation.")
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
    st.success(f"{summary['total']} / {summary['max']} · {summary['percent']:.0f}% · {summary['level']}")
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
            "Improvement",
            f"{summary['percent'] - state.get('pre', summary)['percent']:+.0f} percentage points",
        )
    st.stop()

scenario = scenarios[state["index"]]
st.progress(state["index"] / len(scenarios))
st.caption(f"Scenario {state['index'] + 1} of {len(scenarios)} · {scenario['id']}")
st.subheader(scenario["title"])
st.write(f"**Customer:** {scenario['customer_type']} · **Zone:** {scenario['zone']}")
figure = go.Figure(go.Bar(
    x=[f"Month {index}" for index in range(1, 13)],
    y=[value if value is not None else 0 for value in scenario["history"]],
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
            "What is the likely cause?",
            list(cause_map),
            format_func=lambda value: cause_map[value],
        )
        action_id = st.selectbox(
            "What should happen next?",
            list(action_map),
            format_func=lambda value: action_map[value]["label"],
        )
        submitted = st.form_submit_button("Check my answer", type="primary")
    if submitted:
        result = score_scenario(
            {
                "exception_type": exception_type,
                "cause_id": cause_id,
                "action_id": action_id,
            },
            scenario,
        )
        state["results"].append(result)
        state["answered"] = True
if state["answered"]:
    result = state["results"][-1]
    st.markdown(f"**Score: {result['points']} / 3**")
    for feedback in result["feedback"]:
        st.write(feedback)
    st.info(scenario["explanation"])
    st.caption(scenario["domain_note"])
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
