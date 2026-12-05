"""Filter and prioritise exceptions waiting for human review."""

from html import escape

import pandas as pd
import streamlit as st

from engine.ui import (
    apply_theme_css,
    prioritise_exceptions,
    require_cycle_loaded,
    severity_badge,
    show_logo,
    status_badge,
)


st.set_page_config(page_title="Exception Queue | Utilix", layout="wide")
apply_theme_css()
show_logo()
require_cycle_loaded()
st.title("Exception Queue")
st.caption("SIMULATION · Your operations workspace")
st.write("Readings that need a human decision appear here. A high-priority flag signals potential impact, not a confirmed fault.")
st.info("Choose a case below to inspect the evidence, decide on the next step, and see the billing effect.")
exceptions = st.session_state.exceptions.copy()

type_labels = {
    "MISSING_READING": "Missing reading",
    "NEGATIVE_CONSUMPTION": "Negative use",
    "ABNORMAL_SPIKE": "Unusually high use",
}
type_values = ["All"] + sorted(exceptions["exception_type"].dropna().unique().tolist())
severity_values = ["All", "High", "Medium", "Low"]
status_values = ["All", "Pending", "Resolved", "Held", "Escalated"]
zones = ["All"] + sorted(exceptions["zone"].dropna().unique().tolist())
filters = st.columns(5)
saved_filters = st.session_state.setdefault("queue_filters", {})
def filter_index(values, key):
    return values.index(saved_filters.get(key)) if saved_filters.get(key) in values else 0

selected_type = filters[0].selectbox(
    "Reading type",
    type_values,
    index=filter_index(type_values, "type"),
    format_func=lambda value: "All" if value == "All" else type_labels[value],
)
selected_severity = filters[1].selectbox("Severity", severity_values, index=filter_index(severity_values, "severity"))
selected_status = filters[2].selectbox("Status", status_values, index=filter_index(status_values, "status"))
selected_zone = filters[3].selectbox("Zone", zones, index=filter_index(zones, "zone"))
meter_search = filters[4].text_input("Search meter or account", value=saved_filters.get("search", ""))
saved_filters.update({"type": selected_type, "severity": selected_severity,
                      "status": selected_status, "zone": selected_zone, "search": meter_search})

status_columns = st.columns(4)
for column, status in zip(status_columns, status_values[1:]):
    column.metric(status, int((exceptions["status"] == status).sum()))
filtered = exceptions.copy()
if selected_type != "All":
    filtered = filtered[filtered["exception_type"] == selected_type]
if selected_severity != "All":
    filtered = filtered[filtered["severity"] == selected_severity]
if selected_status != "All":
    filtered = filtered[filtered["status"] == selected_status]
if selected_zone != "All":
    filtered = filtered[filtered["zone"] == selected_zone]
if meter_search:
    matches_meter = filtered["meter_id"].str.contains(meter_search, case=False, na=False, regex=False)
    matches_account = filtered["account_id"].str.contains(meter_search, case=False, na=False, regex=False)
    filtered = filtered[matches_meter | matches_account]
filtered = prioritise_exceptions(filtered)
st.caption(f"Showing {len(filtered)} of {len(exceptions)} exceptions · Impact is an estimate based on the training tariff.")
table_rows = []
for _, item in filtered.iterrows():
    reading_type = {
        "MISSING_READING": "Missing reading",
        "NEGATIVE_CONSUMPTION": "Negative use",
        "ABNORMAL_SPIKE": "Unusually high use",
    }[item["exception_type"]]
    subtype = {
        "POSSIBLE_ROLLOVER": "Possible register rollover",
        "POSSIBLE_METER_REPLACEMENT": "Possible meter replacement",
        "READING_ERROR": "Possible entry error",
        "SEASONAL_PATTERN_MATCH": "Matches seasonal use",
    }.get(item["subtype"], "")
    values = [
        item["exception_id"],
        item["meter_id"],
        item["account_id"],
        reading_type + (f" · {subtype}" if subtype else ""),
        severity_badge(item["severity"]),
        "—" if pd.isna(item["units_consumed"]) else f"{item['units_consumed']:,.0f}",
        f"{item['avg_units']:,.0f}",
        f"₹{item['estimated_impact_inr']:,.0f}",
        status_badge(item["status"]),
    ]
    cells = "".join(
        f"<td>{value if index in (4, 8) else escape(str(value))}</td>"
        for index, value in enumerate(values)
    )
    table_rows.append(f"<tr>{cells}</tr>")
table_html = (
    "<table class='exception-table'><thead><tr>"
    "<th>Exception</th><th>Meter</th><th>Account</th><th>Reading type</th><th>Severity</th>"
    "<th>Units</th><th>Average</th><th>Impact</th><th>Status</th>"
    "</tr></thead><tbody>" + "".join(table_rows) + "</tbody></table>"
)
st.markdown(
    "<style>.exception-table{width:100%;border-collapse:collapse}"
    ".exception-table th,.exception-table td{padding:10px 8px;text-align:left;"
    "border-bottom:1px solid #D4CBFA;color:#171044}"
    ".exception-table th{background:#EFEBFF}</style>" + table_html,
    unsafe_allow_html=True,
)
if not filtered.empty:
    case_labels = {
        item.exception_id: f"{item.meter_id} · {type_labels[item.exception_type]} · {item.severity}"
        for item in filtered.itertuples()
    }
    selected_id = st.selectbox("Open an exception", list(case_labels), format_func=case_labels.get)
    if st.button("Open detail", type="primary"):
        st.session_state.selected_exception_id = selected_id
        st.switch_page("pages/2_Exception_Detail.py")
