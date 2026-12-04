"""Shared Streamlit presentation helper contracts for Utilix."""


def _badge(label, background, foreground):
    """Build a compact badge with safely escaped label text."""
    from html import escape

    return (
        f'<span style="display:inline-block;padding:0.2rem 0.6rem;'
        f'border-radius:999px;background:{background};color:{foreground};'
        f'font-weight:600">{escape(str(label))}</span>'
    )


def apply_theme_css():
    """Apply shared purple-and-white presentation styles to the current page."""
    import streamlit as st

    st.markdown(
        """
        <style>
        .stApp { background-color: #FFFFFF; color: #171044; }
        [data-testid="stSidebar"] { background-color: #EFEBFF; }
        [data-testid="stSidebar"] [data-testid="stImage"] {
            background: #FFFFFF; padding: 8px; border-radius: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def severity_badge(severity):
    """Return an HTML badge for a severity value.

    Args:
        severity: Severity label to display.

    Returns:
        An HTML string suitable for rendering as a styled badge.
    """
    colors = {
        "High": ("#2A1A80", "#FFFFFF"),
        "Medium": ("#4A36C2", "#FFFFFF"),
        "Low": ("#EFEBFF", "#2A1A80"),
    }
    background, foreground = colors.get(severity, ("#EFEBFF", "#171044"))
    return _badge(severity, background, foreground)


def status_badge(status):
    """Return an HTML badge for an exception status.

    Args:
        status: Status label to display.

    Returns:
        An HTML string suitable for rendering as a styled badge.
    """
    colors = {
        "Pending": ("#EFEBFF", "#2A1A80"),
        "Resolved": ("#D4CBFA", "#2A1A80"),
        "Held": ("#EFEBFF", "#2A1A80"),
        "Escalated": ("#2A1A80", "#FFFFFF"),
    }
    background, foreground = colors.get(status, ("#EFEBFF", "#171044"))
    return _badge(status, background, foreground)


def money(inr):
    """Format a rupee amount with grouping separators.

    Args:
        inr: Amount in Indian rupees.

    Returns:
        A string such as ₹12,345.
    """
    return f"₹{inr:,.0f}"


def prioritise_exceptions(exceptions):
    """Put higher-severity cases first, then compare estimated bill impact."""
    severity_order = {"High": 0, "Medium": 1, "Low": 2}
    return (
        exceptions.assign(_severity=exceptions["severity"].map(severity_order))
        .sort_values(["_severity", "estimated_impact_inr"], ascending=[True, False])
        .drop(columns="_severity")
    )


def require_cycle_loaded():
    """Stop the current page with a friendly message if no cycle is loaded."""
    import streamlit as st

    if not st.session_state.get("cycle_loaded", False):
        st.info("Load a billing cycle first to use this page.")
        st.page_link("app.py", label="Go to case setup")
        st.stop()


def show_logo():
    """Show the logo and shared learner and optional AI controls."""
    from pathlib import Path

    import streamlit as st

    for key, default in (
        ("chat_history", []),
        ("selected_exception_id", None),
        ("cycle_loaded", False),
        ("challenge_state", {}),
        ("learn_state", {}),
        ("decision_log", []),
        ("use_llm", False),
        ("learner_mode", False),
    ):
        if key not in st.session_state:
            st.session_state[key] = default
    logo_path = Path(__file__).resolve().parents[1] / "assets" / "utilix_logo.png"
    st.sidebar.image(str(logo_path), width=180)
    if "_learner_mode_target" in st.session_state:
        st.session_state["learner_mode"] = st.session_state.pop("_learner_mode_target")

    def persist_toggle(setting, widget):
        st.session_state[setting] = st.session_state[widget]

    for setting, label in (("learner_mode", "Learner mode"), ("use_llm", "Use optional hosted AI wording")):
        widget = f"_{setting}_toggle"
        st.session_state[widget] = st.session_state[setting]
        st.sidebar.toggle(label, key=widget, on_change=persist_toggle, args=(setting, widget))
    from engine.llm import configured_provider

    provider = configured_provider()
    if provider:
        st.sidebar.caption(f"Optional hosted provider: {provider}.")
    else:
        st.sidebar.caption("Local explanations and knowledge lookup are available offline.")
