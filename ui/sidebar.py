import streamlit as st


def render_sidebar():
    st.sidebar.header("Document & Retrieval")
    uploaded_file = st.sidebar.file_uploader("Upload PDF",  type=['pdf'])
    top_k = st.sidebar.slider('Final Top K', 1, 10, 4)
    show_debug = st.sidebar.checkbox('Show Retrieval Insights', value=True)
    return uploaded_file, top_k, show_debug