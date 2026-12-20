"""Run a fresh evaluation with an explicit maximum number of generation calls."""
import argparse
import csv
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
from google import genai
from google.genai import types
import backend.main as backend

ROOT = Path(__file__).resolve().parents[1]
SETS = {"regression": "regression.csv", "extended": "extended_cases.csv"}
FIELDS = ["Test ID", "Document", "Category", "Question", "Expected answer", "Expected source pages",
          "Actual answer", "Actual source pages", "Supporting evidence", "Actual evidence status", "Pass/Fail",
          "Latency", "Estimated cost", "Input tokens", "Output tokens", "Thought tokens", "Failure reason"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", choices=SETS, required=True)
    parser.add_argument("--authorize-max-requests", type=int, default=0)
    args = parser.parse_args()
    with (ROOT / "evaluation" / SETS[args.set]).open(encoding="utf-8-sig", newline="") as stream:
        cases = list(csv.DictReader(stream))
    if args.authorize_max_requests < len(cases) or not cases:
        raise SystemExit(f"No requests made. This set needs authorization for up to {len(cases)} requests.")
    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit("No requests made. Configure GEMINI_API_KEY first.")

    attempts = 0
    def single_generation(model, contents, config, key):
        nonlocal attempts
        if attempts >= args.authorize_max_requests:
            raise RuntimeError("Generation budget exhausted")
        attempts += 1
        client = genai.Client(api_key=key, http_options=types.HttpOptions(
            api_version="v1beta", timeout=120000, retry_options=types.HttpRetryOptions(attempts=1)))
        try:
            return client.models.generate_content(model=model, contents=contents, config=config)
        finally:
            client.close()

    destination = ROOT / "evaluation" / "runs"
    destination.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = destination / f"{args.set}-{stamp}-{uuid4().hex[:8]}.csv"
    results = []
    original_generate, original_db, original_store = backend.generate, backend.DB, backend.STORE
    try:
        backend.generate = single_generation
        with tempfile.TemporaryDirectory() as temp:
            backend.DB = Path(temp) / "evaluation.db"
            backend.STORE = Path(temp) / "uploads"
            backend.STORE.mkdir()
            backend.initialize_database()
            with TestClient(backend.app) as api:
                documents = {}
                for case in cases:
                    name = case["Document"]
                    if Path(name).name != name:
                        raise ValueError("Invalid fixture name")
                    if name not in documents:
                        folder = ROOT / "test_documents"
                        if args.set == "extended":
                            folder = folder / "extended"
                        with (folder / name).open("rb") as pdf:
                            upload = api.post("/ingest", files={"file": (name, pdf, "application/pdf")})
                        upload.raise_for_status()
                        documents[name] = upload.json()["id"]
                    row = {field: case.get(field, "") for field in FIELDS[:6]}
                    row.update({"Pass/Fail": "Pending", "Failure reason": "Awaiting review"})
                    response = api.post("/ask", json={"document_id": documents[name], "question": case["Question"]})
                    if response.is_success:
                        answer = response.json()
                        row.update({"Actual answer": answer["answer"], "Actual source pages": ",".join(map(str, answer["source_pages"])),
                            "Supporting evidence": json.dumps(answer["evidence"], ensure_ascii=False),
                            "Actual evidence status": answer["evidence_status"], "Latency": answer["latency_ms"],
                            "Estimated cost": answer["estimated_cost_usd"], "Input tokens": answer["input_tokens"],
                            "Output tokens": answer["output_tokens"], "Thought tokens": answer["thought_tokens"]})
                    else:
                        row.update({"Pass/Fail": "Fail", "Failure reason": f"API HTTP {response.status_code}"})
                    results.append(row)
                    with output.open("w", encoding="utf-8", newline="") as stream:
                        writer = csv.DictWriter(stream, fieldnames=FIELDS)
                        writer.writeheader()
                        writer.writerows(results)
    finally:
        backend.generate, backend.DB, backend.STORE = original_generate, original_db, original_store
    print(f"Generation attempts: {attempts}. Review results in {output}")


if __name__ == "__main__":
    main()
