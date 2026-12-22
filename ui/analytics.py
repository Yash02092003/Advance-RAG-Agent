import streamlit as st


def render_analytics(metrics_snapshot: dict):
    st.subheader("Runtime Analytics")
    st.json(metrics_snapshot)