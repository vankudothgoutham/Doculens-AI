"""Streamlit Community Cloud entry point."""
import io
import os

import streamlit as st

st.set_page_config(page_title="DocuLens AI", page_icon="📄", layout="wide")

# Streamlit Cloud supplies secrets through its app settings.
try:
    key = st.secrets.get("GEMINI_API_KEY")
    model = st.secrets.get("GEMINI_MODEL")
except (FileNotFoundError, KeyError):
    key = model = None
if key:
    os.environ.setdefault("GEMINI_API_KEY", key)
if model:
    os.environ.setdefault("GEMINI_MODEL", model)

from fastapi import HTTPException, UploadFile
import asyncio
from backend import main as backend

st.title("DocuLens AI")
st.caption("Multimodal Document Intelligence Engine")

def show_error(exc):
    if isinstance(exc, HTTPException):
        st.error(str(exc.detail))
    else:
        st.error("The request could not be completed. Please try again.")

with st.sidebar:
    st.header("Document")
    upload = st.file_uploader("Choose a PDF", type=["pdf"])
    if upload is not None and st.button("Process PDF", type="primary"):
        try:
            with st.spinner("Processing PDF…"):
                file = UploadFile(file=io.BytesIO(upload.getvalue()), filename=upload.name)
                doc = asyncio.run(backend.ingest(file))
                st.session_state.doc = doc
                st.session_state.messages = []
        except Exception as exc:
            show_error(exc)
    if st.button("Clear conversation"):
        st.session_state.messages = []

doc = st.session_state.get("doc")
if doc:
    st.success(f"{doc['name']} · {doc['pages']} pages")
else:
    st.info("Choose and process a PDF to begin.")

if not os.getenv("GEMINI_API_KEY"):
    st.warning("Gemini is not configured. Add GEMINI_API_KEY to the app secrets.")

def display_answer(answer):
    st.write(answer["answer"])
    st.caption("Evidence: " + answer["evidence_status"] + " · " + str(answer["latency_ms"]) + " ms")
    for evidence in answer.get("evidence", []):
        page = evidence["page"]
        with st.expander(f"Page {page} · {evidence['evidence_type']}"):
            st.write(evidence.get("location", ""))
            if evidence.get("quote"):
                st.write(evidence["quote"])
            try:
                image = backend.preview(doc["id"], page)
                st.image(image.body)
            except Exception as exc:
                show_error(exc)
    for step in answer.get("calculation_steps", []):
        st.write(step)

if doc:
    for message in st.session_state.get("messages", []):
        with st.chat_message("user"):
            st.write(message["question"])
        with st.chat_message("assistant"):
            display_answer(message["answer"])
    question = st.chat_input("Ask about your PDF")
    if question:
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            try:
                with st.spinner("Reading the document…"):
                    answer = backend.ask(backend.Question(document_id=doc["id"], question=question))
                display_answer(answer)
                st.session_state.setdefault("messages", []).append({"question": question, "answer": answer})
            except Exception as exc:
                show_error(exc)
