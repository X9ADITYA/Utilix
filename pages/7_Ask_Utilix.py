"""Ask questions grounded in the local Utilix knowledge repository."""

import os
import re

import streamlit as st

from engine.copilot import answer
from engine.knowledge import load_knowledge
from engine.ui import apply_theme_css, show_logo


st.set_page_config(page_title="Ask Utilix | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.title("Ask Utilix")
st.write("Ask about meter readings, exceptions, and the billing process.")
history = st.session_state.chat_history
selected = None
if "selected_exception_id" in st.session_state and st.session_state.selected_exception_id:
    selected = st.session_state.exceptions[
        st.session_state.exceptions["exception_id"] == st.session_state.selected_exception_id
    ]
    if not selected.empty:
        st.info(f"Selected exception: {selected.iloc[0]['exception_id']} · {selected.iloc[0]['meter_id']}")
is_configured = bool(os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY"))
st.caption(f"AI rewrite: {'on' if st.session_state.use_llm and is_configured else 'off'}")
if not is_configured:
    st.caption("No AI key configured. Answers use the local knowledge base.")
st.caption("Utilix advises. People decide.")

suggestions = [
    "Why was this exception flagged?",
    "What is a rollover?",
    "What should I check first?",
    "How would a fresher verify this?",
]
suggestion_columns = st.columns(4)
for column, question in zip(suggestion_columns, suggestions):
    if column.button(question):
        history.append({"role": "user", "content": question})
        result = answer(
            question,
            load_knowledge(),
            selected.iloc[0] if selected is not None and not selected.empty else None,
            st.session_state.readings if selected is not None and not selected.empty else None,
        )
        history.append({"role": "assistant", **result})
        st.rerun()

for item in history:
    with st.chat_message(item["role"]):
        st.write(item["content"] if item["role"] == "user" else item["answer"])
        if item["role"] == "assistant":
            st.caption("Sources: " + (", ".join(item["sources"]) if item["sources"] else "None"))
question = st.chat_input("Ask a question")
if question:
    history.append({"role": "user", "content": question})
    selected_id = st.session_state.get("selected_exception_id")
    selected = st.session_state.exceptions[
        st.session_state.exceptions["exception_id"] == selected_id
    ] if selected_id and st.session_state.get("cycle_loaded") else None
    exception_row = selected.iloc[0] if selected is not None and not selected.empty else None
    meter_match = re.search(r"\bMTR-\d+\b", question, re.IGNORECASE)
    if (
        exception_row is None
        and meter_match
        and st.session_state.get("cycle_loaded")
    ):
        matching = st.session_state.exceptions[
            st.session_state.exceptions["meter_id"].str.upper()
            == meter_match.group(0).upper()
        ]
        if not matching.empty:
            exception_row = matching.iloc[0]
    result = answer(
        question, load_knowledge(), exception_row,
        st.session_state.readings if exception_row is not None else None,
    )
    history.append({"role": "assistant", **result})
    st.rerun()
if st.button("Clear chat"):
    st.session_state.chat_history = []
    st.rerun()
