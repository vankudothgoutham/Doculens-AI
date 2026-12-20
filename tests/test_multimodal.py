from types import SimpleNamespace
import httpx
import pymupdf
import pytest
from google.genai import errors
import backend.gemini_service as service
from backend.pdf_context import supplements_for, document_parts
from backend.calculation import Calculation, calculate

def test_scan_is_rendered_with_physical_page(tmp_path, monkeypatch):
    import backend.pdf_context as context
    monkeypatch.setattr(context, "recognize", lambda image: "Reserve is 37 units.")
    path=tmp_path/"scan.pdf"
    with pymupdf.open() as source, pymupdf.open() as pdf:
        original=source.new_page()
        original.insert_text((50,70),"Reserve is 37 units.")
        page=pdf.new_page()
        page.insert_image(page.rect,stream=original.get_pixmap().tobytes("png"))
        pdf.save(path)
    supplements=supplements_for(path)
    assert supplements[0][0]==1
    assert supplements[0][1].startswith(bytes.fromhex("89504e47"))
    assert supplements[0][2]=="Reserve is 37 units."
    assert len(document_parts(path))==4

def test_503_retries_once(monkeypatch):
    calls=[]
    def generate(**kw):
        calls.append(kw)
        if len(calls)==1: raise errors.ServerError(503,{"error":{"message":"Unavailable"}})
        return "ok"
    client=SimpleNamespace(models=SimpleNamespace(generate_content=generate))
    monkeypatch.setattr(service.genai,"Client",lambda **kw:client)
    monkeypatch.setattr(service.time,"sleep",lambda seconds:None)
    assert service.generate("test",[],None,"mock")=="ok"
    assert len(calls)==2

def test_rate_limit_not_retried(monkeypatch):
    calls=[]
    def generate(**kw):
        calls.append(1)
        raise errors.ClientError(429,{"error":{"message":"Quota exceeded"}})
    monkeypatch.setattr(service.genai,"Client",lambda **kw:SimpleNamespace(models=SimpleNamespace(generate_content=generate)))
    with pytest.raises(errors.ClientError):
        service.generate("test",[],None,"mock")
    assert len(calls)==1

def test_timeout_retries_once(monkeypatch):
    calls=[]
    def generate(**kw):
        calls.append(1)
        if len(calls)==1: raise httpx.ReadTimeout("timeout")
        return "ok"
    monkeypatch.setattr(service.genai,"Client",lambda **kw:SimpleNamespace(models=SimpleNamespace(generate_content=generate)))
    monkeypatch.setattr(service.time,"sleep",lambda seconds:None)
    assert service.generate("test",[],None,"mock")=="ok"
    assert len(calls)==2

def test_calculations():
    c=Calculation(operation="percent_change",values=[10,24],unit="lakhs",source_pages=[1,2])
    assert "140 %" in calculate(c,{1,2})
    assert calculate(c,{1}) is None
    c=Calculation(operation="convert",values=[2],unit="kg",target_unit="g",source_pages=[1])
    assert "2000 g" in calculate(c,{1})
    c=Calculation(operation="ratio",values=[1,0],unit="",source_pages=[1])
    assert calculate(c,{1}) is None

def test_validated_answer_cache(monkeypatch):
    from fastapi.testclient import TestClient
    import backend.main as backend
    from types import SimpleNamespace
    calls=[]
    def generate(**kw):
        calls.append(1)
        return SimpleNamespace(text='{"answer":"24","evidence_status":"Sufficient","evidence":[{"page":1,"evidence_type":"text","quote":"Revenue was 24.","location":"Revenue line"}],"calculation_steps":[]}',usage_metadata=None)
    monkeypatch.setenv("GEMINI_API_KEY","mock")
    monkeypatch.setattr(backend.genai,"Client",lambda **kw:SimpleNamespace(models=SimpleNamespace(generate_content=generate)))
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((50,50),"Revenue was 24.")
        data=pdf.tobytes()
    client=TestClient(backend.app)
    key=client.post("/ingest",files={"file":("sample.pdf",data)}).json()["id"]
    q={"document_id":key,"question":"Revenue?"}
    assert client.post("/ask",json=q).status_code==200
    assert client.post("/ask",json=q).json()["cache_hit"]
    assert len(calls)==1
    assert client.post("/ask",json={**q,"force_refresh":True}).status_code==200
    assert len(calls)==2
    client.delete("/documents/"+key)

@pytest.mark.parametrize("name,pages",[("harbor_tables.pdf",2),("station_images.pdf",3),("mixed_reservoir.pdf",3)])
def test_extended_document_ingestion(name,pages):
    from pathlib import Path
    from fastapi.testclient import TestClient
    from backend.main import app
    path=Path(__file__).resolve().parents[1]/"test_documents"/"extended"/name
    with TestClient(app) as client, path.open("rb") as file:
        response=client.post("/ingest",files={"file":(name,file,"application/pdf")})
        assert response.status_code==200
        doc=response.json()
        assert doc["pages"]==pages
        assert client.get(f"/documents/{doc['id']}/pages/{pages}").status_code==200
        assert client.delete("/documents/"+doc["id"]).status_code==200
