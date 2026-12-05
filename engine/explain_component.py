"""Right-clickable, keyboard-accessible learning hotspots for the simulator."""
from pathlib import Path
import streamlit.components.v1 as components

_selector = components.declare_component(
    "utilix_explain_selector", path=str(Path(__file__).resolve().parents[1] / "components" / "explain")
)


def explain_selector(items, key):
    """Return the selected hotspot identifier, or None before interaction."""
    return _selector(items=items, key=key, default=None)
