import streamlit as st

def render_chat(agent, session_id: str, document_version: str):
    st.session_state.setdefault("messages" , [])
    if st.button("Clear chat", key="clear_chat"):
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg['role']):
            st.markdown(msg['content'])

    if query := st.chat_input('Ask a question about your PDF...'):
        st.session_state.messages.append({"role": "user", "content" : query})
        with st.chat_message("user"):
            st.markdown(query)
        with st.chat_message('assistant'):
            with st.spinner("Searching ChromaDB + BM25 and generated response..."):
                state, trace = agent.run_turn(session_id, query, document_version)
                st.markdown(state.answer)
                if state.citations:
                    st.caption("Sources: " + ", ".join(f"[{c['label']}] p.{c['page_start']}-{c['page_end']}" for c in state.citations))
                st.session_state.messages.append({"role": "assistant", "content" : state.answer})
                st.session_state.last_trace = trace
                st.session_state.last_state = state