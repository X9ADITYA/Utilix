"""Release only reviewed and validated readings to simulated billing."""

import streamlit as st

from engine.billing import build_billing_run, can_release
from engine.decisions import apply_decision
from engine.knowledge import load_knowledge
from engine.reconciliation import new_reconciliation, receive_actual, review_actual
from engine.ui import apply_theme_css, money, require_cycle_loaded, show_logo


st.set_page_config(page_title="Billing Gate | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.title("Billing Gate")
st.caption("SIMULATION · Review how your decisions affect this billing run.")
st.subheader("Which accounts are ready for billing?")
st.info("Simulator policy: the run opens after every exception has been reviewed. Held and escalated accounts remain excluded. Actual utility policies can differ.")
exceptions = st.session_state.exceptions
counts = exceptions["status"].value_counts()
resolved = int(counts.get("Resolved", 0))
held = int(counts.get("Held", 0))
escalated = int(counts.get("Escalated", 0))
pending = int(counts.get("Pending", 0))
columns = st.columns(6)
for column, label, value in zip(
    columns,
    ["Total accounts", "Clean", "Resolved", "Held", "Escalated", "Pending"],
    [len(st.session_state.customers), len(st.session_state.customers) - len(exceptions),
     resolved, held, escalated, pending],
):
    column.metric(label, value)
allowed, reason = can_release(exceptions)
if allowed:
    st.success(reason)
else:
    st.warning(reason)

with st.expander("Demo shortcuts"):
    st.caption("This shortcut simulates accepting all pending rule recommendations. It skips individual review and is labelled as a demo action in the activity log.")
    if st.button("Demo: apply pending rule recommendations"):
        knowledge = load_knowledge()
        updated = st.session_state.exceptions
        log = st.session_state.decision_log
        pending_ids = updated.loc[updated["status"] == "Pending", "exception_id"].tolist()
        for exception_id in pending_ids:
            updated, log = apply_decision(
                updated, log, exception_id, "Accept", None, "Demo shortcut", knowledge,
                actor="Demo shortcut",
            )
        st.session_state.exceptions = updated
        st.session_state.decision_log = log
        st.session_state.challenge_state.pop("billing_preview", None)
        st.rerun()

if st.button("Release to billing", type="primary", disabled=not allowed):
    period = str(st.session_state.readings["billing_period"].max())
    st.session_state.challenge_state["billing_preview"] = build_billing_run(
        st.session_state.readings, exceptions, st.session_state.customers, period
    )

preview = st.session_state.challenge_state.get("billing_preview")
if allowed and preview is not None:
    billable, excluded = preview
    st.markdown("### Billing preview")
    st.caption("Synthetic amounts use the simulator's tariff. Estimated usage is labelled separately.")
    st.dataframe(billable, hide_index=True, width="stretch")
    st.markdown("### Excluded from this run")
    st.dataframe(excluded, hide_index=True, width="stretch")
    total = float(billable["estimated_bill"].sum()) if not billable.empty else 0
    summary = st.columns(3)
    summary[0].metric("Accounts billed", len(billable))
    summary[1].metric("Estimated billing", money(total))
    summary[2].metric("Accounts excluded", len(excluded))
    st.download_button(
        "Download billing run (CSV)",
        billable.to_csv(index=False).encode("utf-8"),
        file_name="utilix_billing_run.csv",
        mime="text/csv",
    )

    st.divider()
    st.subheader("Later actual reading: compare an estimate")
    st.caption("Training follow-up: a verified actual for the end of the same billing period arrives later. Compare it with the simulated estimate. This does not change an invoice or source reading.")
    estimated = billable[billable["exception_status"] == "Resolved (estimated)"]
    if estimated.empty:
        st.info("There are no estimated accounts in this simulated billing run. Choose an estimate during case review to practise this follow-up.")
    else:
        choices = {f"{item.account_id} · {item.meter_id}": item.meter_id for item in estimated.itertuples()}
        label = st.selectbox("Estimated account", list(choices))
        meter_id = choices[label]
        bill = estimated.loc[estimated["meter_id"] == meter_id].iloc[0]
        key = f"{bill['billing_period']}:{meter_id}"
        records = st.session_state.challenge_state.setdefault("reconciliation", {})
        source = st.session_state.readings.loc[
            (st.session_state.readings["meter_id"] == meter_id)
            & (st.session_state.readings["billing_period"] == bill["billing_period"])
        ].iloc[0]
        customer = st.session_state.customers.loc[
            st.session_state.customers["account_id"] == bill["account_id"]
        ].iloc[0]
        if key not in records:
            records[key] = new_reconciliation(bill, source, customer["customer_type"])
        case = records[key]
        st.write(f"**Status:** {case['status']} · **Estimated usage:** {case['estimated_units']:,.1f} kWh · **Simulated bill:** {money(case['estimated_bill'])}")
        st.caption(f"Original reading source: {case['original_source']} · Status: {case['original_status']}")
        if case["status"] in ("Awaiting actual", "Rejected"):
            actual = st.number_input("Later actual register reading", min_value=float(case["previous_reading"]),
                                     max_value=99999.0, value=float(case["previous_reading"]), step=1.0,
                                     key=f"actual-{key}")
            actual_source = st.selectbox("Actual reading source", ["Field re-read", "Smart meter", "Customer read"], key=f"source-{key}")
            actual_note = st.text_input("Reading observation", key=f"actual-note-{key}")
            if st.button("Record actual for review"):
                try:
                    records[key] = receive_actual(case, actual, actual_source, actual_note)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
        if case["status"] in ("Awaiting review", "Approved"):
            left, middle, right = st.columns(3)
            left.metric("Actual usage", f"{case['actual_units']:,.1f} kWh")
            middle.metric("Usage difference", f"{case['usage_delta']:+,.1f} kWh")
            right.metric("Illustrative bill difference", money(case["illustrative_bill_delta"]))
            st.caption("Difference = illustrative bill for actual usage minus the simulated estimated bill; a negative amount is a potential credit. This is not an invoice or an automatic adjustment.")
        if case["status"] == "Awaiting review":
            review_note = st.text_input("Review reason", key=f"actual-review-{key}")
            approve, reject = st.columns(2)
            if approve.button("Approve actual comparison"):
                try:
                    records[key] = review_actual(case, True, review_note)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
            if reject.button("Reject actual reading"):
                try:
                    records[key] = review_actual(case, False, review_note)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
        if case["history"]:
            with st.expander("Actual reading review history"):
                for event in case["history"]:
                    st.write(f"**{event['event']}** · {event['actor']} · {event['timestamp']}")
                    st.caption(event["note"])
