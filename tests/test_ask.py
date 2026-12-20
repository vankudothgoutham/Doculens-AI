from types import SimpleNamespace
from fastapi.testclient import TestClient
import backend.main as m
import pymupdf

def test_mocked_answer(monkeypatch):
    client=TestClient(m.app)
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((50,50),"Revenue was 24 lakhs.")
        data=pdf.tobytes()
    key=client.post("/ingest",files={"file":("sample.pdf",data)}).json()["id"]
    response='{"answer":"24 lakhs","evidence_status":"Sufficient","evidence":[{"page":1,"quote":"Revenue was 24 lakhs.","location":"Text","evidence_type":"text"}],"calculation_steps":[]}'
    fake=SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw:SimpleNamespace(text=response,usage_metadata=None)))
    monkeypatch.setenv("GEMINI_API_KEY","mock-only")
    monkeypatch.setattr(m.genai,"Client",lambda **kw:fake)
    try:
        r=client.post("/ask",json={"document_id":key,"question":"What was revenue?"})
        assert r.status_code==200
        assert r.json()["source_pages"]==[1]
        assert r.json()["evidence_status"]=="Sufficient"
    finally:
        client.delete("/documents/"+key)
