"""Browse practical case guidance, the glossary, workflow, and decision rules."""

import plotly.graph_objects as go
import pandas as pd
import streamlit as st

from engine.billing import tariff_bill
from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, money, show_logo


st.set_page_config(page_title="Knowledge | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.title("Knowledge")
st.write("Plain-language guidance for reviewing a reading and preparing it for billing.")
knowledge = load_knowledge()
search = st.text_input("Search the knowledge repository").strip().lower()
quick_guide = knowledge["quick_guide"]
quick_links = ["Rollover", "Zero usage", "Field re-read", "Hold bill"]
zero_usage = quick_guide["zero_usage"]
rollover_scenario = next(
    scenario for scenario in knowledge["scenarios"]
    if scenario["id"] == quick_guide["worked_example"]["scenario_id"]
)


def glossary_section(term):
    """Return one glossary heading and its explanation from domain knowledge."""
    for section in knowledge["domain_md"].split("\n## "):
        if section.strip().partition("\n")[0].lstrip("# ").strip().lower() == term.lower():
            return section.strip()
    return ""


references = {
    "Rollover": quick_guide["worked_example"]["title"] + str(rollover_scenario),
    "Zero usage": str(zero_usage) + glossary_section("Zero usage"),
    "Field re-read": (
        str(quick_guide["guides"][0]["do_next"])
        + glossary_section("Field re-read")
    ),
    "Hold bill": (
        str(quick_guide["guides"][2]["billing"])
        + glossary_section("Hold bill")
    ),
}


def render_worked_example():
    """Show the S3 rollover calculation using its scenario and configured limit."""
    example = quick_guide["worked_example"]
    scenario = next(
        scenario for scenario in knowledge["scenarios"]
        if scenario["id"] == example["scenario_id"]
    )
    previous = int(scenario["previous_reading"])
    current = int(scenario["current_reading"])
    register_max = int(knowledge["technical"]["rules"]["register_max"])
    simple_units = current - previous
    corrected_units = (register_max + 1 - previous) + current
    history = scenario["history"]
    average = sum(value for value in history if value is not None) / max(
        1, sum(value is not None for value in history)
    )

    st.markdown(f"#### {example['title']}")
    st.markdown(
        f"**Step A - Simple subtraction:** {current:,} - {previous:,} "
        f"= {simple_units:,} units, which looks negative, so the system flags it."
    )
    st.markdown(
        f"**Step B - With a confirmed rollover:** units = "
        f"({register_max:,} + 1 - {previous:,}) + {current:,} = "
        f"{corrected_units:,}."
    )
    st.markdown("**Step C - Verify before approving the correction:**")
    checks = example["verification_checks"]
    st.markdown(
        "\n".join(
            [
                f"- {checks[0]} ({previous:,} vs {register_max:,}).",
                f"- {checks[1]} ({current:,}).",
                f"- {checks[2]} ({corrected_units:,} units vs about {average:,.0f} usual units).",
                f"- {checks[3]}",
                f"- {checks[4]} (maximum {register_max:,}).",
            ]
        )
    )
    st.markdown(
        f"**Step D - Billing:** Bill {corrected_units:,} units after approval. "
        f"{example['billing_step']}"
    )
    figure = go.Figure(
        go.Bar(
            x=[f"Month {index}" for index in range(1, len(history) + 1)],
            y=[value if value is not None else 0 for value in history],
            marker_color="#D4CBFA",
        )
    )
    figure.add_hline(y=average, line_dash="dash", line_color="#2A1A80")
    figure.update_layout(
        title="S3 - previous 12 months of use",
        xaxis_title=None,
        yaxis_title="Units",
        height=240,
        showlegend=False,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=20, r=20, t=45, b=20),
    )
    st.plotly_chart(figure, width="stretch")


def quick_reference_content(label):
    """Return the matching one-click reference text and its supporting guidance."""
    if label == "Rollover":
        return
    if label == "Zero usage":
        zero = quick_guide["zero_usage"]
        st.markdown("#### Zero usage")
        st.write(zero["definition"])
        for heading, key in (
            ("What to check", "check"),
            ("What to do next", "do_next"),
            ("What happens to billing", "billing"),
        ):
            st.markdown(f"**{heading}**")
            st.markdown("\n".join(f"- {item}" for item in zero[key]))
        return
    section = glossary_section(label)
    if section:
        st.markdown(f"#### {label}")
        st.write("\n".join(section.splitlines()[1:]).strip())


