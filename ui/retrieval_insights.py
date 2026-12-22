import streamlit as st

def render_retrieval_insights(trace):
    st.subheader('Retrieval Trace')
    if trace is None:
        st.info("No retrieval trace available yet. ")
        return

    st.write(f"**Latency:** {trace.latency_ms:.1f} ms | **Global Fallback:** {trace.used_global_fallback}")
    st.write("**Selected Chapters:**", trace.chapter_hits)
    st.write("**Semantic Hits (ChromaDB):**", trace.semantic_hits[:5])
    st.write("**BM25 Hits:**", trace.bm25_hits[:5])
    st.write("**Reranked Final Evidence:**", trace.reranked_hits)