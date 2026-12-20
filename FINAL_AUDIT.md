# Final technical audit

This audit records the earlier baseline. The December live evaluation is in
[evaluation/reviewed/live_report.md](evaluation/reviewed/live_report.md), and current local checks are in
[evaluation/local_checks.md](evaluation/local_checks.md). The subsequent yes/no formatting fix has local test coverage.

## Scope and baseline

The original live run remains in evaluation/live_evaluation.csv and evaluation/results.md. It passed 22 of 25 attempted questions (88%). Questions 18 and 21 received HTTP 503. Question 22 abstained despite the image on page 8 containing the reserve value. The original raw model response was not retained, so the exact reason for abstention cannot be established.

The saved server log includes a provider message about high demand. It does not conclusively tie that message to both evaluation failures. A 503 is a transient service response, not proof of a particular underlying cause.

No additional Gemini requests were made in this revision. The revised live score is **not verified**. The 25 regression cases and 14 independent cases are pending in evaluation/regression.csv and evaluation/extended_cases.csv.

## Requirement audit

| Requirement | Implementation | Test and result | Status | Limitations |
| --- | --- | --- | --- | --- |
| PDF ingestion and REST | backend/main.py | Local API tests passed | PASS | Local storage and size limits |
| Text and layout | Whole PDF passed to Gemini | Baseline text 3/3, layout 1/1 | PASS | Single synthetic document |
| Scanned pages | backend/pdf_context.py | Rendered image and page mapping test passed | NOT VERIFIED | Live scan failed at baseline; new pipeline not live tested |
| OCR | Optional Tesseract CLI | Mock OCR mapping passed | NOT VERIFIED | Tesseract not installed locally; visual fallback used |
| Tables and units | Full PDF plus evidence references | Baseline table 4/4 | PASS | Original sample used table-like text |
| Merged and continued tables | extended/harbor_tables.pdf | Physical merged cells and second page generated | NOT VERIFIED | Live questions pending |
| Charts | PDF and supplemental images | Baseline chart 3/3, line 3/3, pie 1/2 | PASS | Pie included a service failure; text labels may aid answers |
| Image diagrams | extended/station_images.pdf | Two image-only diagrams generated | NOT VERIFIED | Baseline diagram 2/3; image-only live tests pending |
| Numerical reasoning | backend/calculation.py | Decimal operations and invalid denominator tests passed | PASS | Extracted values still need model evidence review |
| Cross-page reasoning | Whole PDF input | Baseline multi-page 2/2 | PASS | Revised live regression pending |
| Evidence and page references | validate_evidence in backend/main.py | Invalid pages and text quotes rejected in tests | PASS | Visual regions are not independently verified |
| Insufficient evidence | validate_evidence | Local invalid evidence tests passed; baseline unsupported and ambiguous 2/2 | PASS | Scan false abstention remains unverified after changes |
| Transient failures | backend/gemini_service.py | Mock 503 then success, timeout then success, 429 no retry passed | PASS | No live outage recovery verified |
| Latency and cost | Events, optional token rates and cache | Cache and cost tests passed | PASS | Revised live latency and billed cost unknown |
| Frontend | React workspace and Evaluation.tsx | TypeScript and Vite build passed | PASS | Full browser interaction after changes not verified |
| Evaluation | Baseline and pending sets | 25 baseline attempts, 25 regression cases, 14 independent cases | NOT VERIFIED | No revised live evaluation |
| Documentation and setup | README, docs, start.bat | Documentation reviewed | PASS | Fresh clone on another machine not tested |

## Measurements

- Baseline answer correctness among returned answers: 22/23 (95.7%).
- Baseline exact expected page-set match: 20/23 (87.0%). Two alternative page sets were accepted on review.
- Baseline successful response mean: 6.32 seconds; median 6.03 seconds; p95 9.51 seconds.
- Baseline token subtotal at published standard paid rates: approximately USD 0.0371. Thinking tokens and failed requests were not recorded. This is not a billed amount.
- Local pytest: 18 passed, including mocked recovery and cache tests. Frontend production build passed. Local health, frontend and evaluation summary endpoints returned HTTP 200. Browser automation was unavailable in this chat.

## Internal weighted assessment

This is a provisional engineering estimate, not Klarixa's grade or a new live accuracy score.

| Criterion | Weight | Estimated points | Basis |
| --- | ---: | ---: | --- |
| Answer accuracy | 30 | 26.4 | Baseline 22/25 end-to-end passes |
| Multimodal understanding | 20 | 12.0 | Judgment credit for implemented modalities; scans and image-only merged-table cases remain unverified |
| Evidence and source accuracy | 15 | 13.0 | Baseline exact page-set match 20/23 |
| Reliability | 15 | 11.3 | Judgment credit for validation and mocked retry recovery; live recovery unverified |
| Architecture | 10 | 8.0 | Judgment credit for modular local processing and API boundaries |
| Latency and cost | 5 | 3.0 | Baseline latency and token subtotal available; revised cost unmeasured |
| Documentation | 5 | 4.0 | Setup, architecture and audit present; fresh deployment unverified |
| Total | 100 | 77.7 | Heuristic estimate only |

## Remaining work

Run the 25 regression questions and 14 independent questions when an approved free quota is established. Review evidence against each PDF before grading. Prioritize the three original failures. Test the actual browser workflow and image-only evidence. Do not treat pending cases as passes.
