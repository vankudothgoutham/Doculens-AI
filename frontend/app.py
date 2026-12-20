import requests
import streamlit as st

API = "http://127.0.0.1:8000"
st.set_page_config(page_title="Document Intelligence", layout="wide")
st.title("Multimodal Document Intelligence")
file = st.sidebar.file_uploader("Upload PDF", type=["pdf"])
if file and st.sidebar.button("Process PDF"):
    try:
        r = requests.post(API + "/ingest", files={"file": (file.name, file.getvalue(), "application/pdf")}, timeout=60)
        r.raise_for_status()
        st.session_state.doc = r.json()
        st.session_state.history = []
    except Exception as e:
        st.error(str(e))
doc = st.session_state.get("doc")
if doc:
    st.info(doc["name"])
if st.sidebar.button("Reset conversation"):
    st.session_state.history = []
for role, answer in st.session_state.get("history", []):
    with st.chat_message(role):
        st.markdown(answer)
q = st.chat_input("Ask about your PDF", disabled=not bool(doc))
if q:
    st.session_state.setdefault("history", []).append(("user", q))
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        try:
            r = requests.post(API + "/ask", json={"document_id": doc["id"], "question": q}, timeout=180)
            if not r.ok:
                st.error(r.text)
            else:
                a = r.json()
                st.write(a["answer"])
                st.caption(a.get("evidence_status", ""))
                for e in a.get("evidence", []):
                    with st.expander("Page " + str(e["page"])):
                        st.write(e.get("quote"), e.get("location"))
                        img = requests.get(API + "/documents/" + doc["id"] + "/pages/" + str(e["page"]), timeout=30)
                        if img.ok:
                            st.image(img.content)
                st.session_state.history.append(("assistant", a["answer"]))
        except Exception as e:
            st.error(str(e))
