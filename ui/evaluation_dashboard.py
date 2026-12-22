import streamlit as st
import pandas as pd


def render_evaluation_dashboard(runs: dict[str, dict]):
    st.subheader("Evaluation Comparison")
    if not runs:
        st.info("Run scripts/run_evaluation.py to populate evaluation metrics.")
        return
    
    st.dataframe(pd.DataFrame.from_dict(runs, orient="index")[["precision_at_k", "recall_at_k", "mrr", "ndcg_at_k", "avg_latency_ms"]])