tabs = st.tabs(
    ["Quick Guide", "Glossary", "Process", "Data dictionary", "Decision rules"]
)
with tabs[0]:
    link_columns = st.columns(4)
    for column, label in zip(link_columns, quick_links):
        if column.button(label, key=f"knowledge-quick-link-{label}"):
            st.session_state["knowledge_quick_guide_link"] = label

    selected_link = st.session_state.get("knowledge_quick_guide_link")
    if selected_link and (
        not search
        or search in selected_link.lower()
        or search in references[selected_link].lower()
        or search in glossary_section(selected_link).lower()
    ):
        with st.container(border=True):
            if selected_link == "Rollover":
                render_worked_example()
            else:
                quick_reference_content(selected_link)

    visible_guides = [
        guide for guide in quick_guide["guides"]
        if not search or search in str(guide).lower()
    ]
    for index, guide in enumerate(visible_guides):
        with st.expander(
            guide["title"],
            expanded=(
                selected_link is None
                and not search
                and index == 0
            ),
        ):
            st.markdown("**WHAT YOU SEE**")
            st.markdown("\n".join(f"- {item}" for item in guide["trainee_sees"]))
            st.markdown("**WHAT TO CHECK**")
            st.markdown("\n".join(f"- {item}" for item in guide["check"]))
            if guide.get("cause_table"):
                st.table(pd.DataFrame(guide["cause_table"]))
            if guide.get("hold_bill_when"):
                st.markdown("**When to justify holding the bill**")
                st.markdown(
                    "\n".join(f"- {item}" for item in guide["hold_bill_when"])
                )
            st.markdown("**WHAT TO DO NEXT**")
            st.markdown("\n".join(f"- {item}" for item in guide["do_next"]))
            st.markdown("**WHAT HAPPENS TO BILLING**")
            st.markdown("\n".join(f"- {item}" for item in guide["billing"]))
            if guide.get("note"):
                st.info(guide["note"])

    zero_usage = quick_guide["zero_usage"]
    if search and not visible_guides and not any(
        search in text.lower() for text in references.values()
    ):
        st.info("No quick-guide content matches that search.")

with tabs[1]:
    for section in knowledge["domain_md"].split("\n## "):
        if not section.strip():
            continue
        title, _, body = section.partition("\n")
        heading = title.lstrip("# ").strip()
        if search and search not in section.lower():
            continue
        with st.expander(heading):
            st.write(body.strip())
with tabs[2]:
    steps = [
        section for section in knowledge["process_md"].split("\n## ")
        if section.strip()
    ]
    for section in steps:
        if search and search not in section.lower():
            continue
        title, _, text = section.partition("\n")
        st.markdown(f"#### {title.lstrip('# ').strip()}")
        st.write(text.strip())
