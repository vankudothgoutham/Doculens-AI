# Live evaluation results

Model: gemini-3.5-flash-lite. Dataset: orion_review.pdf. All 25 questions were attempted once through the FastAPI question endpoint using real Gemini generation.

- Responses received: 23/25
- Reviewed end-to-end passes: 22/25 (88.0%)
- Reviewed end-to-end passes among responses: 22/23 (95.7%), including correct abstentions
- Exact expected page-set matches among responses: 20/23 (87.0%), including two empty page sets for abstentions
- Exact page-set matches on questions requiring sources: 18/21 (85.7%)
- Average successful response latency: 6.32 seconds
- Estimated cost: unavailable; no token rates were configured. Actual billing was not measured.

## Review notes
Questions 9 and 13 cite additional or alternative relevant pages. Their answers and evidence were accepted on review, although their page sets differ from the expected sets.
Questions 18 and 21 returned HTTP 503. Question 22 missed the scanned text on page 8. No retries were made within the 25-attempt budget.

## Pass rate by category
| Category | Pass / total |
| --- | --- |
| ambiguous | 1 / 1 |
| chart | 3 / 3 |
| diagram | 2 / 3 |
| insufficient | 1 / 1 |
| layout | 1 / 1 |
| line | 3 / 3 |
| multi-page | 2 / 2 |
| numerical | 1 / 1 |
| pie | 1 / 2 |
| scan | 0 / 1 |
| table | 4 / 4 |
| text | 3 / 3 |

## Limits
One synthetic document and one model run do not establish general accuracy. The sample has table-like text rather than true merged table cells. Independent documents and stronger visual fixtures are still needed. Visual evidence was reviewed against the sample, without automated region verification.

See live_evaluation.csv for individual answers, evidence and review decisions. Mocked pytest results are separate.
