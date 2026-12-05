"""Explain an exception and let a person record a decision."""

import plotly.graph_objects as go
import pandas as pd
import streamlit as st
from datetime import datetime, timezone

from engine.decisions import (apply_decision, record_field_reread, approve_field_reread,
    supervisor_decision, create_field_order, dispatch_field_order, reject_field_reread, log_event)
from engine.billing import tariff_bill
from engine.explain import explain, rewrite_fields
from engine.knowledge import load_knowledge
from engine.llm import configured_provider, last_provider
from engine.scoring import score_decision
from engine.shadow_coach import coach_case_review
from engine.explain_component import explain_selector
from engine.copilot import answer as answer_question
from engine.ui import apply_theme_css, prioritise_exceptions, require_cycle_loaded, show_coach, show_logo


st.set_page_config(page_title="Exception Detail | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.caption("YOUR FIRST SHIFT  /  OPERATIONS SIMULATOR  /  METER READING")
st.title("Investigate a meter reading")
st.write("A reading needs a closer look before it can be used for a customer’s bill. You are the operations reviewer deciding what should happen next.")
st.caption("Practice environment · All customer details, readings and tariffs are simulated.")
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
order_status = row.get("work_order_status")
active_stage = (3 if row["status"] == "Held" and order_status in ("Requested", "Dispatched", "Returned")
                else 4 if row["status"] == "Resolved" else 2)
stages = [("1", "Reading received"), ("2", "Investigate"), ("3", "Field check if needed"), ("4", "Billing")]
stage_html = "".join(
    f'<div class="case-stage {"active" if int(number) == active_stage else "done" if int(number) < active_stage else ""}">'
    f'<span class="stage-number">{number}</span><span>{label}</span></div>'
    for number, label in stages
)
st.markdown(f"""<style>
.case-steps{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;background:#f2efff;border:1px solid #e3dcfa;border-radius:16px;padding:9px;margin:8px 0 20px}}
.case-stage{{display:flex;align-items:center;gap:9px;color:#777294;font-size:.85rem;font-weight:650;padding:10px;border-radius:10px;}}
.case-stage.active{{background:#e1d9ff;color:#301485}} .case-stage.done{{color:#513bb3}}
.stage-number{{display:grid;place-items:center;border:1px solid #bbb1df;background:#fff;border-radius:50%;width:28px;height:28px;flex:none}}
.case-stage.active .stage-number{{background:#5131c1;border-color:#5131c1;color:#fff}}
@media(max-width:700px){{.case-steps{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
</style><div class="case-steps">{stage_html}</div>""", unsafe_allow_html=True)

st.subheader("The account you’re looking at")
st.write(
    f"**{row['customer_type']} customer** · Account {row['account_id']} · Meter {row['meter_id']} · {row['zone']}"
)
st.caption(f"Priority: {row['severity']} · Case status: {row['status']} · Billing period: {row['billing_period']}")
meter_record = st.session_state.meters.loc[st.session_state.meters["meter_id"] == row["meter_id"]].iloc[0]
reading_records = st.session_state.readings.loc[
    (st.session_state.readings["meter_id"] == row["meter_id"]) &
    (st.session_state.readings["billing_period"] == row["billing_period"])
]
if not reading_records.empty:
    reading_record = reading_records.iloc[0]
    with st.expander("Meter, account and reading details"):
        st.write(f"**Account:** {row['account_id']} · **Service point:** {meter_record.get('service_point_id', 'Not available')}")
        st.write(f"**Meter:** {row['meter_id']} · **Type:** {meter_record.get('meter_type', 'Not available')} · **Installed:** {meter_record.get('install_date', 'Not available')}")
        st.write(f"**Billing period:** {row['billing_period']} · **Scheduled reading date:** {reading_record.get('reading_date', 'Not available')}")
        st.write(f"**Source:** {reading_record.get('reading_source', 'Not specified')} · **Reading status:** {reading_record.get('reading_status', 'Not specified')}")
incidents = {
    "MISSING_READING": "The utility did not receive this meter's reading for the current billing cycle.",
    "NEGATIVE_CONSUMPTION": "The meter reports a lower register value than the previous cycle.",
    "ABNORMAL_SPIKE": "The reported usage is unusually high compared with this account's history.",
}
with st.container(border=True):
    st.markdown("#### What happened?")
    st.write(incidents[row["exception_type"]])
    st.write("The utility software marked this reading for review because it needs more attention before billing. This is called an **exception**: a reading that needs checking, not a conclusion that anything is wrong.")
    brief1, brief2, brief3 = st.columns(3)
    with brief1:
        st.markdown("**Your job**")
        st.write("Look at the reading and its history, then decide what you would check or do next.")
    with brief2:
        st.markdown("**Why it matters**")
        st.write("An unverified reading can lead to an incorrect bill or a delay for the customer.")
    with brief3:
        st.markdown("**What you’ll learn**")
        st.write("How a reading becomes usage, why software flags it, and how your decision affects billing.")
    st.caption("An unusual reading can be genuine. It does not by itself prove a faulty meter or wrongdoing.")
original = row.get("original_current_reading")
if row["status"] == "Resolved" and row.get("reread_recorded", False) == True:
    st.info(
        f"Originally received: {'missing' if pd.isna(original) else original} · "
        f"Verified field reading: {row['current_reading']} · The original is retained in the case history."
    )
learn_state = st.session_state.learn_state
learn_state.setdefault("shadow_results", [])
submitted_ids = learn_state.setdefault("submitted_exceptions", [])
learner_pending = st.session_state.learner_mode and (
    row["status"] == "Pending" or st.session_state.get("learner_replay_id") == selected_id
)
review_open = learner_pending and selected_id not in submitted_ids

case_left, case_coach = st.columns([3, 1], gap="medium")
with case_left:
    st.markdown("### First, understand the evidence")
    st.write("A meter’s **reading** is the number shown on its register. For a normal reading, the difference between the new and previous numbers is electricity used in this billing period, measured in kWh. A meter replacement or rollover needs additional checks.")
    st.caption("The chart compares this account’s recent use. If you see a term you don’t know, select it below to ask the coach.")
    st.markdown("#### Explore the details")
    chosen_help = explain_selector([
        {"id": "previous", "label": "Previous reading"},
        {"id": "current", "label": "Current reading"},
        {"id": "usage", "label": "Usage"},
        {"id": "average", "label": "Historical average"},
        {"id": "history", "label": "Usage chart"},
        {"id": "meter", "label": "Meter and account"},
        {"id": "billing", "label": "Billing impact"},
        {"id": "status", "label": "Case status"},
    ], key=f"explain-hotspots-{selected_id}")
    if chosen_help and st.session_state.get("explain_selection") != (selected_id, chosen_help):
        st.session_state["explain_selection"] = (selected_id, chosen_help)
        st.session_state["explain_followups"] = []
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
        title="Electricity used in recent billing periods", xaxis_title=None, yaxis_title="Electricity used (kWh)",
        plot_bgcolor="white", paper_bgcolor="white", showlegend=False,
        margin=dict(l=20, r=20, t=55, b=20),
    )
    st.plotly_chart(figure, width="stretch")

    with st.expander("How the automated checks work"):
        rules = knowledge["technical"]["rules"]
        prior_values = pd.to_numeric(history.loc[history["billing_period"] < row["billing_period"], "units_consumed"], errors="coerce").dropna()
        spread = float(prior_values.std(ddof=1)) if len(prior_values) > 1 else 0.0
        if pd.isna(spread):
            spread = 0.0
        threshold = max(rules["spike_multiplier"] * float(row["avg_units"]),
                        float(row["avg_units"]) + rules["spike_std_multiplier"] * spread)
        st.write(f"A missing reading means no current register value arrived. A negative difference is reviewed for possible rollover, replacement or error.")
        st.write(f"The high-usage check looks for at least {rules['spike_floor_units']} kWh and usage above the larger of {rules['spike_multiplier']} × the historical average or the average + {rules['spike_std_multiplier']} × historical variation.")
        st.caption(f"For this case, {len(prior_values)} historical periods give an illustrative comparison threshold of {threshold:,.1f} kWh. Rules are simulation settings and may differ at a real utility.")

    facts = [
        ("Earlier reading (kWh)", row["previous_reading"]),
        ("New reading (kWh)", row["current_reading"]),
        ("Usage (kWh)", row["units_consumed"]),
        ("Typical usage (kWh)", row["avg_units"]),
        ("Compared with typical", f"{row['ratio']:.1f}×" if pd.notna(row["ratio"]) else "—"),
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
        st.caption(f"Pattern score: {row['anomaly_score']:.2f} · Supporting evidence only; this score does not decide the case.")

with case_coach:
    show_coach(thinking=bool(st.session_state.get("explain_selection")))
    st.markdown("### ✦ Your case guide")
    st.caption("Learning support · Synthetic case")
    selection = st.session_state.get("explain_selection")
    target = selection[1] if selection and selection[0] == selected_id else None
    fmt = lambda value: "not received" if pd.isna(value) else f"{float(value):,.1f}"
    hotspot_text = {
        "previous": ("Previous reading", f"The earlier meter register was {fmt(row['previous_reading'])} kWh. It is the starting point for calculating use in this period."),
        "current": ("Current reading", f"The reading received for this period is {fmt(row['current_reading'])}. Compare it with the previous register and check its source and date."),
        "usage": ("Usage", f"This case shows {fmt(row['units_consumed'])} kWh. Ordinarily this is current minus previous; a rollover or meter replacement needs extra checks."),
        "average": ("Historical average", f"The recent historical average is {fmt(row['avg_units'])} kWh per period. It is a comparison point, not proof that the new reading is wrong."),
        "history": ("Usage chart", "The bars show electricity use over previous billing periods. Compare the latest period with the dashed historical average and look for seasonal changes or other trends."),
        "meter": ("Meter and account", f"The meter measures electricity at a service point linked to the account. This synthetic case uses meter {row['meter_id']} and account {row['account_id']}."),
        "billing": ("Billing impact", "A reading influences the units used to calculate an illustrative bill. A held or escalated account is excluded from this simulated run until reviewed."),
        "status": ("Case status", f"The case is {row['status']}. Its status records where review stands; the simulator's billing policy controls what can move forward."),
    }
    if target in hotspot_text:
        title, description = hotspot_text[target]
        st.markdown(f"**Explaining: {title}**")
        st.info(description)
        for exchange in st.session_state.get("explain_followups", []):
            st.markdown("**You:** " + exchange["question"])
            st.write(exchange["answer"])
            st.caption("Answer wording: " + exchange["provider"])
        with st.form(f"explain-followup-{selected_id}", clear_on_submit=True):
            followup = st.text_input("Ask a follow-up", placeholder="Why does this matter?")
            ask_followup = st.form_submit_button("Ask the coach")
        if ask_followup and followup.strip():
            previous_questions = "; ".join(item["question"] for item in st.session_state.get("explain_followups", [])[-3:])
            question = f"In this exception, about {title}. Previous questions: {previous_questions}. Follow-up: {followup.strip()}"
            result = answer_question(question, knowledge, row, readings)
            st.session_state.setdefault("explain_followups", []).append({
                "question": followup.strip(), "answer": result["answer"],
                "provider": result.get("provider") or "local knowledge",
            })
            st.rerun()
    else:
        st.info("Right-click an item under Explore this case, or select it, and I’ll explain what it means. A flag is a reason to investigate, not proof of a fault.")
    with st.expander("What should I check?"):
        st.write("Check the dates, current and previous readings, typical usage and any account or meter changes. Consider what evidence would verify the reading.")
    if st.button("Learn about this kind of reading →"):
        st.session_state["knowledge_topic"] = {
            "MISSING_READING": "missing_zero",
            "NEGATIVE_CONSUMPTION": "negative",
            "ABNORMAL_SPIKE": "high_usage",
        }[row["exception_type"]]
        st.switch_page("pages/8_Knowledge.py")

if review_open:
    st.markdown("### Now, make your practice decision")
    st.write("Use the evidence above to choose a possible explanation and a next step. You can ask for a hint or explain your reasoning in your own words. This first answer is practice: it does not change the account or release a bill.")
    with st.expander("What do the billing choices mean?"):
        st.markdown("**Release** means the reading can be used for the simulated bill. **Estimate** uses an approved approximation when an actual reading is unavailable. **Hold** pauses billing for this account while someone checks the evidence.")
    causes = explanation["causes"]
    actions = explanation["actions"]
    with st.form(f"shadow-{selected_id}"):
        cause_labels = {cause["id"]: cause["text"] for cause in causes}
        action_labels = {action["id"]: action["label"] for action in actions}
        cause_id = st.selectbox(
            "Which possible cause would you investigate?", list(cause_labels),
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
        reasoning = st.text_area("Your reasoning (optional)", max_chars=600, key=f"review-reasoning-{selected_id}",
                                 placeholder="What evidence supports your choice, and what might happen next?")
        submitted = st.form_submit_button("Submit my review", type="primary")
    if submitted and None in (cause_id, action_id, treatment):
        st.error("Choose an answer for all three questions.")
    elif submitted:
        score = score_decision(
            {"cause_id": cause_id, "action_id": action_id, "treatment": treatment},
            explanation,
        )
        learn_state["shadow_results"].append({"exception_id": selected_id, "reasoning": reasoning.strip(),
                                              "learner_action": action_labels[action_id], **score})
        submitted_ids.append(selected_id)
        st.session_state.learn_state = learn_state
        st.rerun()
    st.page_link("pages/1_Exception_Queue.py", label="← Back to exception queue")
    st.stop()

if learner_pending and selected_id in submitted_ids:
    st.markdown("### Review your thinking")
    st.caption("This is feedback on your practice answer. The operational decision comes next and remains your choice.")
    result = next(
        result for result in reversed(learn_state["shadow_results"])
        if result["exception_id"] == selected_id
    )
    st.success(f"Your score: {result['points']} / {result['max_points']}")
    for feedback in result["feedback"]:
        st.write(feedback)
    if result.get("reasoning"):
        st.markdown("**Your explanation:** " + result["reasoning"])
        if st.session_state.use_llm and configured_provider():
            st.caption("Optional AI feedback sends your written explanation and synthetic case facts to your configured provider. Do not include personal information.")
            if st.button("Ask the AI coach about my reasoning"):
                facts = (f"Exception: {row['exception_type']}; previous reading: {row['previous_reading']}; "
                         f"current reading: {row['current_reading']}; usage: {row['units_consumed']}; "
                         f"historical average: {row['avg_units']}. Rule explanation: {explanation['why']}")
                reply = coach_case_review(facts, result.get("learner_action", ""), result["reasoning"])
                if reply:
                    st.info(reply)
                    st.caption(f"AI feedback: {last_provider() or 'hosted provider'}. Review it alongside the case evidence.")
                else:
                    st.warning("AI feedback is unavailable right now. Use the evidence and feedback above to review your reasoning.")
        else:
            st.caption("Want a follow-up on your reasoning? Enable the optional hosted AI setting when a provider is configured.")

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

st.markdown("### Why was this flagged?")
st.info(explanation["why"])
st.markdown("### What could this affect?")
st.info(explanation["impact"])
with st.expander("How the simulated bill comparison is calculated"):
    tariff = knowledge["technical"]["tariffs"][row["customer_type"]]
    st.caption(f"Training tariff for {row['customer_type']} accounts · fixed charge ₹{tariff['fixed_charge']} per cycle. Amounts are illustrative, not confirmed loss or a real invoice.")
    for slab in tariff["slabs"]:
        upper = slab["to"] if slab["to"] is not None else "and above"
        st.write(f"{slab['from']} to {upper} kWh: ₹{slab['rate']} per kWh")
    if pd.notna(row["avg_units"]) and float(row["avg_units"]) >= 0:
        st.write(f"Historical average: {row['avg_units']:,.1f} kWh → illustrative ₹{tariff_bill(row['avg_units'], row['customer_type']):,.2f}.")
    if pd.notna(row["units_consumed"]) and float(row["units_consumed"]) >= 0:
        st.write(f"Reported usage: {row['units_consumed']:,.1f} kWh → illustrative ₹{tariff_bill(row['units_consumed'], row['customer_type']):,.2f}.")
        if pd.notna(row["avg_units"]) and float(row["avg_units"]) >= 0:
            difference = tariff_bill(row["units_consumed"], row["customer_type"]) - tariff_bill(row["avg_units"], row["customer_type"])
            st.write(f"Illustrative difference: ₹{difference:,.2f}. Real bills can depend on additional factors.")
st.markdown("### Suggested next step")
st.info(explanation["next"])
st.markdown("### Likely causes")
for cause in explanation["causes"]:
    st.write(f"**{cause['likelihood']}** · {cause['text']}")
recommended = next(action for action in explanation["actions"] if action.get("recommended"))
st.markdown(f"**System recommendation:** {recommended['label']}")
st.caption("Based on the simulator's configured rules. You make the decision.")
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

with st.expander("Case activity and handoffs"):
    case_log = [item for item in st.session_state.decision_log if item["exception_id"] == selected_id]
    if not case_log:
        st.caption("No human decisions recorded yet. The reading is awaiting review.")
    for entry in case_log:
        st.markdown(f"**{entry['human_decision']}** · {entry.get('actor', 'Reviewer')} · {entry['timestamp']}")
        if entry.get("note"):
            st.caption(entry["note"])

if row["status"] == "Pending":
    st.markdown("### Record the operations decision")
    st.write("You have reviewed the evidence and the system’s suggestion. Choose whether to accept it, choose a different available action, or send it to a supervisor. Saving this decision changes the simulated case status.")
    decision = st.radio("Choose what to do", ["Accept", "Edit", "Reject"], horizontal=True)
    action_labels = {
        f"{action['label']} ({action['bill_treatment']})": action["id"]
        for action in explanation["actions"]
    }
    chosen_label = st.selectbox("Action", list(action_labels), disabled=decision != "Edit")
    note = st.text_input("Reason for your decision (required)")
    if st.button("Save decision", type="primary"):
        if not note.strip():
            st.error("Enter a reason for your decision.")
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
    st.warning("This account remains excluded from billing while follow-up is incomplete.")
    st.markdown("#### Field verification")
    order_status = row.get("work_order_status")
    if pd.isna(order_status) or order_status not in ("Requested", "Dispatched", "Returned"):
        st.caption("A field visit is optional. Create a request when existing evidence is not enough.")
        order_note = st.text_input("Why is a field check needed?", key=f"order-{selected_id}")
        if st.button("Request field check"):
            try:
                updated = create_field_order(exceptions, selected_id, order_note)
                log = log_event(st.session_state.decision_log, selected_id, "Field check requested", "REQUEST_FIELD", order_note, "Operations reviewer")
                st.session_state.exceptions, st.session_state.decision_log = updated, log
                st.session_state.challenge_state.pop("billing_preview", None)
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    elif order_status == "Requested":
        st.info(f"{row['work_order_id']} · Requested · {row['work_order_reason']}")
        technician = st.text_input("Assign technician", value="Field technician", key=f"tech-{selected_id}")
        if st.button("Dispatch work order"):
            try:
                updated = dispatch_field_order(exceptions, selected_id, technician)
                log = log_event(st.session_state.decision_log, selected_id, "Field order dispatched", "DISPATCH", f"Assigned to {technician}", "Dispatcher")
                st.session_state.exceptions, st.session_state.decision_log = updated, log
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    elif order_status == "Dispatched":
        st.info(f"{row['work_order_id']} · Dispatched to {row['field_technician']}")
        st.caption("Simulate the technician returning evidence. A reviewer must approve it before billing.")
        previous_value = int(row["previous_reading"]) if pd.notna(row["previous_reading"]) else 0
        confirmed_reading = st.number_input("Field register reading", min_value=previous_value,
            max_value=int(knowledge["technical"]["rules"]["register_max"]),
            value=previous_value, step=1, key=f"reread-{selected_id}")
        field_note = st.text_input("Field observation", placeholder="For example: meter display checked on site")
        if st.button("Record field result"):
            try:
                updated = record_field_reread(exceptions, selected_id, confirmed_reading, field_note)
                log = log_event(st.session_state.decision_log, selected_id, "Field result received", "FIELD_RESULT", f"Reading: {confirmed_reading}. {field_note}", row["field_technician"])
                st.session_state.exceptions, st.session_state.decision_log = updated, log
                st.session_state.challenge_state.pop("billing_preview", None)
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    else:
        st.info(f"{row['work_order_id']} · Field result returned · Awaiting review")
        original_display = "Missing" if pd.isna(row["current_reading"]) else f"{row['current_reading']:,.0f}"
        original_col, field_col = st.columns(2)
        original_col.metric("Original received reading", original_display)
        field_col.metric("Field reading awaiting review", f"{row['field_reading']:,.0f}")
        st.write(f"**Field observation:** {row['field_note']}")
        st.caption("The original reading remains unchanged until you approve the result.")
        review_note = st.text_input("Reason for accepting or rejecting this result", key=f"approval-{selected_id}")
        approve_col, reject_col = st.columns(2)
        if approve_col.button("Approve field result", type="primary"):
            try:
                updated, updated_readings = approve_field_reread(exceptions, readings, selected_id, review_note)
                log = log_event(st.session_state.decision_log, selected_id, "Field result approved", "APPROVE_FIELD_RESULT", review_note, "Operations reviewer")
                st.session_state.exceptions, st.session_state.readings, st.session_state.decision_log = updated, updated_readings, log
                st.session_state.challenge_state.pop("billing_preview", None)
                st.rerun()
            except ValueError as error:
                st.error(str(error))
        if reject_col.button("Reject and request another reading"):
            try:
                rejected_value = row["field_reading"]
                rejected_observation = row["field_note"]
                updated = reject_field_reread(exceptions, selected_id, review_note)
                log = log_event(st.session_state.decision_log, selected_id, "Field result rejected", "REJECT_FIELD_RESULT", f"Reading {rejected_value}; observation: {rejected_observation}. Reason: {review_note}", "Operations reviewer")
                st.session_state.exceptions, st.session_state.decision_log = updated, log
                st.session_state.challenge_state.pop("billing_preview", None)
                st.rerun()
            except ValueError as error:
                st.error(str(error))

elif row["status"] == "Escalated":
    st.warning("This recommendation was rejected and escalated. A supervisor must record a reason and billing treatment.")
    treatment = st.selectbox("Supervisor billing treatment", ["HOLD", "RELEASE", "ESTIMATE"],
                             format_func=lambda value: {"HOLD": "Keep on hold", "RELEASE": "Release valid usage", "ESTIMATE": "Use historical estimate"}[value])
    supervisor_note = st.text_input("Supervisor evidence and reason")
    if st.button("Record supervisor decision"):
        try:
            st.session_state.exceptions = supervisor_decision(exceptions, selected_id, treatment, supervisor_note)
            st.session_state.decision_log = log_event(st.session_state.decision_log, selected_id,
                "Supervisor decision", treatment, supervisor_note, "Supervisor")
            st.session_state.challenge_state.pop("billing_preview", None)
            st.rerun()
        except ValueError as error:
            st.error(str(error))

if st.button("Ask Utilix about this exception"):
    st.session_state.selected_exception_id = selected_id
    st.switch_page("pages/7_Ask_Utilix.py")
st.page_link("pages/1_Exception_Queue.py", label="← Back to exception queue")
pending = prioritise_exceptions(exceptions[
    (exceptions["status"] == "Pending") & (exceptions["exception_id"] != selected_id)
])
if not pending.empty and st.button("Next pending exception"):
    st.session_state.selected_exception_id = pending.iloc[0]["exception_id"]
    st.rerun()
