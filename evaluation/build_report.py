"""Build an offline report from saved results. No model requests are made."""
import argparse
import csv
from pathlib import Path

from backend.evaluation_metrics import summarize, token_subtotal

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "evaluation"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def percent(value):
    return f"{100 * value:.1f}%" if value is not None else "Not measured"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-review", action="store_true", help="Create a separate manual review file if absent")
    args = parser.parse_args()
    rows = read_csv(DIRECTORY / "live_evaluation.csv")
    review_path = DIRECTORY / "manual_review.csv"
    if args.init_review and not review_path.exists():
        fields = ["Test ID", "Question", "Expected answer", "Actual answer", "Expected source pages",
                  "Actual source pages", "Supporting evidence", "Answer review", "Evidence review", "Review notes"]
        with review_path.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
    if review_path.exists():
        reviews = {r["Test ID"]: r for r in read_csv(review_path)}
        for row in rows:
            review = reviews.get(row["Test ID"], {})
            for field in ("Answer review", "Evidence review"):
                row[field] = review.get(field, "")
    stats = summarize(rows)
    latency = stats["successful_latency"]
    usage = token_subtotal(read_csv(DIRECTORY / "usage_snapshot.csv"), .30, 2.50)
    lines = ["# Criteria verification report", "",
             "This report uses the historical Orion baseline. See reviewed/live_report.md for the December live runs. "
             "The later yes/no formatting fix has local test coverage only.", "",
             "## Answer accuracy · 30%", "",
             f"Reviewed end to end passes: {stats['passed']}/{stats['reviewed']} ({percent(stats['end_to_end_rate'])}).",
             f"Responses received: {stats['answered']}/{stats['total']}. Separate answer review: "
             f"{stats['answer_review']['passed']}/{stats['answer_review']['reviewed']} passed.", "",
             "## Multimodal understanding · 20%", "",
             "Baseline pass counts by category follow. Text labels may aid visual questions. The extended fixtures remain untested live.", "",
             "| Category | Passed | Reviewed | Total |", "|---|---:|---:|---:|"]
    for name, group in stats["categories"].items():
        lines.append(f"| {name} | {group['passed']} | {group['reviewed']} | {group['total']} |")
    lines += ["", "## Evidence and source accuracy · 15%", "",
              f"Exact page sets on answered questions requiring sources: {stats['exact_page_matches']}/{stats['page_cases']} "
              f"({percent(stats['exact_page_accuracy'])}). Alternative relevant pages can be correct.",
              f"Independent evidence review: {stats['evidence_review']['passed']}/{stats['evidence_review']['reviewed']} passed.",
              "Fill Answer review and Evidence review with Pass or Fail in manual_review.csv after checking the PDF. "
              "For abstentions, check whether the absence of evidence is justified.", "",
              "## Reliability and edge cases · 15%", "",
              "Two baseline requests returned 503 and one scan answer incorrectly abstained. Local tests cover invalid PDFs, "
              "missing evidence, retry behavior and caching. Live recovery remains unverified.", "",
              "## Architecture and engineering · 10%", "",
              "FastAPI provides ingestion and question endpoints. React and Streamlit use the shared Python implementation. "
              "SQLite stores local metadata and conversations. See docs/architecture.md.", "",
              "## Latency and cost efficiency · 5%", "",
              f"Successful responses: mean {latency['mean_ms']} ms, median {latency['median_ms']} ms, p95 {latency['p95_ms']} ms.",
              f"Recorded attempts with latency: {stats['latency']['count']}; successful: {latency['count']}.",
              f"Historical illustrative token subtotal: USD {usage['subtotal_usd']} for {usage['input_tokens']} input and "
              f"{usage['candidate_output_tokens']} candidate output tokens at the rates recorded in multimodal_efficiency.md.",
              "Thinking tokens and failed request usage were not recorded. This is not a bill or a current price quote.", "",
              "## Documentation · 5%", "",
              "See README.md, docs/architecture.md, docs/limitations.md and FINAL_AUDIT.md for setup, design and limitations.", "",
              "Weights are the assignment rubric. These measurements do not determine an official grade."]
    (DIRECTORY / "criteria_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote evaluation/criteria_report.md")


if __name__ == "__main__":
    main()
