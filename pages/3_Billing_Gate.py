"""Release only reviewed and validated readings to simulated billing."""

import streamlit as st

from engine.billing import build_billing_run, can_release
from engine.decisions import apply_decision
from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, money, require_cycle_loaded, show_logo


st.set_page_config(page_title="Billing Gate | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.title("Billing Gate")
st.subheader("Only validated data goes to billing.")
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
    st.caption("This demo shortcut accepts each pending recommendation. The human decision log is still updated.")
    if st.button("Simulate: resolve all pending with AI recommendation"):
        knowledge = load_knowledge()
        updated = st.session_state.exceptions
        log = st.session_state.decision_log
        pending_ids = updated.loc[updated["status"] == "Pending", "exception_id"].tolist()
        for exception_id in pending_ids:
            updated, log = apply_decision(
                updated, log, exception_id, "Accept", None, "Demo shortcut", knowledge
            )
        st.session_state.exceptions = updated
        st.session_state.decision_log = log
        st.session_state.challenge_state.pop("billing_preview", None)
        st.rerun()

if st.button("Release to billing", type="primary", disabled=not allowed):
    st.session_state.challenge_state["billing_preview"] = build_billing_run(
        st.session_state.readings, exceptions, st.session_state.customers, "2026-11"
    )

preview = st.session_state.challenge_state.get("billing_preview")
if allowed and preview is not None:
    billable, excluded = preview
    st.markdown("### Billing preview")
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
