# Demonstration guide

Start the local services with start.bat. Open http://127.0.0.1:5173. Upload a PDF from test_documents, ask a question, then select a page citation. Open Evaluation to inspect the baseline and pending regression sets.

For a short demonstration, use a synthetic document and ask a question whose answer is visible on the source page. A live question sends the PDF to Gemini and uses API quota. Review the evidence before presenting the answer.

The extended fixtures are in test_documents/extended. Expected answers are in evaluation/extended_cases.csv. Those cases have not been run against Gemini.
