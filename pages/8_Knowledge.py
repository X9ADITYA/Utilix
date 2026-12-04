"""Browse the glossary, workflow, data dictionary, and decision rules."""

import pandas as pd
import streamlit as st

from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, show_logo


st.set_page_config(page_title="Knowledge | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.title("Knowledge")
st.write("The local knowledge behind the Utilix workflow.")
knowledge = load_knowledge()
search = st.text_input("Search the knowledge repository").strip().lower()
glossary_tab, process_tab, data_tab, decisions_tab = st.tabs(
    ["Glossary", "Process", "Data dictionary", "Decision rules"]
)
with glossary_tab:
    sections = knowledge["domain_md"].split("\n## ")
    for section in sections:
        if not section.strip():
            continue
        title, _, body = section.partition("\n")
        heading = title.lstrip("# ").strip()
        if search and search not in section.lower():
            continue
        with st.expander(heading):
            st.write(body.strip())
with process_tab:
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
with data_tab:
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
with decisions_tab:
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
