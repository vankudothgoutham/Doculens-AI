"""Summarize reviewed evaluation records without calling a model."""
import math
from collections import defaultdict
from statistics import mean, median


def latency_summary(values):
    times = sorted(float(v) for v in values if v is not None and str(v).strip())
    if not times:
        return {"count": 0, "mean_ms": None, "median_ms": None, "p95_ms": None}
    return {"count": len(times), "mean_ms": round(mean(times), 1),
            "median_ms": median(times), "p95_ms": times[math.ceil(.95 * len(times)) - 1]}


def page_set(value):
    return {s.strip() for s in (value or "").split(",") if s.strip()}


def summarize(rows):
    reviewed = [r for r in rows if r.get("Pass/Fail") in ("Pass", "Fail")]
    answered = [r for r in rows if r.get("Actual answer")]
    page_cases = [r for r in answered if page_set(r.get("Expected source pages"))]
    matches = sum(page_set(r.get("Actual source pages")) == page_set(r.get("Expected source pages")) for r in page_cases)
    groups = defaultdict(list)
    for row in rows:
        groups[row.get("Category", "unknown")].append(row)
    def reviews(field):
        values = [r.get(field) for r in rows if r.get(field) in ("Pass", "Fail")]
        return {"reviewed": len(values), "passed": values.count("Pass"),
                "accuracy": values.count("Pass") / len(values) if values else None}
    return {"total": len(rows), "reviewed": len(reviewed),
            "passed": sum(r["Pass/Fail"] == "Pass" for r in reviewed), "answered": len(answered),
            "end_to_end_rate": sum(r["Pass/Fail"] == "Pass" for r in reviewed) / len(reviewed) if reviewed else None,
            "exact_page_matches": matches, "page_cases": len(page_cases),
            "exact_page_accuracy": matches / len(page_cases) if page_cases else None,
            "answer_review": reviews("Answer review"), "evidence_review": reviews("Evidence review"),
            "latency": latency_summary(r.get("Latency") for r in rows),
            "successful_latency": latency_summary(r.get("Latency") for r in answered),
            "categories": {name: {"total": len(group),
                "passed": sum(r.get("Pass/Fail") == "Pass" for r in group),
                "reviewed": sum(r.get("Pass/Fail") in ("Pass", "Fail") for r in group)}
                for name, group in sorted(groups.items())}}


def token_subtotal(rows, input_rate, output_rate):
    """Estimate only recorded tokens at explicitly supplied USD per million rates."""
    if not rows:
        return None
    inputs = sum(int(r["Input tokens"]) for r in rows)
    outputs = sum(int(r["Candidate output tokens"]) for r in rows)
    return {"input_tokens": inputs, "candidate_output_tokens": outputs,
            "subtotal_usd": round((inputs * input_rate + outputs * output_rate) / 1_000_000, 8)}
