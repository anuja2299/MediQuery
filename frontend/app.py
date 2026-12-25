import os
import uuid

import requests
import streamlit as st

import sys
import threading
import time


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="MediQuery", page_icon="🩺", layout="wide")

@st.cache_resource
def start_embedded_backend():
    """On Streamlit Cloud there is one process, so run FastAPI in a background thread."""
    import uvicorn
    from backend.main import app

    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="warning")
    )
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(60):  # wait up to ~30 seconds for startup
        try:
            requests.get("http://127.0.0.1:8000/health", timeout=1)
            return True
        except requests.RequestException:
            time.sleep(0.5)
    return False


if os.getenv("EMBEDDED_BACKEND") == "1":
    start_embedded_backend()

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []


def get_documents():
    try:
        r = requests.get(f"{API_URL}/documents", timeout=10)
        r.raise_for_status()
        return r.json()["documents"]
    except requests.RequestException:
        return None


def show_sources(sources):
    for i, s in enumerate(sources, 1):
        label = f"Source {i}: {s['source']} · page {s['page']} · relevance {s['score']}"
        with st.expander(label):
            st.write(s["text"])


# ---------- Sidebar ----------
with st.sidebar:
    st.title("🩺 MediQuery")
    st.caption("AI assistant for healthcare & insurance documents")

    st.subheader("1. Upload a PDF")
    uploaded = st.file_uploader("Policy or benefits document", type=["pdf"])
    if uploaded and st.button("Process document", type="primary"):
        with st.spinner("Reading and indexing the document..."):
            try:
                r = requests.post(
                    f"{API_URL}/upload",
                    files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
                    timeout=300,
                )
                if r.ok:
                    info = r.json()
                    st.success(f"Done: {info['pages']} pages, {info['chunks']} sections indexed.")
                else:
                    st.error(r.json().get("detail", "Upload failed."))
            except requests.RequestException:
                st.error("Cannot reach the backend server.")

    st.subheader("2. Choose a document")
    docs = get_documents()
    if docs is None:
        # st.error("Backend not reachable.")
        docs = []
    choice = st.selectbox("Ask about", ["All documents"] + docs)

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()

    st.divider()
    st.caption(
        "⚠️ MediQuery explains what a document says. It does not give medical advice. "
        "Use only public or synthetic documents."
    )

# ---------- Main chat ----------
st.header("Ask questions about your document")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            show_sources(m["sources"])
        if m.get("timings"):
            t = m["timings"]
            st.caption(f"Retrieval {t['retrieval_ms']} ms · Total {t['total_ms']} ms")

question = st.chat_input("e.g. What is the waiting period for pre-existing conditions?")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the document..."):
            try:
                r = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "question": question,
                        "session_id": st.session_state.session_id,
                        "source": None if choice == "All documents" else choice,
                    },
                    timeout=90,
                )
                r.raise_for_status()
                data = r.json()
            except requests.RequestException:
                data = {"answer": "Something went wrong talking to the server.",
                        "sources": [], "timings": None}

        st.markdown(data["answer"])
        if data.get("detail"):
            st.code(data["detail"])
        if data.get("sources"):
            show_sources(data["sources"])
        if data.get("timings"):
            t = data["timings"]
            st.caption(f"Retrieval {t['retrieval_ms']} ms · Total {t['total_ms']} ms")

    st.session_state.messages.append({
        "role": "assistant",
        "content": data["answer"],
        "sources": data.get("sources", []),
        "timings": data.get("timings"),
    })