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
        "High": ("#FDE8E7", "#9B1C1C"),
        "Medium": ("#FFF4D6", "#795600"),
        "Low": ("#E7F5EC", "#21633A"),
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
        "Pending": ("#FFF4D6", "#795600"),
        "Resolved": ("#E7F5EC", "#21633A"),
        "Held": ("#EFEBFF", "#2A1A80"),
        "Escalated": ("#FDE8E7", "#9B1C1C"),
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


def require_cycle_loaded():
    """Stop the current page with a friendly message if no cycle is loaded."""
    import streamlit as st

    if not st.session_state.get("cycle_loaded", False):
        st.info("Load a billing cycle first to use this page.")
        st.stop()


def show_logo():
    """Show the supplied Utilix logo at the top of the sidebar."""
    from pathlib import Path

    import streamlit as st

    logo_path = Path(__file__).resolve().parents[1] / "assets" / "utilix_logo.png"
    st.sidebar.image(str(logo_path), width="stretch")
