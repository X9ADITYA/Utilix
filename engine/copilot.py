"""Offline knowledge retrieval and grounded answers for Ask Utilix."""

import os
import re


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


def answer(question, knowledge, exception_row=None, readings=None):
    """Answer from retrieved local facts and optional selected-exception facts."""
    index = build_index(knowledge)
    chunks = retrieve(question, index, k=4)
    context_explanation = None
    if exception_row is not None:
        from engine.explain import explain

        context_explanation = explain(exception_row, readings, knowledge)
    sources = list(dict.fromkeys(chunk["source"] for chunk in chunks))
    system = (
        "You are Utilix, an assistant for a utility digital operations team. "
        "Answer ONLY from the facts and knowledge provided. Never invent numbers. "
        "If the answer is not in the provided material say: I don't have that in the "
        "Utilix knowledge base. Maximum 120 words. You only advise; humans decide."
    )
    if chunks or context_explanation:
        facts = "\n".join(chunk["text"] for chunk in chunks)
        if context_explanation:
            facts += (
                f"\nException explanation: {context_explanation['why']} "
                f"{context_explanation['impact']} {context_explanation['next']}"
            )
            sources.append("Selected exception")
        use_llm = bool(os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY"))
        if use_llm:
            from streamlit.runtime.scriptrunner import get_script_run_ctx
            import streamlit as st

            if get_script_run_ctx(suppress_warning=True) is not None:
                use_llm = bool(st.session_state.get("use_llm", False))
        generated = None
        if use_llm:
            from engine.llm import generate

            generated = generate(system, f"Question: {question}\n\nFacts:\n{facts}", max_tokens=180)
        if generated:
            text = " ".join(generated.split()[:120])
            return {"answer": text, "sources": sources, "used_llm": True}
        answer_parts = []
        if context_explanation:
            answer_parts.extend([
                context_explanation["why"],
                context_explanation["impact"],
                context_explanation["next"],
            ])
        elif chunks:
            answer_parts = [chunks[0]["text"]]
            if len(chunks) > 1:
                answer_parts.append(chunks[1]["text"])
        return {
            "answer": " ".join(" ".join(answer_parts).split()[:120]),
            "sources": sources,
            "used_llm": False,
        }
    return {
        "answer": "I don't have that in the Utilix knowledge base.",
        "sources": [],
        "used_llm": False,
    }
