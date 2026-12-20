# Multimodal and efficiency review

## Multimodal understanding

The live evaluation used one eight-page synthetic PDF. Table questions passed 4/4, chart questions 3/3, line questions 3/3, pie questions 1/2, diagram questions 2/3 and the scan question 0/1. Two failures were HTTP 503, including one pie and one diagram question. The scan answer was an incorrect abstention.

These are task outcomes, not proof of independent visual recognition. The tables and diagram had accompanying text. The pie values were also stated in text. The sample did not contain genuine merged table cells. Seven responses included a chart, image or diagram evidence label, but a label alone does not prove visual reasoning.

## Latency

For the 23 successful responses, mean latency was 6.32 seconds, median 6.03 seconds and nearest-rank 95th percentile 9.51 seconds. These are backend question times and exclude the two failed requests and upload time. Results describe one sequential run.

## Cost estimate

The successful request logs contained 100,171 input tokens and 2,821 candidate output tokens. At the published standard paid-tier rates of USD 0.30 per million input tokens and USD 2.50 per million output tokens, the subtotal is approximately USD 0.0371.

This is an illustrative paid-tier subtotal, not a bill. Thinking tokens and failed-request usage were not captured, so the full paid-tier estimate may be higher. Google lists a free tier, but the account's billing tier was not verified. No billing settings were changed.

Source: https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite

## Remaining checks

Use a separate PDF with actual merged cells, chart-only values, a diagram without explanatory prose and a scanned page. Evaluate against manually checked answers. Record prompt, candidate and thinking token counts for every request, including failures where available. Compare cost and latency on larger PDFs before making general efficiency claims.

The source token snapshot is transcribed from the evaluation request logs. Run python -m evaluation.efficiency_report to reproduce the calculations without API calls.
