"""Utilix Home page scaffold."""

import streamlit as st

from engine.ui import apply_theme_css, show_logo

st.set_page_config(page_title="Utilix", page_icon="⚙️", layout="wide")
apply_theme_css()
show_logo()
st.image("assets/utilix_logo.png", width=360)
st.title("Utilix")
st.write("Simulate the meter-to-bill exception workflow.")
st.info("Not built yet")
