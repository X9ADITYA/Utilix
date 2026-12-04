"""Summarise exception work, billing risk, and learning progress."""

import plotly.express as px
import streamlit as st

from engine.ui import apply_theme_css, money, show_logo
from engine.knowledge import load_knowledge


st.set_page_config(page_title="Dashboard | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.title("Dashboard")
if not st.session_state.get("cycle_loaded", False):
    st.info("Load a cycle first to view the dashboard.")
    if st.button("Go to Home"):
        st.switch_page("app.py")
    st.stop()

exceptions = st.session_state.exceptions
records = len(st.session_state.readings[
    st.session_state.readings["billing_period"] == "2026-11"
])
clean_percent = 100 * (records - len(exceptions)) / records if records else 0
at_risk = exceptions.loc[
    exceptions["status"].isin(["Pending", "Held", "Escalated"]),
    "estimated_impact_inr",
].sum()
cleared = exceptions.loc[
    exceptions["status"] == "Resolved", "estimated_impact_inr"
].sum()
pending = int((exceptions["status"] == "Pending").sum())
tiles = st.columns(6)
for tile, label, value in zip(
    tiles,
    ["Records processed", "Clean", "Exceptions", "₹ at risk", "₹ cleared", "Pending"],
    [records, f"{clean_percent:.1f}%", len(exceptions), money(at_risk), money(cleared), pending],
):
    tile.metric(label, value)

palette = ["#4A36C2", "#2A1A80", "#8E7CF0", "#D4CBFA"]
chart_columns = st.columns(2)
for column, field, title in (
    (chart_columns[0], "exception_type", "Exceptions by type"),
    (chart_columns[1], "severity", "Exceptions by severity"),
):
    if field == "exception_type":
        labels = {
            "MISSING_READING": "Missing reading",
            "NEGATIVE_CONSUMPTION": "Negative use",
            "ABNORMAL_SPIKE": "Unusually high use",
        }
        chart_values = exceptions[field].map(labels)
    else:
        chart_values = exceptions[field]
    axis = "Reading type" if field == "exception_type" else "Severity"
    counts = chart_values.value_counts().rename_axis(axis).reset_index(name="Count")
    figure = px.bar(counts, x=axis, y="Count", title=title, color=axis, color_discrete_sequence=palette)
    figure.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
    column.plotly_chart(figure, width="stretch")
zone_counts = exceptions["zone"].value_counts().rename_axis("Zone").reset_index(name="Count")
zone_figure = px.bar(zone_counts, x="Zone", y="Count", title="Exceptions by zone", color_discrete_sequence=palette)
zone_figure.update_layout(plot_bgcolor="white", paper_bgcolor="white")
st.plotly_chart(zone_figure, width="stretch")
status_counts = exceptions["status"].value_counts().reindex(
    ["Pending", "Resolved", "Held", "Escalated"], fill_value=0
).rename_axis("Status").reset_index(name="Count")
status_figure = px.funnel(status_counts, x="Count", y="Status", title="Exception status")
status_figure.update_traces(marker_color="#4A36C2")
status_figure.update_layout(paper_bgcolor="white")
st.plotly_chart(status_figure, width="stretch")

log = st.session_state.decision_log
st.markdown("### Human and AI decisions")
if log:
    agreement = sum(
        item["chosen_action_id"] == item["ai_recommended_action_id"]
        for item in log
    ) / len(log) * 100
    st.metric("Same action as recommendation", f"{agreement:.1f}%")
    action_labels = {
        action["id"]: action["label"]
        for definition in load_knowledge()["decision"]["exception_types"].values()
        for block in [definition.get("default", {}), *definition.get("subtypes", {}).values()]
        for action in block.get("actions", [])
    }
    st.dataframe(
        [{
            "Time": item["timestamp"],
            "Exception": item["exception_id"],
            "AI recommended": action_labels.get(item["ai_recommended_action_id"], "—"),
            "Human decision": item["human_decision"],
            "Note": item["note"],
        } for item in log],
        hide_index=True, width="stretch",
    )
else:
    st.info("No decisions have been recorded yet.")

st.markdown("### Learning progress")
learning = st.session_state.learn_state
learning_columns = st.columns(3)
for column, label, key in zip(
    learning_columns, ["Pre score", "Post score", "Learner-mode shadow average"],
    ["pre", "post", "shadow_results"],
):
    if key in ("pre", "post"):
        value = learning.get(key)
        column.metric(label, f"{value['percent']:.0f}%" if value else "Not tried")
    else:
        results = learning.get(key, [])
        average = (
            sum(result["points"] / result["max_points"] * 100 for result in results) / len(results)
            if results else None
        )
        column.metric(label, f"{average:.0f}%" if average is not None else "Not tried")
        column.caption(f"{len(results)} shadow reviews")
