"""One live synthetic request. Run only with explicit approval for potential charges."""
import os
import sys
from types import SimpleNamespace
from fastapi.testclient import TestClient
import pymupdf
import backend.main as m
from google.genai import types, errors

if "--authorize-one-request" not in sys.argv:
    raise SystemExit("No request made. Use --authorize-one-request only after approving potential API charges.")

original=m.genai.Client
def single_client(**kwargs):
    kwargs["http_options"]=types.HttpOptions(api_version="v1beta",timeout=60000,retry_options=types.HttpRetryOptions(attempts=1))
    client=original(**kwargs)
    def generate(**params):
        try:
            return client.models.generate_content(**params)
        except errors.APIError as exc:
            msg=str(getattr(exc,"message","")).replace(os.getenv("GEMINI_API_KEY","__missing__"),"[redacted]")
            print("Provider HTTP:",exc.code, "message:",msg[:1000],flush=True)
            # Prevent the application from making a second generation request.
            raise RuntimeError("Single request diagnostic failed") from None
    return SimpleNamespace(models=SimpleNamespace(generate_content=generate))

m.genai.Client=single_client
with pymupdf.open() as pdf:
    pdf.new_page().insert_text((50,50),"Synthetic report. Revenue was 24 lakhs in Q4.")
    data=pdf.tobytes()
with TestClient(m.app) as api:
    r=api.post("/ingest",files={"file":("synthetic.pdf",data,"application/pdf")})
    print("Ingest HTTP:",r.status_code,flush=True)
    key=r.json()["id"]
    try:
        r=api.post("/ask",json={"document_id":key,"question":"What was Q4 revenue?"})
        print("Ask HTTP:",r.status_code,flush=True)
        if r.is_success:
            a=r.json()
            print("Answer:",a["answer"],"Pages:",a["source_pages"],"Status:",a["evidence_status"],flush=True)
        else:
            print("Application error:",r.json().get("detail"),flush=True)
    finally:
        api.delete("/documents/"+key)
