from types import SimpleNamespace
from fastapi.testclient import TestClient
import pymupdf
import backend.main as backend

def make_document(client):
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((50, 50), "Total revenue was 24.")
        data = pdf.tobytes()
    return client.post("/ingest", files={"file": ("test.pdf", data)}).json()["id"]

def test_empty_question_and_missing_key(monkeypatch):
    client = TestClient(backend.app)
    key = make_document(client)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert client.post("/ask", json={"document_id": key, "question": "  "}).status_code == 422
    assert client.post("/ask", json={"document_id": key, "question": "Revenue?"}).status_code == 503

def test_invalid_model_response(monkeypatch):
    client = TestClient(backend.app)
    key = make_document(client)
    fake = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw: SimpleNamespace(text="not JSON")))
    monkeypatch.setenv("GEMINI_API_KEY", "mock-only")
    monkeypatch.setattr(backend.genai, "Client", lambda **kw: fake)
    assert client.post("/ask", json={"document_id": key, "question": "Revenue?"}).status_code == 502

def test_unsupported_quote_abstains(tmp_path):
    path = tmp_path / "sample.pdf"
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((50, 50), "Revenue was 24.")
        pdf.save(path)
    answer = backend.ModelAnswer(answer="99", evidence_status="Sufficient", evidence=[
        backend.Evidence(page=1, quote="Revenue was 99.", location="Text")])
    result = backend.validate_evidence(answer, path)
    assert result.evidence_status == "Insufficient"
    assert not result.evidence

def test_cost_requires_rates(monkeypatch):
    monkeypatch.delenv("GEMINI_INPUT_USD_PER_MILLION", raising=False)
    assert backend.estimated_cost(100, 20) is None
    monkeypatch.setenv("GEMINI_INPUT_USD_PER_MILLION", "1")
    monkeypatch.setenv("GEMINI_OUTPUT_USD_PER_MILLION", "2")
    assert backend.estimated_cost(100, 20, 5) == 0.00015
