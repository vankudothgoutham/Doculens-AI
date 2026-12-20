"""Apply the recorded human review of the December evaluation runs. No API calls."""
import argparse
import csv
import json
from pathlib import Path

from backend.evaluation_metrics import summarize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation" / "reviewed"

# Decisions follow visual inspection of the source PDFs and the saved answers.
REGRESSION = [
    (1, "Pass", "Pass", "Page 1 states the pilot began in March."),
    (2, "Pass", "Pass", "Page 1 names Mira as owner."),
    (3, "Pass", "Pass", "Page 1 gives July for phase two."),
    (4, "Fail", "Not reviewed", "API returned 502; no answer or evidence."),
    (5, "Pass", "Pass", "Page 2 Q1 total is 10."),
    (6, "Pass", "Pass", "Page 2 Q2 North is 7."),
    (7, "Pass", "Pass", "Page 3 Q3 South is 9."),
    (8, "Pass", "Pass", "Page 3 Q4 North is 11."),
    (9, "Pass", "Pass", "Pages 3 and 4 show Q4 at 24; chart compares all quarters."),
    (10, "Pass", "Pass", "Pages 2 and 3 total 10 + 15 + 18 + 24 = 67."),
    (11, "Pass", "Pass", "Page 4 Q4 bar is labelled 24."),
    (12, "Pass", "Pass", "Page 4 Q1 is the smallest bar."),
    (13, "Pass", "Pass", "Pages 2 and 3 show 10 and 24; difference is 14. Alternative to chart page 4."),
    (14, "Pass", "Pass", "Page 5 April is the highest point at 42."),
    (15, "Pass", "Pass", "Page 5 March is labelled 23."),
    (16, "Fail", "Pass", "Page 5 shows 26 to 23. The answer gives a signed percentage without directly answering yes."),
    (17, "Pass", "Pass", "Page 6 lists research at 50%, the largest share."),
    (18, "Pass", "Pass", "Page 6 lists support at 20%."),
    (19, "Pass", "Pass", "Page 7 connects Sensor to Gateway."),
    (20, "Pass", "Pass", "Page 7 shows Analyzer sending alerts to Operator."),
    (21, "Pass", "Pass", "Page 7 connects Gateway to Analyzer."),
    (22, "Pass", "Pass", "The rendered scan on page 8 states 37 units."),
    (23, "Pass", "Pass", "Pages 2 and 3 show 10 and 24; growth is 140%."),
    (24, "Pass", "Pass", "The best result is ambiguous; the document gives no selection criterion."),
    (25, "Pass", "Pass", "The document does not state a CEO salary."),
]
EXTENDED = [
    (1, "Pass", "Pass", "Harbor page 1 header states tonnes."),
    (2, "Pass", "Pass", "Harbor page 1 East June is 16."),
    (3, "Pass", "Pass", "Harbor page 1 East August is 20."),
    (4, "Pass", "Pass", "Harbor page 2 West May is 8."),
    (5, "Fail", "Not reviewed", "API returned 502; no answer or evidence."),
    (6, "Pass", "Pass", "Harbor pages 1 and 2 show May values 12 and 8."),
    (7, "Pass", "Pass", "Station page 1 connects Intake to Filter."),
    (8, "Pass", "Pass", "Station page 1 connects Filter to Tank."),
    (9, "Pass", "Pass", "Station page 2 shows C at 28 kg, above A and B."),
    (10, "Pass", "Pass", "Station page 3 connects Radiator to Return."),
    (11, "Pass", "Pass", "Station page 2 shows C 28 and A 12; difference is 16 kg."),
    (12, "Pass", "Pass", "Reservoir page 3 contains the rotated text stating 12 litres."),
    (13, "Pass", "Pass", "Reservoir pages 1 and 2 show 45 and 30 litres."),
    (14, "Pass", "Pass", "The reservoir owner is not stated; abstention is appropriate."),
]


