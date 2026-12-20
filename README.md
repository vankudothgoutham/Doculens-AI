# DocuLens AI

DocuLens answers questions about PDF text, tables, charts and diagrams. It returns page references and supporting evidence so readers can check the answer. This project addresses the Klarixa document intelligence assignment.

## Features

Upload and select PDFs, ask questions, review conversation history and open cited pages. The backend validates page numbers and checks text excerpts against extracted text. Visual evidence descriptions need human review.

## Technology

React, TypeScript and Vite provide the interface. FastAPI handles requests, PyMuPDF reads and renders PDFs, SQLite stores metadata and conversations, and Google Gemini processes the original PDF.

## Architecture

```mermaid
flowchart LR
  R[React workspace] -->|REST| F[FastAPI]
  F --> P[PyMuPDF]
  F --> S[(SQLite and PDF files)]
  F --> G[Gemini PDF generation]
  G --> F
```

## Installation

Install Python 3.12 and Node.js with npm. Open PowerShell in the project folder.

```powershell
cd "C:\Users\iamgu\OneDrive\Documents\ChatGPT\Bag_purchase\Klarixa_PDF_RAG"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend/web install
```

For a fresh clone, copy the example configuration and enter your own key in Notepad.

```powershell
Copy-Item .env.example .env
notepad .env
```

Keep an existing .env file if you already have one. Set GEMINI_API_KEY and GEMINI_MODEL. The current default is gemini-3.5-flash-lite. Check your Google project quota and billing tier before generating answers.

## How to run

### Develop in VS Code

Open the `Klarixa_PDF_RAG` folder with **File → Open Folder**. Install the recommended Python and Python Debugger extensions when prompted. Select the `.venv` Python interpreter if VS Code asks.

Use **Terminal → Run Task → DocuLens: Start app** to start the API and web interface. Open http://127.0.0.1:5173 in your browser. Stop the two tasks with **Terminal → Terminate Task** when finished.

For debugging, open **Run and Debug**, select **DocuLens: Debug full app**, and press F5. The browser configuration uses Chrome. If Chrome is unavailable, start the app task and open the URL in your usual browser.

The task menu also includes Python tests, a frontend build and dependency installation. For a fresh checkout, create `.venv` and install dependencies using the commands above before starting the app.

### Command line

```powershell
.\start.bat
```

Open http://127.0.0.1:5173. API documentation is at http://127.0.0.1:8001/docs. Keep the server windows open. For manual startup, run these in separate terminals from the project folder.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

```powershell
cd frontend\web
npm run dev -- --port 5173 --strictPort
```

Select New document, choose a PDF and ask a question. Select a page citation to view its source.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | Local service status |
| POST | /ingest | Validate and store a PDF |
| POST | /ask | Answer using a document ID |
| GET | /documents | List documents |
| GET, PATCH, DELETE | /documents/{id} | Read, rename or delete |
| GET | /documents/{id}/pages/{page} | Render a physical PDF page |
| GET | /documents/{id}/download | Download the original |
| GET, DELETE | /documents/{id}/messages | Read or clear conversation |
| GET | /metrics | Local activity |
| GET | /evaluation/results | Evaluation records |

## Evaluation results

Run `python -m pytest -q` and `npm --prefix frontend/web run build`. Tests use synthetic PDFs and mocked AI responses. See evaluation/results.md and docs/assignment-checklist.md. The live synthetic evaluation received 23 responses from 25 attempts. See evaluation/results.md for reviewed results and evaluation/live_evaluation.csv for individual records.

## Design decisions

The whole PDF is passed to Gemini to retain visual layout and cross-page context. Page rendering and text checks run locally. This avoids a separate retrieval index for modest documents. The model returns structured evidence, and the backend rejects missing pages and unmatched text quotes. Pages with little embedded text are rendered and supplied as supplemental images. If Tesseract is on PATH, its transcription is included and can be checked against text evidence. The original PDF remains part of the request.

## Limitations

PDFs are limited to 30 MB and 500 pages. Visual evidence and calculations can be wrong and require review. Model access can change. Whole-document requests can be costly. Cost estimates require configured token rates and do not represent billed amounts. Local storage is intended for a single user.


## Scan processing and reliability

Tesseract is optional. When it is absent, rendered pages are still sent to the multimodal model. Up to eight low-text pages receive supplemental images per document. The PDF renderer respects the page rotation; sideways content inside an image may still be difficult to read. OCR and visual evidence can be inaccurate.

Gemini requests use a bounded retry for transient errors and timeouts. Quota and credential errors are not retried. Validated sufficient answers are cached in memory for 15 minutes, keyed by document, question and model. Regenerate bypasses the cache. Calculations can use a limited set of deterministic operations on model-extracted values, which still require evidence review.

## Evaluation sets

The original 22/25 baseline remains in evaluation/live_evaluation.csv. The revised regression set and independent fixtures are pending in evaluation/regression.csv and evaluation/extended_cases.csv. The new pipeline has not been live evaluated. See FINAL_AUDIT.md for the measured baseline, local tests, limitations and provisional weighted assessment.

Run local checks with python -m pytest -q and npm --prefix frontend/web run build. The test suite uses mocked model responses and makes no Gemini requests.

## Review the assignment criteria

Run `python -m evaluation.verify_local` to record local Python tests and the React build in `evaluation/local_checks.md` and `evaluation/local_checks.json`. This command clears the Gemini key for its child processes. Live results remain in `evaluation/live_evaluation.csv` and the criteria report. The dashboard displays local checks separately. Running a live evaluation requires separate authorization as described below.

The historical live report is `evaluation/results.md`. Its 20/23 exact page matches include two correct abstentions with empty page sets. The criteria report counts only questions requiring sources, giving 18/21. Separate evidence review for that historical run remains pending.

The December live runs and manual review are in `evaluation/reviewed/live_report.md`, `regression.csv` and `extended.csv`. These describe revision `89cf464`. The later yes/no formatting change has local test coverage and awaits a future authorized live run. Local verification is recorded in `evaluation/local_checks.md`.

See [evaluation/criteria_report.md](evaluation/criteria_report.md) for the seven weighted criteria and the recorded baseline. Run `python -m evaluation.build_report --init-review` to refresh the report and create `evaluation/manual_review.csv` if it does not exist. Review each answer and its cited PDF pages, then enter `Pass` or `Fail` in the separate Answer review and Evidence review columns. Run `python -m evaluation.build_report` again to include those judgments. The command makes no model requests.

The baseline is one synthetic PDF. The updated pipeline and extended fixtures still need an approved live evaluation. Local tests cannot establish visual answer accuracy. Request latency is recorded in milliseconds. Optional `GEMINI_INPUT_USD_PER_MILLION` and `GEMINI_OUTPUT_USD_PER_MILLION` settings enable estimated costs using the rates you supply. Missing rates leave cost unknown. Estimates can differ from billed usage.

For a new live evaluation, first obtain approval for the number of potentially billable requests. The `evaluation.run_pending` command accepts `--set regression` for 25 cases or `--set extended` for 14 cases and requires `--authorize-max-requests` with a sufficient budget. It writes a new CSV under `evaluation/runs` and never changes the saved baseline. Review answers and evidence against the PDFs before marking passes. Each generation uses one attempt. The command does not change billing settings.