with tabs[3]:
    st.markdown("### Fields you will use most")
    examples = {
        "meter ID": "MTR-0264",
        "account ID": "ACC-0264",
        "reading date": "2026-11-30",
        "billing period": "2026-11",
        "units consumed": "215",
        "average usage": "190",
        "exception status": "Pending",
        "estimated bill": "₹1,455",
    }
    readings = st.session_state.get("readings")
    customers = st.session_state.get("customers")
    meters = st.session_state.get("meters")
    exceptions = st.session_state.get("exceptions")
    if (
        st.session_state.get("cycle_loaded")
        and readings is not None
        and not readings.empty
        and customers is not None
        and meters is not None
    ):
        period = str(readings["billing_period"].max())
        current = readings[readings["billing_period"] == period]
        if exceptions is not None and not exceptions.empty:
            flagged_ids = set(exceptions["meter_id"])
            clean = current[~current["meter_id"].isin(flagged_ids)]
        else:
            clean = current
        candidates = clean[
            clean["units_consumed"].notna()
            & (clean["units_consumed"] >= 0)
        ]
        if candidates.empty:
            candidates = current
        if not candidates.empty:
            reading = candidates.iloc[0]
            meter = meters[meters["meter_id"] == reading["meter_id"]].iloc[0]
            account_id = meter["account_id"]
            customer = customers[customers["account_id"] == account_id].iloc[0]
            history = readings[
                (readings["meter_id"] == reading["meter_id"])
                & (readings["billing_period"] < period)
            ].tail(12)
            history_units = pd.to_numeric(
                history["units_consumed"], errors="coerce"
            ).dropna()
            average = float(history_units.mean()) if not history_units.empty else 0.0
            matching_exception = (
                exceptions[exceptions["meter_id"] == reading["meter_id"]]
                if exceptions is not None and not exceptions.empty
                else pd.DataFrame()
            )
            status = (
                matching_exception.iloc[0]["status"]
                if not matching_exception.empty else "Clean"
            )
            units = reading["units_consumed"]
            bill_units = float(units) if pd.notna(units) and units >= 0 else average
            examples.update({
                "meter ID": str(reading["meter_id"]),
                "account ID": str(account_id),
                "reading date": str(reading["reading_date"]),
                "billing period": period,
                "units consumed": (
                    f"{float(units):,.0f}" if pd.notna(units) else "Not received"
                ),
                "average usage": f"{average:,.0f}",
                "exception status": str(status),
                "estimated bill": money(
                    tariff_bill(bill_units, customer["customer_type"])
                ),
            })

    field_help = {
        field["field"]: field["how_operator_uses_it"]
        for field in quick_guide["field_help"]
    }
    beginner_rows = [
        {
            "Field": field["field"],
            "Example (synthetic)": examples[field["field"]],
            "How the operator uses it": field_help[field["field"]],
        }
        for field in quick_guide["field_help"]
    ]
    beginner_frame = pd.DataFrame(beginner_rows)
    if search:
        beginner_frame = beginner_frame[beginner_frame.astype(str).apply(
            lambda column: column.str.lower().str.contains(search, na=False)
        ).any(axis=1)]
    st.dataframe(beginner_frame, hide_index=True, width="stretch")

    fresher_card_text = (
        "the idea a fresher needs most meter reading units consumed running total "
        "car odometer previous reading current reading 4210 4395 185"
    )
    if not search or search in fresher_card_text:
        st.markdown("### The idea a fresher needs most")
        st.info(
            "A meter reading is a running total, like a car's odometer. Units consumed "
            "are what the customer used this cycle: current reading minus previous reading."
        )
        st.caption(
            "Example: previous reading 4,210; current reading 4,395; "
            "units consumed = 185."
        )

    st.markdown("### Full data dictionary")
    dictionary = [
        {"Table": table, **field}
        for table, fields in knowledge["technical"]["data_dictionary"].items()
        for field in fields
    ]
    frame = pd.DataFrame(dictionary)
    if search:
        frame = frame[frame.astype(str).apply(
            lambda column: column.str.lower().str.contains(search, na=False)
        ).any(axis=1)]
    st.dataframe(frame.astype(str), hide_index=True, width="stretch")
with tabs[4]:
    rows = []
    for exception_type, definition in knowledge["decision"]["exception_types"].items():
        readable_type = definition["label"]
        blocks = [("Default", definition.get("default", {}))]
        blocks.extend(definition.get("subtypes", {}).items())
        for subtype, block in blocks:
            for cause in definition["causes"]:
                for action in block.get("actions", []):
                    rows.append({
                        "Exception type": readable_type,
                        "Cause": cause["text"],
                        "Action": action["label"],
                        "Billing treatment": {
                            "RELEASE": "Release",
                            "ESTIMATE": "Estimate",
                            "HOLD": "Hold",
                        }[action["bill_treatment"]],
                        "Subtype": {
                            "Default": "Standard case",
                            "CONSECUTIVE_MISSING": "Repeated missing readings",
                            "POSSIBLE_ROLLOVER": "Possible register rollover",
                            "POSSIBLE_METER_REPLACEMENT": "Possible meter replacement",
                            "READING_ERROR": "Possible entry error",
                            "SEASONAL_PATTERN_MATCH": "Matches seasonal use",
                        }.get(subtype, subtype),
                    })
    frame = pd.DataFrame(rows)
    if search:
        frame = frame[frame.astype(str).apply(
            lambda column: column.str.lower().str.contains(search, na=False)
        ).any(axis=1)]
    st.dataframe(frame.astype(str), hide_index=True, width="stretch")
