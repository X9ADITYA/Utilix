"""Load the local, offline knowledge repository used by Utilix."""

import json
from pathlib import Path


KNOWLEDGE_DIR = Path(__file__).resolve().parents[1] / "knowledge"


def load_knowledge():
    """Load technical, decision, scenario, guide, glossary, and process knowledge."""
    with (KNOWLEDGE_DIR / "technical.json").open(encoding="utf-8") as file:
        technical = json.load(file)
    with (KNOWLEDGE_DIR / "decision.json").open(encoding="utf-8") as file:
        decision = json.load(file)
    with (KNOWLEDGE_DIR / "scenarios.json").open(encoding="utf-8") as file:
        scenarios = json.load(file)
    with (KNOWLEDGE_DIR / "quick_guide.json").open(encoding="utf-8") as file:
        quick_guide = json.load(file)
    with (KNOWLEDGE_DIR / "topics.json").open(encoding="utf-8") as file:
        topics = json.load(file)
    return {
        "technical": technical,
        "decision": decision,
        "scenarios": scenarios,
        "quick_guide": quick_guide,
        "topics": topics,
        "domain_md": (KNOWLEDGE_DIR / "domain.md").read_text(encoding="utf-8"),
        "process_md": (KNOWLEDGE_DIR / "process.md").read_text(encoding="utf-8"),
    }
