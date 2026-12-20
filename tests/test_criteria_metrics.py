from types import SimpleNamespace

import pymupdf
from fastapi.testclient import TestClient

from backend.evaluation_metrics import summarize, token_subtotal
from backend.pdf_context import needs_supplement
import backend.main as backend


def test_metrics_keep_reviews_and_pages_separate():
    rows = [
        {"Category": "text", "Pass/Fail": "Pass", "Actual answer": "A", "Latency": "100",
         "Expected source pages": "1", "Actual source pages": "1", "Answer review": "Pass", "Evidence review": "Fail"},
        {"Category": "scan", "Pass/Fail": "Fail", "Actual answer": "", "Latency": "300",
         "Expected source pages": "2", "Actual source pages": ""},
    ]
    stats = summarize(rows)
    assert stats["end_to_end_rate"] == .5
    assert stats["exact_page_accuracy"] == 1
    assert stats["answer_review"]["accuracy"] == 1
    assert stats["evidence_review"]["accuracy"] == 0
    assert stats["latency"]["p95_ms"] == 300
    assert stats["successful_latency"]["mean_ms"] == 100


def test_unreviewed_metrics_are_unknown():
    stats = summarize([])
    assert stats["end_to_end_rate"] is None
    assert stats["evidence_review"]["accuracy"] is None
    assert token_subtotal([], 1, 2) is None


def test_scan_with_selectable_header_is_supplemented():
    with pymupdf.open() as source, pymupdf.open() as target:
        original = source.new_page(width=400, height=500)
        original.insert_text((40, 80), "Reserve is 37 units.")
        page = target.new_page(width=400, height=500)
        page.insert_image(pymupdf.Rect(0, 60, 400, 500), stream=original.get_pixmap().tobytes("png"))
        page.insert_text((20, 30), "Selectable header with more than thirty characters")
        assert needs_supplement(page)


def test_calculation_result_controls_answer_and_records_tokens(monkeypatch):
    import json
    response = {"answer": "Wrong arithmetic", "evidence_status": "Sufficient",
                "evidence": [{"page": 1, "evidence_type": "text", "quote": "Revenue was 10 and 24.", "location": "Line 1"}],
                "calculation_steps": [], "calculation": {"operation": "percent_change", "values": [10, 24],
                "unit": "", "source_pages": [1]}}
    monkeypatch.setenv("GEMINI_API_KEY", "mock")
    monkeypatch.setattr(backend, "generate", lambda *args: SimpleNamespace(text=json.dumps(response),
        usage_metadata=SimpleNamespace(prompt_token_count=100, candidates_token_count=20, thoughts_token_count=5)))
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((30, 50), "Revenue was 10 and 24.")
        data = pdf.tobytes()
    client = TestClient(backend.app)
    key = client.post("/ingest", files={"file": ("sample.pdf", data)}).json()["id"]
    result = client.post("/ask", json={"document_id": key, "question": "Growth?"}).json()
    assert result["answer"] == "140 %"
    assert result["thought_tokens"] == 5
    assert client.get("/metrics").json()["ask_latency"]["count"] == 1


def test_yes_no_calculation_preserves_answer(monkeypatch):
    import json
    response = {"answer": "Yes, demand fell.", "evidence_status": "Sufficient",
                "evidence": [{"page": 1, "evidence_type": "text", "quote": "Demand fell from 26 to 23.", "location": "Line 1"}],
                "calculation": {"operation": "percent_change", "values": [26, 23], "unit": "", "source_pages": [1]}}
    monkeypatch.setenv("GEMINI_API_KEY", "mock")
    monkeypatch.setattr(backend, "generate", lambda *args: SimpleNamespace(text=json.dumps(response), usage_metadata=None))
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((30, 50), "Demand fell from 26 to 23.")
        data = pdf.tobytes()
    client = TestClient(backend.app)
    key = client.post("/ingest", files={"file": ("sample.pdf", data)}).json()["id"]
    result = client.post("/ask", json={"document_id": key, "question": "Did demand fall?"}).json()
    assert result["answer"] == "Yes, demand fell."
    assert "-11.54 %" in result["calculation_steps"][0]
