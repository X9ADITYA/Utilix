"""Explore utility topics and practical reference material."""

import json
from pathlib import Path
import plotly.graph_objects as go
import pandas as pd
import streamlit as st

from engine.billing import tariff_bill
from engine.copilot import answer
from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, money, show_coach, show_logo


st.set_page_config(page_title="Knowledge Hub | Utilix", layout="wide")
apply_theme_css()
show_logo()
knowledge = load_knowledge()
intro_column, coach_column = st.columns([2.5, 1], gap="large")
with intro_column:
    st.caption("EXPERIENTIAL UTILITY WORK TRAINING")
    st.title("Knowledge & workflow")
    st.write("Learn the ideas behind the work, follow a reading through the process, then practise the decisions yourself.")
    st.caption("Examples, customers and policies in Utilix are synthetic training material.")
with coach_column:
    show_coach(thinking=bool(st.session_state.get("hub_coach_answer")))
    with st.container(border=True):
        st.markdown("#### ✦ Your learning coach")
        st.caption("Ask about the topic you are exploring.")
        with st.form("hub_coach_form", clear_on_submit=True):
            coach_question = st.text_input("Your question", placeholder="What is a meter rollover?", label_visibility="collapsed")
            coach_submit = st.form_submit_button("Ask", width="stretch")
        if coach_submit and coach_question.strip():
            topic_context = next((item for item in knowledge["topics"]
                                  if item["id"] == st.session_state.get("knowledge_topic")), None)
            st.session_state["hub_coach_answer"] = answer(coach_question, knowledge, topic=topic_context)
            st.session_state["hub_coach_question"] = coach_question
        if st.session_state.get("hub_coach_answer"):
            st.caption(st.session_state["hub_coach_question"])
            reply = st.session_state["hub_coach_answer"]
            st.write(reply["answer"])
            st.caption("Answer wording: " + (reply.get("provider") or "local knowledge"))
            if reply.get("sources"):
                st.caption("Sources: " + ", ".join(reply["sources"]))
        st.markdown("[Open full conversation →](./Ask_Utilix)")

st.subheader("Follow the meter-to-bill process")
with (Path(__file__).resolve().parents[1] / "knowledge" / "workflow_map.json").open(encoding="utf-8") as file:
    workflow = json.load(file)
st.caption("Choose a step to see the people, information and handoff. " + workflow["disclaimer"])
flow = workflow["stages"]
flow_columns = st.columns(4)
for column, stage in zip(flow_columns, flow):
    label = stage["label"]
    if column.button(label, key=f"knowledge_flow_{label}", width="stretch"):
        st.session_state["knowledge_flow_step"] = label
chosen_step = next((item for item in flow if item["label"] == st.session_state.get("knowledge_flow_step")), flow[0])
with st.container(border=True):
    st.markdown(f"**{chosen_step['title']}**  ·  {chosen_step['summary']}")
    input_col, owner_col, output_col, handoff_col = st.columns(4)
    for column, title, field in zip((input_col, owner_col, output_col, handoff_col),
                                     ("Input", "Who or what acts", "Output", "Next handoff"),
                                     ("input", "owner", "output", "handoff")):
        with column:
            st.markdown(f"**{title}**")
            st.write(chosen_step[field])
    st.markdown(f"[Read more: {chosen_step['source_label']}]({chosen_step['source_url']})")
    stage_glossary = {
        "1 · Meter reading": ["Meter register", "Service point and account", "Smart meter"],
        "2 · Validate": ["VEE", "MDMS", "Exception"],
        "3 · Review": ["Field re-read", "Hold bill", "Rollover"],
        "4 · Billing": ["Billing cycle", "Tariff slab", "Estimated bill"],
    }
    with st.expander("Terms used in this step"):
        for term in stage_glossary[chosen_step["label"]]:
            section = next((part.strip() for part in knowledge["domain_md"].split("\n## ")
                            if part.strip().partition("\n")[0].lstrip("# ").strip().lower() == term.lower()), "")
            if section:
                _, _, body = section.partition("\n")
                st.markdown(f"**{term}:** {body.strip()}")
    if st.button("Explore this step", key="open_flow_topic"):
        st.session_state["knowledge_topic"] = chosen_step["topic"]
        st.rerun()

