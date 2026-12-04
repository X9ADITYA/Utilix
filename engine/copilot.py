"""Offline knowledge retrieval and grounded answers for Ask Utilix."""

import os
import re


GUIDE_TITLES = (
    "Guide 1: Missing reading",
    "Guide 2: Negative consumption",
    "Guide 3: Usage spike",
)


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
    quick_guide = knowledge.get("quick_guide", {})
    for guide in quick_guide.get("guides", []):
        sections = [
            f"{guide['title']}",
            "WHAT YOU SEE: " + " ".join(guide["trainee_sees"]),
            "WHAT TO CHECK: " + " ".join(guide["check"]),
        ]
        if guide.get("cause_table"):
            sections.extend(
                f"{row['cause']}: Evidence: {row['evidence']} Action: {row['action']}"
                for row in guide["cause_table"]
            )
        sections.extend([
            "WHAT TO DO NEXT: " + " ".join(guide["do_next"]),
            "WHAT HAPPENS TO BILLING: " + " ".join(guide["billing"]),
        ])
        if guide.get("hold_bill_when"):
            sections.append("When to justify holding the bill: " + " ".join(guide["hold_bill_when"]))
        if guide.get("note"):
            sections.append(guide["note"])
        if guide.get("zero_usage"):
            zero = guide["zero_usage"]
            sections.extend([
                "Zero usage: " + zero["definition"],
                "Zero usage checks: " + " ".join(zero["check"]),
                "Zero usage next step: " + " ".join(zero["do_next"]),
                "Zero usage billing: " + " ".join(zero["billing"]),
            ])
        add(guide["title"], "\n".join(sections))

    worked_example = quick_guide.get("worked_example")
    if worked_example:
        scenario = next(
            item for item in knowledge["scenarios"]
            if item["id"] == worked_example["scenario_id"]
        )
        previous = int(scenario["previous_reading"])
        current = int(scenario["current_reading"])
        register_max = int(knowledge["technical"]["rules"]["register_max"])
        corrected = (register_max + 1 - previous) + current
        average = sum(
            value for value in scenario["history"] if value is not None
        ) / max(1, sum(value is not None for value in scenario["history"]))
        add(
            GUIDE_TITLES[1],
            f"{worked_example['title']}. Scenario {scenario['id']}: previous reading "
            f"{previous:,}, current reading {current:,}, register maximum "
            f"{register_max:,}. Simple subtraction is {current - previous:,} units. "
            f"With a confirmed rollover, ({register_max:,} + 1 - {previous:,}) + "
            f"{current:,} = {corrected:,} units. The 12-month average is about "
            f"{average:,.0f} units. Verify the readings, register size, and absence "
            f"of a meter replacement before approving. Bill corrected units after "
            "human approval.",
        )

    glossary_source = {
        "rollover": GUIDE_TITLES[1],
        "zero usage": GUIDE_TITLES[0],
        "field re-read": GUIDE_TITLES[0],
        "hold bill": GUIDE_TITLES[2],
    }
    for section in re.split(r"(?m)(?=^## )", knowledge["domain_md"]):
        heading = section.partition("\n")[0].lstrip("# ").strip().lower()
        if heading in glossary_source:
            add(glossary_source[heading], section)

    for field in quick_guide.get("field_help", []):
        add(
            "Data dictionary",
            f"{field['field']}: {field['how_operator_uses_it']}",
        )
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
    question_lower = str(question).lower()
    guide_boosts = {}
    if "rollover" in question_lower:
        guide_boosts[GUIDE_TITLES[1]] = 10.0
    if "missing" in question_lower and "zero" in question_lower:
        guide_boosts[GUIDE_TITLES[0]] = 10.0
    if "field" in question_lower and ("read" in question_lower or "re-read" in question_lower):
        guide_boosts.update({
            GUIDE_TITLES[0]: 10.0,
            GUIDE_TITLES[1]: 8.0,
            GUIDE_TITLES[2]: 6.0,
        })
    if "check" in question_lower and "first" in question_lower:
        guide_boosts.update({
            GUIDE_TITLES[0]: 7.0,
            GUIDE_TITLES[1]: 6.0,
            GUIDE_TITLES[2]: 5.0,
        })
    for i, chunk in enumerate(index):
        scores[i] += guide_boosts.get(chunk["source"], 0.0)
    if not exact_glossary and not guide_boosts:
        question_terms = words - {
            "a", "an", "and", "are", "do", "does", "for", "how", "i", "in",
            "is", "it", "of", "on", "or", "the", "to", "was", "what", "when",
            "where", "who", "why", "with", "won", "you",
        }
        indexed_terms = set().union(*(_tokens(chunk["text"]) for chunk in index))
        if len(question_terms & indexed_terms) < 2:
            return []
    order = sorted(range(len(index)), key=lambda i: (-scores[i], i))
    if not any(scores[i] > 0 for i in order):
        return []
    results = []
    seen_guide_sources = set()
    for i in order:
        if scores[i] <= 0:
            continue
        chunk = index[i]
        if chunk["source"] in GUIDE_TITLES:
            if chunk["source"] in seen_guide_sources:
                continue
            seen_guide_sources.add(chunk["source"])
        results.append(dict(chunk))
        if len(results) == k:
            break
    return results


