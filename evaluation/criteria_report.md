# Criteria verification report

This report uses the historical Orion baseline. See reviewed/live_report.md for the December live runs. The later yes/no formatting fix has local test coverage only.

## Answer accuracy · 30%

Reviewed end to end passes: 22/25 (88.0%).
Responses received: 23/25. Separate answer review: 0/0 passed.

## Multimodal understanding · 20%

Baseline pass counts by category follow. Text labels may aid visual questions. The extended fixtures remain untested live.

| Category | Passed | Reviewed | Total |
|---|---:|---:|---:|
| ambiguous | 1 | 1 | 1 |
| chart | 3 | 3 | 3 |
| diagram | 2 | 3 | 3 |
| insufficient | 1 | 1 | 1 |
| layout | 1 | 1 | 1 |
| line | 3 | 3 | 3 |
| multi-page | 2 | 2 | 2 |
| numerical | 1 | 1 | 1 |
| pie | 1 | 2 | 2 |
| scan | 0 | 1 | 1 |
| table | 4 | 4 | 4 |
| text | 3 | 3 | 3 |

## Evidence and source accuracy · 15%

Exact page sets on answered questions requiring sources: 18/21 (85.7%). Alternative relevant pages can be correct.
Independent evidence review: 0/0 passed.
Fill Answer review and Evidence review with Pass or Fail in manual_review.csv after checking the PDF. For abstentions, check whether the absence of evidence is justified.

## Reliability and edge cases · 15%

Two baseline requests returned 503 and one scan answer incorrectly abstained. Local tests cover invalid PDFs, missing evidence, retry behavior and caching. Live recovery remains unverified.

## Architecture and engineering · 10%

FastAPI provides ingestion and question endpoints. React and Streamlit use the shared Python implementation. SQLite stores local metadata and conversations. See docs/architecture.md.

## Latency and cost efficiency · 5%

Successful responses: mean 6321.3 ms, median 6025.0 ms, p95 9513.0 ms.
Recorded attempts with latency: 25; successful: 23.
Historical illustrative token subtotal: USD 0.0371038 for 100171 input and 2821 candidate output tokens at the rates recorded in multimodal_efficiency.md.
Thinking tokens and failed request usage were not recorded. This is not a bill or a current price quote.

## Documentation · 5%

See README.md, docs/architecture.md, docs/limitations.md and FINAL_AUDIT.md for setup, design and limitations.

Weights are the assignment rubric. These measurements do not determine an official grade.
