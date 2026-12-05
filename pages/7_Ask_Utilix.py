"""Ask questions grounded in the local Utilix knowledge repository."""

import re

import streamlit as st

from engine.copilot import answer
from engine.knowledge import load_knowledge
from engine.llm import configured_provider
from engine.ui import apply_theme_css, show_logo


st.set_page_config(page_title="Ask Utilix | Utilix", layout="wide")
apply_theme_css()
show_logo()
st.title("Ask Utilix")
st.write("Your utility learning companion. Ask a question, unpack a term, or investigate the case you are working on.")
history = st.session_state.chat_history
exceptions = st.session_state.get("exceptions") if st.session_state.cycle_loaded else None
selected_id = st.session_state.selected_exception_id
selected = None
if exceptions is not None and selected_id:
    rows = exceptions[exceptions["exception_id"] == selected_id]
    if not rows.empty:
        selected = rows.iloc[0]
knowledge = load_knowledge()
topic = next((item for item in knowledge.get("topics", [])
              if item["id"] == st.session_state.get("knowledge_topic")), None)
context_options = ["General question"]
if selected is not None:
    context_options.append("Selected case")
if topic is not None:
    context_options.append("Knowledge Hub topic")
default_context = "Selected case" if selected is not None else (
    "Knowledge Hub topic" if topic is not None else "General question"
)
context_choice = st.radio("What are we discussing?", context_options,
                          index=context_options.index(default_context), horizontal=True)
if context_choice == "Selected case":
    st.info(f"Using synthetic case {selected['exception_id']} · {selected['meter_id']}. Your decision remains your own.")
else:
    selected = None
if context_choice == "Knowledge Hub topic":
    st.info(f"Using Knowledge Hub topic: {topic['title']}")
else:
    topic = None

provider = configured_provider() if st.session_state.use_llm else None
st.caption(f"Optional hosted AI: {provider}" if provider else "Using the local knowledge repository.")
st.caption("Utilix advises. People decide.")


def ask(question):
    row = selected
    reference = re.search(r"\b(MTR|EX|ACC)-\d+\b", question, re.IGNORECASE)
    if reference and exceptions is not None:
        field = {"MTR": "meter_id", "EX": "exception_id", "ACC": "account_id"}[reference[1].upper()]
        matches = exceptions[exceptions[field].str.upper() == reference[0].upper()]
        row = matches.iloc[0] if len(matches) == 1 else None
    result = answer(
        question, knowledge, row,
        st.session_state.readings if row is not None else None,
        topic=topic,
    )
    history.extend([{"role": "user", "content": question}, {"role": "assistant", **result}])
    st.rerun()


suggestions = [
    "What is a rollover?",
    "What is AMI?",
    "Is zero usage the same as a missing reading?",
    "How do I start a case?",
] if selected is None and topic is None else [
    "Why was this exception flagged?",
    "What should I check first?",
    "What is a rollover?",
    "What is VEE?",
] if selected is not None else [
    "Explain this topic simply", "Why does this matter?",
    "What happens next?", "Give me an example of this",
]
for column, question in zip(st.columns(4), suggestions):
    if column.button(question):
        ask(question)

for item in history:
    with st.chat_message(item["role"]):
        st.write(item["content"] if item["role"] == "user" else item["answer"])
        if item["role"] == "assistant":
            wording = item.get("provider") or "local"
            st.caption(f"Answer wording: {wording}")
            if item["sources"]:
                st.caption("Sources: " + ", ".join(item["sources"]))
                for source in item["sources"]:
                    match = next((entry for entry in knowledge.get("topics", [])
                                  if source == f"Knowledge Hub: {entry['title']}"), None)
                    if match:
                        st.markdown(f"[Read source: {match['source_label']}]({match['source_url']})")
question = st.chat_input("Ask a meter-to-bill question")
if question:
    ask(question)
if st.button("Clear chat"):
    st.session_state.chat_history = []
    st.rerun()
