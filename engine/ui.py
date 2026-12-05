"""Shared Streamlit presentation helper contracts for Utilix."""


def _badge(label, background, foreground):
    """Build a compact badge with safely escaped label text."""
    from html import escape

    return (
        f'<span style="display:inline-block;padding:0.2rem 0.6rem;'
        f'border-radius:999px;background:{background};color:{foreground};'
        f'font-weight:600">{escape(str(label))}</span>'
    )


def show_coach(thinking=False):
    """Display the original Utilix robot guide with gentle optional motion."""
    import base64
    from pathlib import Path
    import streamlit as st

    asset = Path(__file__).resolve().parents[1] / "assets" / ("utilix_coach_thinking.png" if thinking else "utilix_coach.png")
    if not asset.exists():
        return
    encoded = base64.b64encode(asset.read_bytes()).decode("ascii")
    st.markdown(
        '<style>@keyframes utilix-coach-float { 50% {transform:translateY(-5px)} }'
        '.utilix-coach-avatar {width:105px;height:105px;object-fit:contain;'
        'animation:utilix-coach-float 4s ease-in-out infinite}'
        '@media (prefers-reduced-motion:reduce){.utilix-coach-avatar{animation:none}}</style>'
        f'<img class="utilix-coach-avatar" src="data:image/png;base64,{encoded}" '
        'alt="Utilix robot learning coach">', unsafe_allow_html=True,
    )


