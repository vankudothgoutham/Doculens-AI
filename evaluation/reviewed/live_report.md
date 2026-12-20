# Live Gemini evaluation, 20 December 2026

Model: gemini-3.5-flash-lite. Evaluated revision: 89cf464. Each case used one generation attempt. The later yes/no formatting fix has local test coverage only.

| Set | End to end passes | Responses | Answer review | Evidence review |
|---|---:|---:|---:|---:|
| Regression | 23/25 | 24/25 | 23/25 | 24/24 |
| Independent | 13/14 | 13/14 | 13/14 | 13/13 |

Combined end to end: 36/39 (92.3%).
Successful latency: mean 6608.9 ms, median 6020.0 ms, p95 12548.0 ms.
Recorded successful usage: 175427 input and 4628 candidate output tokens across 37 responses. Thinking token counts recorded for 0 responses.
Illustrative standard paid-tier subtotal: USD 0.0642, using $0.30/million input and $2.50/million output tokens. This excludes unrecorded thinking tokens and failed request usage. Actual billing is unknown. Rates: https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite (checked 20 December 2026).

Two API requests returned HTTP 502. The saved CSV does not identify the underlying provider cause. The yes/no question on demand was marked wrong because the answer contained only a signed percentage. Evidence review includes justified abstentions. Alternative relevant pages were accepted.

Review notes and actual answers are in regression.csv and extended.csv in this folder. The independent set uses synthetic PDFs and does not establish general accuracy. Local test results are recorded separately in local_checks.md.

## Category results

| Set | Category | Pass / total |
|---|---|---:|
| Regression | ambiguous | 1/1 |
| Regression | chart | 3/3 |
| Regression | diagram | 3/3 |
| Regression | insufficient | 1/1 |
| Regression | layout | 1/1 |
| Regression | line | 2/3 |
| Regression | multi-page | 2/2 |
| Regression | numerical | 1/1 |
| Regression | pie | 2/2 |
| Regression | scan | 1/1 |
| Regression | table | 4/4 |
| Regression | text | 2/3 |
| Independent | chart | 1/1 |
| Independent | cross-page | 1/1 |
| Independent | diagram | 3/3 |
| Independent | insufficient | 1/1 |
| Independent | numerical | 2/3 |
| Independent | scan | 1/1 |
| Independent | table | 4/4 |
