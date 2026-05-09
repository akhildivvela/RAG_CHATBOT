"""
Hybrid-retrieval RAG chatbot served with Streamlit.
"""

import streamlit as st

from rag_core import build_chain


@st.cache_resource
def get_chain():
    return build_chain()


st.set_page_config(page_title="Hybrid RAG Chat", page_icon=":books:")
st.title("Hybrid RAG Chatbot")
st.caption("BM25 + dense embeddings ensemble retrieval over your documents.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

if prompt := st.chat_input("Ask about your docs..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer = get_chain().invoke(prompt)
            st.write(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
