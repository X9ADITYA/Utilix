"""Explain an exception and let a person record a decision."""

import plotly.graph_objects as go
import pandas as pd
import streamlit as st

from engine.decisions import apply_decision, mark_reread_done, supervisor_decision
from engine.explain import explain, rewrite_fields
from engine.knowledge import load_knowledge
from engine.llm import configured_provider, last_provider
from engine.scoring import score_decision
from engine.ui import apply_theme_css, prioritise_exceptions, require_cycle_loaded, show_logo


st.set_page_config(page_title="Exception Detail | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.title("Exception Detail")
exceptions = st.session_state.exceptions
selected_id = st.session_state.selected_exception_id
if selected_id not in set(exceptions["exception_id"]):
    if exceptions.empty:
        st.info("There are no exceptions to review.")
        st.stop()
    selected_id = prioritise_exceptions(exceptions).iloc[0]["exception_id"]
    st.session_state.selected_exception_id = selected_id
row = exceptions.loc[exceptions["exception_id"] == selected_id].iloc[0]
readings = st.session_state.readings
knowledge = load_knowledge()
explanation = explain(row, readings, knowledge)
st.subheader(f"{row['meter_id']} · {row['account_id']}")
st.write(
    f"{row['customer_type']} · {row['zone']} · {row['severity']} · {row['status']}"
)
incidents = {
    "MISSING_READING": "The utility did not receive this meter's reading for the current billing cycle.",
    "NEGATIVE_CONSUMPTION": "The meter reports a lower register value than the previous cycle.",
    "ABNORMAL_SPIKE": "The reported usage is unusually high compared with this account's history.",
}
st.write(incidents[row["exception_type"]])
learn_state = st.session_state.learn_state
learn_state.setdefault("shadow_results", [])
submitted_ids = learn_state.setdefault("submitted_exceptions", [])
learner_pending = st.session_state.learner_mode and (
    row["status"] == "Pending" or st.session_state.get("learner_replay_id") == selected_id
)
review_open = learner_pending and selected_id not in submitted_ids

history = readings[readings["meter_id"] == row["meter_id"]].sort_values("billing_period").tail(13)
chart_values = history.copy()
figure = go.Figure()
figure.add_trace(go.Bar(
    x=chart_values["billing_period"], y=chart_values["units_consumed"],
    marker_color=["#4A36C2" if period == row["billing_period"] else "#D4CBFA"
                  for period in chart_values["billing_period"]],
    name="Units used",
))
figure.add_hline(
    y=row["avg_units"], line_dash="dash", line_color="#2A1A80",
    annotation_text="12-month average",
)
figure.update_layout(
    title="Recent usage", xaxis_title=None, yaxis_title="Units",
    plot_bgcolor="white", paper_bgcolor="white", showlegend=False,
    margin=dict(l=20, r=20, t=55, b=20),
)
st.plotly_chart(figure, width="stretch")

facts = [
    ("Previous", row["previous_reading"]),
    ("Current", row["current_reading"]),
    ("Units", row["units_consumed"]),
    ("Average", row["avg_units"]),
    ("Ratio", f"{row['ratio']:.1f}×" if pd.notna(row["ratio"]) else "—"),
]
if not review_open:
    facts.append(("Corrected units", row["corrected_units"]))
for column, (label, value) in zip(st.columns(len(facts)), facts):
    column.metric(
        label,
        "—" if value is None or pd.isna(value)
        else f"{value:,.1f}" if isinstance(value, float)
        else value,
    )
if row["anomaly_score"] is not None and not pd.isna(row["anomaly_score"]):
    st.caption(f"AI anomaly score (supporting evidence): {row['anomaly_score']:.2f}")

if review_open:
    st.markdown("### Your review")
    causes = explanation["causes"]
    actions = explanation["actions"]
    with st.form(f"shadow-{selected_id}"):
        cause_labels = {cause["id"]: cause["text"] for cause in causes}
        action_labels = {action["id"]: action["label"] for action in actions}
        cause_id = st.selectbox(
            "What is the likely cause?", list(cause_labels),
            format_func=cause_labels.get, index=None,
        )
        action_id = st.selectbox(
            "What should happen next?", list(action_labels),
            format_func=action_labels.get, index=None,
        )
        treatment = st.selectbox(
            "How should billing treat it?",
            ["RELEASE", "ESTIMATE", "HOLD"], index=None,
            format_func=lambda value: {
                "RELEASE": "Release",
                "ESTIMATE": "Estimate",
                "HOLD": "Hold",
            }[value],
        )
        submitted = st.form_submit_button("Submit my review", type="primary")
    if submitted and None in (cause_id, action_id, treatment):
        st.error("Choose an answer for all three questions.")
    elif submitted:
        score = score_decision(
            {"cause_id": cause_id, "action_id": action_id, "treatment": treatment},
            explanation,
        )
        learn_state["shadow_results"].append({"exception_id": selected_id, **score})
        submitted_ids.append(selected_id)
        st.session_state.learn_state = learn_state
        st.rerun()
    st.stop()

if learner_pending and selected_id in submitted_ids:
    result = next(
        result for result in reversed(learn_state["shadow_results"])
        if result["exception_id"] == selected_id
    )
    st.success(f"Your score: {result['points']} / {result['max_points']}")
    for feedback in result["feedback"]:
        st.write(feedback)

provider = configured_provider() if st.session_state.use_llm else None
if provider:
    source_fields = {field: explanation[field] for field in ("why", "impact", "next")}
    rewrite_key = (provider, selected_id, tuple(source_fields.values()))
    if st.button(f"Rewrite explanation with {provider}"):
        rewritten = rewrite_fields(source_fields)
        st.session_state["optional_explanation_rewrite"] = (rewrite_key, rewritten, last_provider())
    saved_rewrite = st.session_state.get("optional_explanation_rewrite")
    if saved_rewrite and saved_rewrite[0] == rewrite_key:
        explanation.update(saved_rewrite[1])
        st.caption(f"Explanation wording: {saved_rewrite[2]}" if saved_rewrite[1] != source_fields and len(saved_rewrite) > 2 else "Explanation wording: local template.")

st.markdown("### WHY")
st.info(explanation["why"])
st.markdown("### IMPACT")
st.info(explanation["impact"])
st.markdown("### NEXT STEP")
st.info(explanation["next"])
st.markdown("### Likely causes")
for cause in explanation["causes"]:
    st.write(f"**{cause['likelihood']}** · {cause['text']}")
recommended = next(action for action in explanation["actions"] if action.get("recommended"))
st.markdown(f"**Recommended:** {recommended['label']}")
st.caption(f"Confidence: {explanation['confidence']}")
if row["status"] != "Pending":
    matching_log = [
        item for item in st.session_state.decision_log
        if item["exception_id"] == selected_id
    ]
    if matching_log:
        latest = matching_log[-1]
        st.info(
            f"Recorded decision: {latest['human_decision']} · "
            f"{latest['chosen_action_id'] or 'No action chosen'}"
            + (f" · {latest['note']}" if latest["note"] else "")
        )

if row["status"] == "Pending":
    st.markdown("### Your decision")
    decision = st.radio("Choose what to do", ["Accept", "Edit", "Reject"], horizontal=True)
    action_labels = {
        f"{action['label']} ({action['bill_treatment']})": action["id"]
        for action in explanation["actions"]
    }
    chosen_label = st.selectbox("Action", list(action_labels), disabled=decision != "Edit")
    note = st.text_input("Reason (required when rejecting)")
    if st.button("Save decision", type="primary"):
        if decision == "Reject" and not note.strip():
            st.error("Enter a reason before rejecting.")
        else:
            try:
                updated, log = apply_decision(
                    st.session_state.exceptions, st.session_state.decision_log,
                    selected_id, decision,
                    action_labels[chosen_label] if decision != "Reject" else None,
                    note, knowledge,
                )
                st.session_state.exceptions = updated
                st.session_state.decision_log = log
                st.session_state.challenge_state.pop("billing_preview", None)
                st.toast("Your decision has been recorded.")
                st.rerun()
            except ValueError as error:
                st.error(str(error))
elif row["status"] == "Held":
    st.warning("This bill is held for follow-up.")
    previous_value = int(row["previous_reading"]) if pd.notna(row["previous_reading"]) else 0
    confirmed_reading = st.number_input(
        "Confirmed reading",
        min_value=previous_value,
        max_value=int(knowledge["technical"]["rules"]["register_max"]),
        value=previous_value,
        step=1,
        key=f"reread-{selected_id}",
    )
    if st.button("Mark re-read done"):
        try:
            updated_exceptions = mark_reread_done(
                st.session_state.exceptions, selected_id
            )
            exception_index = updated_exceptions.index[
                updated_exceptions["exception_id"] == selected_id
            ][0]
            updated_exceptions.loc[exception_index, "current_reading"] = confirmed_reading
            updated_exceptions.loc[exception_index, "units_consumed"] = (
                confirmed_reading - previous_value
            )
            updated_readings = st.session_state.readings.copy(deep=True)
            reading_index = updated_readings.index[
                (updated_readings["meter_id"] == row["meter_id"])
                & (updated_readings["billing_period"] == row["billing_period"])
            ][0]
            updated_readings.loc[reading_index, "current_reading"] = confirmed_reading
            updated_readings.loc[reading_index, "units_consumed"] = (
                confirmed_reading - previous_value
            )
            st.session_state.exceptions = updated_exceptions
            st.session_state.readings = updated_readings
            st.session_state.challenge_state.pop("billing_preview", None)
            st.rerun()
        except ValueError as error:
            st.error(str(error))
elif row["status"] == "Escalated":
    st.warning("This recommendation was rejected and escalated.")
    if st.button("Supervisor decision: resolve"):
        try:
            st.session_state.exceptions = supervisor_decision(
                st.session_state.exceptions, selected_id
            )
            st.session_state.challenge_state.pop("billing_preview", None)
            st.rerun()
        except ValueError as error:
            st.error(str(error))

if st.button("Ask Utilix about this exception"):
    st.session_state.selected_exception_id = selected_id
    st.switch_page("pages/7_Ask_Utilix.py")
pending = prioritise_exceptions(exceptions[
    (exceptions["status"] == "Pending") & (exceptions["exception_id"] != selected_id)
])
if not pending.empty and st.button("Next pending exception"):
    st.session_state.selected_exception_id = pending.iloc[0]["exception_id"]
    st.rerun()
