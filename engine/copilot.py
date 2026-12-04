"""Offline knowledge retrieval and grounded answers for Ask Utilix."""

import re

from engine.llm import configured_provider


def build_index(knowledge):
    """Create ordered, searchable chunks from all local knowledge files."""
    chunks = []

    def add(source, text):
        text = text.strip()
        if text:
            chunks.append({"chunk_id": f"K{len(chunks) + 1:03d}", "source": source, "text": text})

    for section in re.split(r"(?m)(?=^## )", knowledge["domain_md"]):
        if section.strip():
            add("Glossary", section)
    process_text = knowledge["process_md"]
    for section in re.split(r"(?m)(?=^## )", process_text):
        if section.strip():
            add("Process", section)
    for exception_type, exception in knowledge["decision"]["exception_types"].items():
        for cause in exception["causes"]:
            add("Decision rules", f"{exception_type}: {cause['id']} — {cause['text']}")
        blocks = [exception.get("default", {})]
        blocks.extend(exception.get("subtypes", {}).values())
        for block in blocks:
            for action in block.get("actions", []):
                add("Decision rules", f"{exception_type}: {action['id']} — {action['label']}. Billing treatment: {action['bill_treatment']}.")
    for table_name, rows in knowledge["technical"]["data_dictionary"].items():
        for field in rows:
            add("Data dictionary", f"{table_name}.{field['field']} ({field['type']}), example {field['example']}.")
    for scenario in knowledge["scenarios"]:
        add("Learning scenarios", f"{scenario['id']} {scenario['title']}: {scenario['domain_note']} {scenario['explanation']}")
    return chunks


def _tokens(text):
    """Return lowercase word tokens for the lightweight fallback search."""
    return set(re.findall(r"[a-z0-9]+", str(text).lower()))


def retrieve(question, index, k=4):
    """Rank chunks with TF-IDF when available and deterministic keyword fallback."""
    if not index or k <= 0:
        return []
    words = _tokens(question)
    exact_glossary = [
        i for i, chunk in enumerate(index)
        if chunk["source"] == "Glossary"
        and any(
            chunk["text"].lower().startswith(f"## {term}")
            for term in words
        )
    ]
    scores = [0.0] * len(index)
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer

        documents = [chunk["text"] for chunk in index] + [question]
        matrix = TfidfVectorizer(stop_words="english").fit_transform(documents)
        values = (matrix[:-1] @ matrix[-1].T).toarray().ravel()
        scores = values.tolist()
    except (ImportError, ValueError):
        for i, chunk in enumerate(index):
            scores[i] = len(words & _tokens(chunk["text"]))
    for position in exact_glossary:
        scores[position] += 2.0
    order = sorted(range(len(index)), key=lambda i: (-scores[i], i))
    if not any(scores[i] > 0 for i in order):
        return []
    return [dict(index[i]) for i in order[:k] if scores[i] > 0]


_QUESTION_WORDS = {
    "a", "about", "an", "are", "can", "could", "define", "did", "do", "does",
    "explain", "for", "how", "i", "in", "is", "it", "me", "of", "on", "please",
    "should", "tell", "the", "to", "was", "what", "when", "where", "which",
    "who", "why", "with", "would", "you", "and", "between", "difference", "handle",
    "help", "same", "versus", "vs",
}


_UTILITY_TOPICS = {
    "ami", "amr", "billing", "cis", "consumption", "discom", "electricity",
    "exception", "feeder", "gateway", "grid", "interval", "kw", "kwh", "mdm",
    "mdms", "metering", "outage", "register", "rollover", "substation", "tariff",
    "transformer", "utilix", "utility", "vee", "voltage",
}
_PLURALS = {
    "accounts": "account", "bills": "bill", "cases": "case", "exceptions": "exception",
    "gateways": "gateway", "meters": "meter", "readings": "reading", "tariffs": "tariff",
}
_CASE_REFERENCE = re.compile(r"\b(?:MTR|EX|ACC)-\d+\b", re.IGNORECASE)
_CASE_FOLLOWUP = re.compile(
    r"\b(?:this (?:exception|case|reading)|check first|fresher verify this)\b",
    re.IGNORECASE,
)
_COACH_PROMPT = (
    "You are Utilix, a training coach for a beginner in electricity utility operations. "
    "Answer directly in plain English and give a practical example or next step when helpful. "
    "Prefer the supplied reference notes. You may add general utility concepts where useful, "
    "but distinguish general practice from facts about the Utilix prototype or selected case. "
    "Use only supplied facts for case details, prototype features, meter readings, tariffs, "
    "and billing decisions. Never invent a number or claim an action was taken. If an answer "
    "needs case details, explain what to open or what evidence to check. If a question is off "
    "topic, suggest a relevant utility question. Maximum 120 words. Humans make all decisions."
)