with st.expander("Which systems and devices are involved?"):
    st.write("Different utilities group these functions differently. This shows common connections, not a specific vendor's private architecture.")
    platform = {
        "Meter and service point": "The meter measures electricity at a service point. The meter can be replaced while the physical service point remains.",
        "Communications and head-end": "AMI communications send data from communicating meters; some networks use collectors or gateways. A head-end system manages meter communications and incoming measurements.",
        "MDMS · Meter data": "Meter data management stores and processes measurements. VEE checks values, applies approved estimation and records edits before usage is prepared for downstream systems.",
        "CIS · Customer and billing": "The customer information system holds account and billing details and uses eligible consumption with the correct tariff.",
        "Field work": "A service request may go to a field team or field management system. The returned evidence supports the operations review; a visit is not needed for every exception.",
    }
    selected_system = st.selectbox("Explore a device, system or team", list(platform))
    st.info(platform[selected_system])
    st.markdown("[Oracle: meter data management overview](https://docs.oracle.com/en/industries/utilities/rate-cloud/2610/rcs-user-guides/x1_c2moverivew_mdm_overview.html) · [Oracle: field activities](https://docs.oracle.com/en/industries/energy-water/customer-care-billing/23a/ccbcs-user-guides/Topics/C1_BP04FieldWork_How_Are_Field_Activities_Created_.html) · [Itron: functional training](https://na.itron.com/w/itron-enterprise-edition-functional-basics-training)")

search = st.text_input("Search topics, terms and guides", placeholder="Try 'missing reading' or 'billing'").strip().lower()

with (Path(__file__).resolve().parents[1] / "knowledge" / "topics.json").open(encoding="utf-8") as file:
    topics = json.load(file)

st.subheader("Explore a topic")
matching_topics = [topic for topic in topics if not search or search in json.dumps(topic, ensure_ascii=False).lower()]
if not matching_topics:
    st.info("No topics match that search. Try a shorter term, or browse the reference guides below.")
else:
    for start in range(0, len(matching_topics), 3):
        columns = st.columns(3)
        for column, topic in zip(columns, matching_topics[start:start + 3]):
            with column:
                with st.container(border=True):
                    st.markdown(f"**{topic['title']}**")
                    st.caption(topic["summary"])
                    if st.button("Explore topic", key=f"topic-{topic['id']}", width="stretch"):
                        st.session_state["knowledge_topic"] = topic["id"]

selected_topic = next(
    (topic for topic in topics if topic["id"] == st.session_state.get("knowledge_topic")),
    None,
)
if selected_topic:
    with st.container(border=True):
        st.subheader(selected_topic["title"])
        st.write(selected_topic["intro"])
        for section in selected_topic["sections"]:
            st.markdown(f"**{section['heading']}**")
            st.write(section["text"])
        st.info("**Example:** " + selected_topic["example"])
        st.markdown(f"Further reading: [{selected_topic['source_label']}]({selected_topic['source_url']})")
        st.page_link("pages/5_Learning_Mode.py", label="Practise with a scenario", icon="🎯")
        st.page_link("pages/7_Ask_Utilix.py", label="Ask Utilix about this topic", icon="💬")

