import streamlit as st
from dotenv import load_dotenv
from src.workflow import build_workflow
from src.rag import get_vector_store, index_documents

load_dotenv()
st.set_page_config(page_title="Company AI Assistant", page_icon="🤖")
st.title("Company Knowledge & Task Assistant")
st.write("Ask questions about sample company policies or calculate leave balances.")

with st.sidebar:
    st.header("Knowledge base")
    st.write("Sample policy files are in the documents folder.")
    if st.button("Re-index documents"):
        try:
            with st.spinner("Indexing..."):
                count = index_documents(force_rebuild=True)
            st.success(f"Indexed {count} text chunks.")
        except Exception as e:
            st.error(str(e))
    st.caption("Add your Google API key to .env before using the app.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            st.caption("Sources: " + ", ".join(message["sources"]))

question = st.chat_input("Ask a question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                get_vector_store()  # Creates the vector database on first run.
                result = build_workflow().invoke({"question": question})
            answer = result.get("answer", "I could not generate an answer.")
            sources = result.get("sources", [])
            st.markdown(answer)
            if sources:
                st.caption("Sources: " + ", ".join(sources))
            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "sources": sources}
            )
        except Exception as e:
            st.error("The request failed. Check your API key, internet connection and terminal.")
            st.exception(e)

if st.session_state.messages and st.button("Clear chat"):
    st.session_state.messages = []
    st.rerun()