def _quick_guide_answer(question, chunks, knowledge, context_explanation=None):
    """Compose a sourced offline answer from the most relevant guide chunks."""
    quick_guide = knowledge.get("quick_guide")
    if not quick_guide:
        return None
    guides = {guide["id"]: guide for guide in quick_guide["guides"]}
    sources_in_chunks = {chunk["source"] for chunk in chunks}
    question_lower = str(question).lower()

    def sources_for(titles):
        return [title for title in titles if title in sources_in_chunks]

    def finish(direct, next_step, billing, sources):
        if not sources:
            return None
        answer_text = (
            f"{direct}\nNext step: {next_step}\nBilling: {billing}\n"
            f"Sources: {', '.join(sources)}"
        )
        return {"answer": answer_text, "sources": sources, "used_llm": False}

    if "missing" in question_lower and "zero" in question_lower:
        guide = guides["missing_reading"]
        zero = quick_guide["zero_usage"]
        sources = sources_for([GUIDE_TITLES[0]])
        zero_billing = zero["billing"][0].replace(
            "Bill zero units as read",
            "Zero usage can be billed as read",
        )
        return finish(
            "Missing means no reading arrived; zero usage means a reading arrived "
            "and the register did not move.",
            "For a missing reading, " + " ".join(guide["do_next"][:2])
            + " For zero use, " + " ".join(zero["check"] + zero["do_next"]),
            "Missing readings are held until resolved or estimated with approval. "
            + "For zero use, " + zero_billing,
            sources,
        )

    if "field" in question_lower and (
        "read" in question_lower or "re-read" in question_lower
    ):
        missing = guides["missing_reading"]
        negative = guides["negative_consumption"]
        spike = guides["usage_spike"]
        entry_error = next(
            row for row in negative["cause_table"]
            if row["cause"] == "Possible entry error"
        )
        sources = sources_for(list(GUIDE_TITLES))
        next_steps = [
            " ".join(missing["do_next"]),
            negative["check"][2],
            entry_error["cause"] + ": " + entry_error["action"],
            spike["do_next"][0],
            quick_guide["zero_usage"]["do_next"][0],
        ]
        return finish(
            "Request a field re-read when the first checks do not explain the reading.",
            " ".join(next_steps),
            "Hold the bill until the re-read result arrives.",
            sources,
        )

    if "rollover" in question_lower:
        negative = guides["negative_consumption"]
        rollover = next(
            row for row in negative["cause_table"]
            if row["cause"] == "Register rollover"
        )
        section = next(
            section for section in re.split(
                r"(?m)(?=^## )", knowledge["domain_md"]
            )
            if section.partition("\n")[0].lstrip("# ").strip().lower() == "rollover"
        )
        direct = section.splitlines()[1].strip()
        return finish(
            direct,
            rollover["action"] + " Check the register limit and readings first.",
            " ".join(negative["billing"]),
            sources_for([GUIDE_TITLES[1]]),
        )

    if "check" in question_lower and "first" in question_lower:
        missing = guides["missing_reading"]
        negative = guides["negative_consumption"]
        spike = guides["usage_spike"]
        return finish(
            "Start by confirming the meter ID and billing period, then identify "
            "whether the reading is missing, negative, or unusually high.",
            " ".join([
                missing["check"][0],
                negative["check"][0],
                spike["check"][0],
                spike["check"][1],
            ]),
            "Keep unexplained exceptions out of the billing run until a person "
            "has reviewed and resolved them.",
            sources_for(list(GUIDE_TITLES)),
        )

    if context_explanation:
        exception_type = str(context_explanation.get("why", "")).lower()
        if "missing" in exception_type:
            title = GUIDE_TITLES[0]
        elif "rollover" in exception_type or "negative" in exception_type:
            title = GUIDE_TITLES[1]
        else:
            title = GUIDE_TITLES[2]
        return finish(
            context_explanation["why"],
            context_explanation["next"],
            context_explanation["impact"],
            sources_for([title]),
        )
    return None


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
        quick_answer = _quick_guide_answer(
            question, chunks, knowledge, context_explanation
        )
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
            guide_sources = [
                source for source in GUIDE_TITLES if source in sources
            ]
            if guide_sources:
                text = f"{text}\nSources: {', '.join(guide_sources)}"
            return {"answer": text, "sources": sources, "used_llm": True}
        if quick_answer:
            return quick_answer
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
        source_text = ", ".join(sources)
        answer_text = " ".join(" ".join(answer_parts).split()[:120])
        if answer_text:
            answer_text += (
                "\nNext step: Confirm the meter ID and billing period before acting."
                "\nBilling: Keep unresolved readings out of the billing run."
                f"\nSources: {source_text}"
            )
        return {"answer": answer_text, "sources": sources, "used_llm": False}
    return {
        "answer": "I don't have that in the Utilix knowledge base.",
        "sources": [],
        "used_llm": False,
    }
