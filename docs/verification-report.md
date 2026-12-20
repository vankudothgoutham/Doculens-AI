# Latest evaluation

The live evaluation is recorded in [results](../evaluation/results.md) and [reviewed answers](../evaluation/live_evaluation.csv). The earlier local verification follows.

# Verification report

## Local checks

- pytest: 9 passed, 1 dependency deprecation warning. AI responses in tests are mocked.
- React TypeScript and Vite production build: passed.
- Running frontend and backend health: HTTP 200.
- Uploaded the 8-page synthetic PDF through POST /ingest: HTTP 200.
- All eight page previews returned HTTP 200 with image/png. Test document deleted successfully.
- The final page has an embedded image and no extracted text. Pages 4 to 7 contain drawing objects.
- 25 evaluation questions prepared across 12 categories. Reviewed live results: 0.

## Assignment status

| Requirement | Status | Evidence and limitation |
| --- | --- | --- |
| PDF ingestion and storage | PASS | Local HTTP upload and lifecycle tests |
| REST endpoints | PASS | Automated tests and local health and preview requests |
| Text and layout understanding | NOT VERIFIED | Full PDF input implemented; no live answer assessed |
| Scanned pages | NOT VERIFIED | Image-only page exists; OCR answer accuracy unmeasured |
| Tables and merged headers | NOT VERIFIED | Sample has table-like text across pages; true merged-cell layout needs a stronger fixture |
| Charts and graphs | NOT VERIFIED | Sample contains drawings; model interpretation unmeasured |
| Images and diagrams | NOT VERIFIED | Diagram and scan present; model interpretation unmeasured |
| Numerical reasoning | NOT VERIFIED | Steps requested from model; no independent arithmetic verification |
| Cross-page reasoning | NOT VERIFIED | Whole PDF supplied; source completeness unmeasured |
| Evidence page validation | PASS | Unit tests reject invalid page and mismatched text |
| Semantic abstention | NOT VERIFIED | Local fallback tested; live behavior unmeasured |
| Latency and cost | PASS | Local event latency and optional rate calculation tested; actual billing unknown |
| Evaluation | NOT VERIFIED | 25 questions prepared, zero reviewed live answers |
| Architecture and setup | PASS | README and architecture documented, production build passed |

## Live model

The one previously authorized generation request with gemini-2.5-flash returned HTTP 404. Google said that model was no longer available to new users. gemini-3.5-flash-lite is configured and its metadata was accessible. No successful generation with the replacement has been verified.

No additional generation requests were made for this verification. The account's free-tier billing status was not established. Do not report accuracy or claim the assignment is fully verified until live answers and evidence have been reviewed.
