"""Run the prepared synthetic evaluation with a maximum of 25 generation calls."""
import csv
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from fastapi.testclient import TestClient
from google.genai import types
import backend.main as app

if "--authorize-25-requests" not in sys.argv:
    raise SystemExit("No requests made. Explicit approval is required for up to 25 potentially billable requests.")

root=Path(__file__).resolve().parents[1]
source=root/"evaluation"/"evaluation.csv"
with source.open(encoding="utf-8-sig",newline="") as stream:
    reader=csv.DictReader(stream)
    fields=reader.fieldnames
    rows=list(reader)
if len(rows)>25: raise SystemExit("Evaluation exceeds the 25 request budget.")
original=app.genai.Client
calls=0
def limited_client(**kwargs):
    kwargs["http_options"]=types.HttpOptions(api_version="v1beta",timeout=120000,
        retry_options=types.HttpRetryOptions(attempts=1))
    client=original(**kwargs)
    def generate(**params):
        global calls
        if calls>=len(rows): raise RuntimeError("Request budget exhausted")
        calls+=1
        return client.models.generate_content(**params)
    return SimpleNamespace(models=SimpleNamespace(generate_content=generate),close=client.close)
app.genai.Client=limited_client
output=root/"evaluation"/"live_evaluation.csv"
with tempfile.TemporaryDirectory() as tmp:
    app.DB=Path(tmp)/"evaluation.db"
    app.STORE=Path(tmp)/"uploads"
    app.STORE.mkdir()
    app.initialize_database()
    with TestClient(app.app) as api:
        with (root/"test_documents"/"orion_review.pdf").open("rb") as pdf:
            upload=api.post("/ingest",files={"file":("orion_review.pdf",pdf,"application/pdf")})
        upload.raise_for_status()
        key=upload.json()["id"]
        try:
            for row in rows:
                row.update({"Actual answer":"","Actual source pages":"","Supporting evidence":"",
                    "Actual evidence status":"","Pass/Fail":"Pending","Latency":"","Estimated cost":"",
                    "Failure reason":"Not run"})
            for row in rows:
                response=api.post("/ask",json={"document_id":key,"question":row["Question"]})
                if response.is_success:
                    a=response.json()
                    row.update({"Actual answer":a["answer"],"Actual source pages":",".join(map(str,a["source_pages"])),
                        "Supporting evidence":json.dumps(a["evidence"],ensure_ascii=False),
                        "Actual evidence status":a["evidence_status"],"Latency":a["latency_ms"],
                        "Estimated cost":a["estimated_cost_usd"],"Failure reason":"Awaiting evidence review"})
                    print(row["Test ID"],a["answer"],"pages",a["source_pages"],a["evidence_status"],flush=True)
                else:
                    row["Failure reason"]="API error: "+str(response.json().get("detail",response.status_code))
                    print("Stopped at",row["Test ID"],row["Failure reason"],flush=True)
                    break
                with output.open("w",encoding="utf-8",newline="") as stream:
                    writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
        finally:
            api.delete("/documents/"+key)
            with output.open("w",encoding="utf-8",newline="") as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
print("Generation attempts:",calls,"Output:",output,flush=True)
