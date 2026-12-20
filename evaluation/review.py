"""Record the manual review of this specific live evaluation run."""
import csv
from pathlib import Path
from statistics import mean
from collections import defaultdict

root=Path(__file__).resolve().parents[1]
path=root/"evaluation"/"live_evaluation.csv"
with path.open(encoding="utf-8",newline="") as f:
    reader=csv.DictReader(f)
    fields=reader.fieldnames
    rows=list(reader)
# Review compared answers, cited regions and the eight-page synthetic PDF.
failures={
    18:"Gemini returned HTTP 503; no answer received.",
    21:"Gemini returned HTTP 503; no answer received.",
    22:"The scan on page 8 states 37 units; the model abstained."
}
for row in rows:
    number=int(row["Test ID"])
    row["Pass/Fail"]="Fail" if number in failures else "Pass"
    row["Failure reason"]=failures.get(number,"")
    if number in (18,21):
        row["Latency"]={18:4340,21:5571}[number]
with path.open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
answered=[r for r in rows if r["Actual answer"]]
passed=sum(r["Pass/Fail"]=="Pass" for r in rows)
def pages(s): return set(x.strip() for x in s.split(",") if x.strip())
exact=sum(pages(r["Actual source pages"])==pages(r["Expected source pages"]) for r in answered)
latency=mean(float(r["Latency"]) for r in answered)
by=defaultdict(list)
for r in rows: by[r["Category"]].append(r)
lines=["# Live evaluation results","",
"Model: gemini-3.5-flash-lite. Dataset: orion_review.pdf. All 25 questions were attempted once through the FastAPI question endpoint using real Gemini generation.",
"",
f"- Responses received: {len(answered)}/25",
f"- Reviewed end-to-end passes: {passed}/25 ({100*passed/25:.1f}%)",
f"- Reviewed end-to-end passes among responses: {passed}/{len(answered)} ({100*passed/len(answered):.1f}%), including correct abstentions",
f"- Exact expected page-set matches among responses: {exact}/{len(answered)} ({100*exact/len(answered):.1f}%)",
f"- Average successful response latency: {latency/1000:.2f} seconds",
"- Estimated cost: unavailable; no token rates were configured. Actual billing was not measured.",
"",
"## Review notes",
"Questions 9 and 13 cite additional or alternative relevant pages. Their answers and evidence were accepted on review, although their page sets differ from the expected sets.",
"Questions 18 and 21 returned HTTP 503. Question 22 missed the scanned text on page 8. No retries were made within the 25-attempt budget.",
"",
"## Pass rate by category",
"| Category | Pass / total |","| --- | --- |"]
for category,items in sorted(by.items()):
    lines.append(f"| {category} | {sum(r['Pass/Fail']=='Pass' for r in items)} / {len(items)} |")
lines.extend(["","## Limits",
"One synthetic document and one model run do not establish general accuracy. The sample has table-like text rather than true merged table cells. Independent documents and stronger visual fixtures are still needed. Visual evidence was reviewed against the sample, without automated region verification.",
"","See live_evaluation.csv for individual answers, evidence and review decisions. Mocked pytest results are separate."])
(root/"evaluation"/"results.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("Responses",len(answered),"passes",passed,"exact page matches",exact,"mean latency ms",round(latency,1))