def _terms(text):
    words = _tokens(text) - _QUESTION_WORDS
    return {_PLURALS.get(word, word) for word in words}


def _case_context(question, exception_row, readings, knowledge):
    if exception_row is None:
        return None
    meter_id = str(exception_row.get("meter_id", "")).lower()
    case_refs = {match.lower() for match in _CASE_REFERENCE.findall(question)}
    case_refs_for_row = {meter_id, str(exception_row.get("exception_id", "")).lower(),
                         str(exception_row.get("account_id", "")).lower()}
    if (case_refs and case_refs.isdisjoint(case_refs_for_row)) or (
        not case_refs and not _CASE_FOLLOWUP.search(question)
    ):
        return None
    from engine.explain import explain

    return explain(exception_row, readings, knowledge)


def answer(question, knowledge, exception_row=None, readings=None):
    """Coach from local references, the selected case, and optional hosted guidance."""
    terms = _terms(question)
    index = build_index(knowledge)
    chunks = [
        chunk for chunk in retrieve(question, index, k=8)
        if terms and len(terms & _terms(chunk["text"])) >= min(2, len(terms))
    ]
    chunks.sort(
        key=lambda chunk: (
            len(terms & _terms(chunk["text"])),
            len(terms & _terms(chunk["text"].splitlines()[0])) if chunk["source"] in {"Glossary", "Process"} else 0,
        ),
        reverse=True,
    )
    chunks = chunks[:4]
    context = _case_context(question, exception_row, readings, knowledge)
    if _CASE_REFERENCE.search(question) and not context:
        return {
            "answer": "Open the matching flagged reading in **Exception Queue** and choose **Ask Utilix about this exception**. Then I can explain the flag, its billing impact, and what to check next.",
            "sources": [],
            "used_llm": False,
        }
    if not chunks and not context and _CASE_FOLLOWUP.search(question):
        chunks = [chunk for chunk in index if chunk["text"].startswith("## First checks")]

    sources = list(dict.fromkeys(chunk["source"] for chunk in chunks))
    case_facts = [context[field] for field in ("why", "impact", "next")] if context else []
    if context:
        sources.append("Selected exception")

    provider = configured_provider()
    if provider and (chunks or context or terms & _UTILITY_TOPICS):
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        import streamlit as st
        from engine.llm import generate, last_provider

        if get_script_run_ctx(suppress_warning=True) is None or st.session_state.get("use_llm", False):
            references = "\n\n".join(chunk["text"] for chunk in chunks) or "No local reference matched."
            case_notes = "\n".join(case_facts) or "No selected case applies."
            generated = generate(
                _COACH_PROMPT,
                f"Question: {question}\n\nReference notes:\n{references}\n\nSelected case facts:\n{case_notes}",
                max_tokens=220,
            )
            if generated:
                return {
                    "answer": generated,
                    "sources": sources or ["General utility guidance"],
                    "used_llm": True,
                    "provider": last_provider() or provider,
                }

    if context:
        text = "\n\n".join(case_facts)
        sources = ["Selected exception"]
    elif chunks:
        first = chunks[0]["text"]
        heading, separator, body = first.partition("\n")
        text = body if separator and heading.startswith("## ") else first
        sources = [chunks[0]["source"]]
    elif terms & _UTILITY_TOPICS:
        text = (
            "Start with the part of the job you want to understand. For a meter issue, "
            "check whether the reading arrived and whether it matches the meter, date, "
            "and usage history. For a billing issue, check whether the reading was "
            "validated and which account and tariff apply. Share the term or step you "
            "want to explore, or open **Knowledge** for the full workflow."
        )
        sources = ["Process"]
    else:
        text = (
            "Ask me about electricity utility work or how to use this simulator. "
            "Try **What is AMI?**, **How is a reading validated?**, or "
            "**What happens when an exception is put on hold?**"
        )
    return {"answer": text, "sources": sources, "used_llm": False}
