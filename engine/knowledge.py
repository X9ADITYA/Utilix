"""Load the local, offline knowledge repository used by Utilix."""

import json
from functools import lru_cache
from pathlib import Path


KNOWLEDGE_DIR = Path(__file__).resolve().parents[1] / "knowledge"


@lru_cache(maxsize=1)
def load_knowledge():
    """Load technical, decision, scenario, glossary, and process knowledge."""
    with (KNOWLEDGE_DIR / "technical.json").open(encoding="utf-8") as file:
        technical = json.load(file)
    with (KNOWLEDGE_DIR / "decision.json").open(encoding="utf-8") as file:
        decision = json.load(file)
    with (KNOWLEDGE_DIR / "scenarios.json").open(encoding="utf-8") as file:
        scenarios = json.load(file)
    return {
        "technical": technical,
        "decision": decision,
        "scenarios": scenarios,
        "domain_md": (KNOWLEDGE_DIR / "domain.md").read_text(encoding="utf-8"),
        "process_md": (KNOWLEDGE_DIR / "process.md").read_text(encoding="utf-8"),
    }
