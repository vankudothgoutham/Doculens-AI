# Current live results

See [evaluation results](../evaluation/results.md) for the 25 attempted questions. One synthetic PDF was tested. The earlier implementation audit follows.

# Assignment audit

| Requirement | Implementation | Check and result | Status | Limitation |
| --- | --- | --- | --- | --- |
| PDF upload and storage | backend/main.py ingest | Local upload returned 200; pytest lifecycle passed | PASS | 30 MB and 500 page limits |
| REST question endpoint | backend/main.py ask | Mocked response and invalid input tests passed | PASS | Live generation with replacement unverified |
| Answer contract | AnswerResponse and validate_evidence | Mocked answer and invalid quote/page tests passed | PASS | Visual claims require review |
| Text and layout | Original PDF passed to Gemini | No successful live generation | NOT VERIFIED | Multi-column accuracy unmeasured |
| Scanned pages | Original PDF passed to Gemini | No successful live generation | NOT VERIFIED | OCR accuracy unmeasured |
| Tables and merged headers | Original PDF passed to Gemini | No successful live generation | NOT VERIFIED | Multi-page table accuracy unmeasured |
| Charts and graphs | Original PDF passed to Gemini | No successful live generation | NOT VERIFIED | Values and legends need live review |
| Images and diagrams | Original PDF passed to Gemini | No successful live generation | NOT VERIFIED | Relationships need live review |
| Numerical reasoning | Calculation steps requested | No successful live generation | NOT VERIFIED | No independent arithmetic check |
| Cross-page reasoning | Full document sent | No successful live generation | NOT VERIFIED | Source completeness unmeasured |
| Insufficient evidence | validate_evidence | Invalid quote and page tests passed | PASS | Semantic abstention requires live review |
| Source previews | preview endpoint | Local PNG response and invalid page test passed | PASS | Browser citation interaction unverified |
| Observability | event and estimated_cost | Cost formula unit test passed | PASS | Rates optional; billed cost unavailable |
| Evaluation | evaluation/evaluation.csv | 25 expected cases prepared | NOT VERIFIED | No reviewed live results |
| Frontend | frontend/web | Production build and HTTP response passed | PASS | Full browser answer journey unverified |
| Architecture and setup | README.md and docs | Setup and diagram documented | PASS | Clone on another machine unverified |

Local pytest run: 9 passed. The tests use mocked AI responses.
