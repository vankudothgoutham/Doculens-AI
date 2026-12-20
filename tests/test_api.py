import pymupdf
from fastapi.testclient import TestClient
from backend.main import app, ModelAnswer, Evidence, validate_evidence

client=TestClient(app)

def sample():
    with pymupdf.open() as pdf:
        page=pdf.new_page()
        page.insert_text((50,50),"Revenue was 24 lakhs.")
        return pdf.tobytes()

def test_health():
    assert client.get("/health").json()["status"]=="ok"

def test_invalid():
    assert client.post("/ingest",files={"file":("bad.pdf",b"bad")}).status_code==400
    assert client.post("/ask",json={"document_id":"missing","question":"Hello"}).status_code==404

def test_lifecycle():
    r=client.post("/ingest",files={"file":("sample.pdf",sample(),"application/pdf")})
    assert r.status_code==200
    key=r.json()["id"]
    assert client.get(f"/documents/{key}").json()["pages"]==1
    assert client.get(f"/documents/{key}/pages/1").headers["content-type"]=="image/png"
    assert client.get(f"/documents/{key}/pages/2").status_code==404
    assert client.delete(f"/documents/{key}").status_code==200

def test_evidence(tmp_path):
    path=tmp_path/"test.pdf"
    path.write_bytes(sample())
    a=ModelAnswer(answer="24 lakhs",evidence_status="Sufficient",evidence=[Evidence(page=1,quote="Revenue was 24 lakhs.",location="Text")])
    assert validate_evidence(a,path).evidence_status=="Sufficient"
    a.evidence=[Evidence(page=2,quote="Invented",location="Text")]
    assert validate_evidence(a,path).evidence_status=="Insufficient"
