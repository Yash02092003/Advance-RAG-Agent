import streamlit as st

def render_memory_insights(state):
    st.subheader('Memory Context')
    if state is None:
        st.info("Submit a question to inspect active memory")
        return
    st.write("**Retrieved Long-Term Memories:**", state.memories)
    st.write(f"**Short-Term Messages:** {len(state.history)}")