st.divider()
st.subheader("Reference guides")
st.caption("Look up a term, field or decision when you need more detail.")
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
    st.caption("These are Utilix's synthetic training fields, not a vendor API or a production system schema.")
    field_descriptions = {
        "customer_id": "Synthetic identity of the customer.",
        "account_id": "Billing account linked to the customer, service point and applicable tariff.",
        "service_point_id": "Synthetic physical service location; a replacement meter can share the same service point.",
        "customer_type": "Training category used to choose the simulated tariff.",
        "zone": "Synthetic geographic grouping used for context.",
        "tariff_category": "Label for the simulated account tariff.",
        "meter_id": "Identifier linking a measurement to the meter and service point.",
        "meter_type": "Synthetic device classification, such as a smart meter.",
        "install_date": "Meter installation date; check this when investigating replacements.",
        "register_max": "Largest register value before rollover for this training meter.",
        "billing_period": "Cycle for which consumption is calculated.",
        "reading_date": "Scheduled date of the current cycle's reading.",
        "reading_source": "Simulated source, such as a smart meter or field read.",
        "reading_status": "Whether this synthetic cycle's value was received or is missing.",
        "previous_reading": "Cumulative register at the start of the period.",
        "current_reading": "Received cumulative register at the end of the period, or null if missing.",
        "units_consumed": "Calculated use; requires special handling for replacement or rollover.",
        "units_billed": "Usage selected for the simulated billing calculation.",
        "estimated_bill": "Projected simulated charge, not a real customer invoice.",
        "exception_status": "Whether the training case is clean, pending, held or resolved.",
        "true_exception": "Training-only planted anomaly label used for scoring, not a detector result.",
        "true_subtype": "Training-only scenario subtype label used for scoring.",
        "service_type": "Type of utility service in this synthetic dataset.",
    }
    units = {"previous_reading": "kWh register", "current_reading": "kWh register",
             "units_consumed": "kWh", "units_billed": "kWh", "register_max": "register units",
             "estimated_bill": "INR (simulated)"}
    origins = {"customers": "Synthetic customer dataset", "service_points": "Synthetic service-point dataset",
               "meters": "Synthetic meter dataset", "readings": "Synthetic reading intake",
               "billing": "Simulated billing calculation", "truth": "Training-only scenario labels"}
    dictionary = [
        {"Table": table, "Field": field["field"], "Meaning": field_descriptions.get(field["field"], "Training field."),
         "Type": field["type"], "Unit": units.get(field["field"], "—"),
         "Example": field["example"], "Source": origins.get(table, "Synthetic dataset")}
        for table, fields in knowledge["technical"]["data_dictionary"].items()
        for field in fields
    ]
    frame = pd.DataFrame(dictionary)
    if search:
        frame = frame[frame.astype(str).apply(
            lambda column: column.str.lower().str.contains(search, na=False)
        ).any(axis=1)]
    st.dataframe(frame.astype(str), hide_index=True, width="stretch")
    with st.expander("See an example reading record"):
        st.caption("Illustrative Utilix JSON only; this is not a documented external API.")
        st.json({"meter_id": "MTR-0001", "service_point_id": "SP-0001", "billing_period": "2026-11",
                 "reading_date": "2026-11-30", "reading_source": "Smart meter", "previous_reading": 45210,
                 "current_reading": 45390, "units_consumed": 180})
    with st.expander("See the simulated tariffs used by the billing gate"):
        st.caption("Illustrative training tariff, not an actual utility schedule. The fixed charge is added once per cycle.")
        for customer_type in ("Residential", "Commercial"):
            tariff = knowledge["technical"]["tariffs"][customer_type]
            st.markdown(f"**{customer_type}** · fixed charge {money(tariff['fixed_charge'])}")
            st.dataframe(pd.DataFrame([
                {"Usage from (kWh)": slab["from"], "Usage to (kWh)": slab["to"] if slab["to"] is not None else "above",
                 "Rate (₹/kWh)": slab["rate"]} for slab in tariff["slabs"]
            ]), hide_index=True, width="stretch")
        st.write(f"Worked example: 180 residential kWh = {money(tariff_bill(180, 'Residential'))} under these simulated slabs, including the fixed charge.")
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