def review(source, name, decisions):
    with source.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    judgments = {str(i): (a, e, note) for i, a, e, note in decisions}
    if len(rows) != len(judgments) or {r["Test ID"] for r in rows} != set(judgments):
        raise ValueError("Run does not match the reviewed case IDs")
    for row in rows:
        answer, evidence, note = judgments[row["Test ID"]]
        row.update({"Answer review": answer, "Evidence review": evidence, "Review notes": note,
                    "Pass/Fail": "Pass" if answer == evidence == "Pass" else "Fail"})
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regression", type=Path, required=True)
    parser.add_argument("--extended", type=Path, required=True)
    args = parser.parse_args()
    if args.regression.name != "regression-20261220T164300Z-4ae8203e.csv" or args.extended.name != "extended-20261220T164540Z-e495918a.csv":
        raise SystemExit("These judgments apply only to the recorded December runs.")
    sets = {"Regression": review(args.regression, "regression", REGRESSION),
            "Independent": review(args.extended, "extended", EXTENDED)}
    lines = ["# Live Gemini evaluation, 20 December 2026", "",
             "Model: gemini-3.5-flash-lite. Evaluated revision: 89cf464. "
             "Each case used one generation attempt. The later yes/no formatting fix has local test coverage only.", "",
             "| Set | End to end passes | Responses | Answer review | Evidence review |", "|---|---:|---:|---:|---:|"]
    all_rows = []
    for name, rows in sets.items():
        all_rows.extend(rows)
        stats = summarize(rows)
        answers = [r for r in rows if r["Answer review"] in ("Pass", "Fail")]
        evidence = [r for r in rows if r["Evidence review"] in ("Pass", "Fail")]
        lines.append(f"| {name} | {stats['passed']}/{stats['total']} | {stats['answered']}/{stats['total']} | "
                     f"{sum(r['Answer review']=='Pass' for r in answers)}/{len(answers)} | "
                     f"{sum(r['Evidence review']=='Pass' for r in evidence)}/{len(evidence)} |")
    stats = summarize(all_rows)
    usage = [r for r in all_rows if r["Input tokens"] and r["Output tokens"]]
    inputs = sum(int(r["Input tokens"]) for r in usage)
    outputs = sum(int(r["Output tokens"]) for r in usage)
    thoughts = [r for r in usage if r["Thought tokens"]]
    subtotal = (inputs * .30 + outputs * 2.50) / 1_000_000
    (OUT / "summary.json").write_text(json.dumps({"sets": {name: summarize(rows) for name, rows in sets.items()},
        "combined": stats, "input_tokens": inputs, "candidate_output_tokens": outputs,
        "illustrative_paid_subtotal_usd": round(subtotal, 7)}, indent=2) + "\n", encoding="utf-8")
    lines += ["", f"Combined end to end: {stats['passed']}/{stats['total']} ({100*stats['end_to_end_rate']:.1f}%).",
              f"Successful latency: mean {stats['successful_latency']['mean_ms']} ms, "
              f"median {stats['successful_latency']['median_ms']} ms, p95 {stats['successful_latency']['p95_ms']} ms.",
              f"Recorded successful usage: {inputs} input and {outputs} candidate output tokens across {len(usage)} responses. "
              f"Thinking token counts recorded for {len(thoughts)} responses.",
              f"Illustrative standard paid-tier subtotal: USD {subtotal:.4f}, using $0.30/million input and $2.50/million output tokens. "
              "This excludes unrecorded thinking tokens and failed request usage. Actual billing is unknown. "
              "Rates: https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite (checked 20 December 2026).", "",
              "Two API requests returned HTTP 502. The saved CSV does not identify the underlying provider cause. "
              "The yes/no question on demand was marked wrong because the answer contained only a signed percentage. "
              "Evidence review includes justified abstentions. Alternative relevant pages were accepted.", "",
              "Review notes and actual answers are in regression.csv and extended.csv in this folder. "
              "The independent set uses synthetic PDFs and does not establish general accuracy. "
              "Local test results are recorded separately in local_checks.md."]
    lines += ["", "## Category results", "", "| Set | Category | Pass / total |", "|---|---|---:|"]
    for name, rows in sets.items():
        for category, group in summarize(rows)["categories"].items():
            lines.append(f"| {name} | {category} | {group['passed']}/{group['total']} |")
    (OUT / "live_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote evaluation/reviewed reports")


if __name__ == "__main__":
    main()