def apply_theme_css():
    """Apply shared purple-and-white presentation styles to the current page."""
    import streamlit as st

    st.markdown(
        """
        <style>
        .stApp { background-color: #FBFAFF; color: #171044; }
        [data-testid="stSidebar"] { background-color: #F1EEFF; border-right: 1px solid #E3DDFC; }
        [data-testid="stSidebar"] [data-testid="stImage"] {
            background: #FFFFFF; padding: 8px; border-radius: 10px;
        }
        .block-container {padding-top: 2.2rem; max-width: 1450px;}
        h1, h2, h3 {letter-spacing: -.035em; color: #171044;}
        [data-testid="stMetric"] {background: #fff; border: 1px solid #e5e0fa;
            padding: 1rem; border-radius: 16px;}
        [data-testid="stExpander"] {background: #fff; border: 1px solid #e5e0fa;
            border-radius: 14px;}
        .stButton > button[kind="primary"] {border-radius: 10px; background: #4A36C2;}
        .utilix-hero {background: linear-gradient(110deg,#efecff,#f8f7ff 58%,#ded8ff);
          border: 1px solid #ded8f7; border-radius: 24px; padding: 42px 46px;
          margin-bottom: 1.5rem; display:flex; align-items:center; justify-content:space-between;
          overflow:hidden; position:relative; min-height:300px;}
        .utilix-hero-copy {z-index: 1; max-width: 720px;}
        .utility-world {width:48%;max-width:490px;min-width:250px;object-fit:contain;filter:drop-shadow(0 12px 16px #544a7a26);}
        .utilix-eyebrow {color: #6044d2; font-weight: 750; font-size: .75rem;
          text-transform: uppercase; letter-spacing: .12em;}
        .utilix-hero h1 {font-size: clamp(2.2rem,3.6vw,3.3rem); line-height:1.12; margin: .65rem 0 1rem;}
        .utilix-hero p {font-size: 1.02rem; line-height:1.65; color: #534b74; max-width: 590px; margin: 0;}
        .utilix-hero-tags {display:flex;flex-wrap:wrap;gap:8px;margin-top:22px;}
        .utilix-hero-tags span {font-size:.61rem;letter-spacing:.08em;font-weight:750;
            color:#5745b4;background:#fff9;border:1px solid #e0dafb;border-radius:20px;padding:6px 10px;}
        .utilix-hero-art {position:relative; flex:0 0 290px; height:230px; margin-left:35px;}
        .hero-orbit {position:absolute;border:1px solid #bfb2f6;border-radius:50%;inset:0 28px;}
        .orbit-b {inset:20px 48px;border-style:dashed;}
        .hero-meter {position:absolute;left:88px;top:28px;width:140px;height:174px;border-radius:18px;
            border:1px solid #beb1ee;background:linear-gradient(145deg,#fff,#ebe6ff);padding:20px 15px;
            box-shadow:0 18px 40px #45309124;transform:rotate(5deg);}
        .meter-label {font-size:.55rem;font-weight:800;letter-spacing:.12em;color:#756aab;}
        .meter-display {margin-top:19px;background:#dedaf0;color:#211953;border-radius:5px;
            padding:9px 5px;font-size:1rem;font-weight:800;letter-spacing:.02em;white-space:nowrap;}
        .meter-display small {font-size:.55rem;font-weight:600;}
        .meter-bar {display:flex;align-items:flex-end;gap:5px;margin:14px 0;}
        .meter-bar i {display:block;width:12px;height:12px;background:#ad9deb;border-radius:3px;}
        .meter-bar i:nth-child(2) {height:19px}.meter-bar i:nth-child(3) {height:26px}
        .meter-bar i:nth-child(4) {height:33px;background:#593bd0}
        .hero-chip {position:absolute;background:#fff;border:1px solid #e8e2fd;border-radius:10px;
            padding:9px 12px;box-shadow:0 8px 24px #4d38861f;font-size:.68rem;font-weight:700;color:#46348f;}
        .chip-top {top:32px;left:4px}.chip-bottom {bottom:30px;right:0}
        .start-icon {display:inline-flex;width:38px;height:38px;align-items:center;justify-content:center;
            background:#eeeaff;color:#5034be;font-size:1.25rem;border-radius:11px;margin-bottom:14px;}
        .start-tag,.section-kicker {color:#735fd0;letter-spacing:.11em;font-size:.65rem;font-weight:800;}
        .section-kicker {margin-top:2.4rem;}
        [data-testid="stVerticalBlockBorderWrapper"] > div {border-color:#e5dffa !important;border-radius:16px !important;
            background:#fff;box-shadow:0 5px 22px #3e23810a;}
        @media (max-width:800px) {.utilix-hero {padding:28px;flex-direction:column;align-items:flex-start}.utility-world {width:100%;max-width:400px;min-width:0;align-self:center}}
        @media (prefers-reduced-motion: reduce) { *, *::before, *::after {
          animation-duration: .01ms !important; animation-iteration-count: 1 !important;
          transition-duration: .01ms !important; } }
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

    from engine.llm import configured_provider
    for key, default in (
        ("chat_history", []),
        ("selected_exception_id", None),
        ("cycle_loaded", False),
        ("challenge_state", {}),
        ("learn_state", {}),
        ("decision_log", []),
        ("use_llm", bool(configured_provider())),
        ("learner_mode", False),
    ):
        if key not in st.session_state:
            st.session_state[key] = default
    logo_path = Path(__file__).resolve().parents[1] / "assets" / "utilix_logo.png"
    st.sidebar.image(str(logo_path), width=180)
    st.sidebar.caption("LEARN · PRACTISE · DECIDE")
    st.sidebar.page_link("app.py", label="My learning", icon="🏠")
    st.sidebar.page_link("pages/0_Explore_Roles.py", label="Explore roles", icon="👤")
    st.sidebar.page_link("pages/9_Simulator.py", label="Simulator", icon="📊")
    st.sidebar.page_link("pages/8_Knowledge.py", label="Knowledge Hub", icon="📚")
    st.sidebar.page_link("pages/7_Ask_Utilix.py", label="Ask Utilix", icon="✨")
    with st.sidebar.expander("More tools"):
        st.page_link("pages/3_Billing_Gate.py", label="Billing gate")
        st.page_link("pages/4_Before_vs_After.py", label="Manual vs assisted")
        st.page_link("pages/5_Learning_Mode.py", label="Practice questions")
        st.page_link("pages/6_Dashboard.py", label="Operations dashboard")
    if "_learner_mode_target" in st.session_state:
        st.session_state["learner_mode"] = st.session_state.pop("_learner_mode_target")

    def persist_toggle(setting, widget):
        st.session_state[setting] = st.session_state[widget]

    for setting, label in (("learner_mode", "Learner mode"), ("use_llm", "Use optional hosted AI wording")):
        widget = f"_{setting}_toggle"
        st.session_state[widget] = st.session_state[setting]
        st.sidebar.toggle(label, key=widget, on_change=persist_toggle, args=(setting, widget))
    provider = configured_provider()
    if provider:
        st.sidebar.caption(f"Optional hosted provider: {provider}.")
    else:
        st.sidebar.caption("Local explanations and knowledge lookup are available offline.")
