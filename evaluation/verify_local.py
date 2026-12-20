"""Run local checks and save results separately from live model evaluations."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "evaluation"


def check(name, command, cwd, env):
    start = time.perf_counter()
    try:
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, check=False)
        output = result.stdout + "\n" + result.stderr
        match = re.search(r"(\d+ passed(?:, \d+ (?:failed|skipped|warnings?))*)", output)
        return {"name": name, "status": "Passed" if result.returncode == 0 else "Failed",
                "exit_code": result.returncode, "duration_ms": round((time.perf_counter() - start) * 1000),
                "summary": match.group(1) if match else f"Exit code {result.returncode}"}
    except OSError:
        return {"name": name, "status": "Failed", "exit_code": None,
                "duration_ms": round((time.perf_counter() - start) * 1000), "summary": "Command could not start"}


def main():
    env = os.environ.copy()
    # An empty value prevents dotenv from loading the local key during these checks.
    env["GEMINI_API_KEY"] = ""
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm") or "npm"
    checks = [check("Python tests (mocked AI)", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], ROOT, env),
              check("React production build", [npm, "run", "build"], ROOT / "frontend" / "web", env)]
    report = {"checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "scope": "Local checks only. No live Gemini evaluation.", "checks": checks}
    (DIRECTORY / "local_checks.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Local verification", "", report["scope"], "", f"Checked at {report['checked_at_utc']}.", "",
             "| Check | Result | Duration | Detail |", "|---|---|---:|---|"]
    for item in checks:
        lines.append(f"| {item['name']} | {item['status']} | {item['duration_ms']} ms | {item['summary']} |")
    lines += ["", "Python tests use mocked model responses. Build time is local execution time and does not measure Gemini latency.",
              "See reviewed/live_report.md for the latest reviewed live run and results.md for the historical baseline."]
    (DIRECTORY / "local_checks.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote evaluation/local_checks.md and local_checks.json")
    return int(any(item["status"] != "Passed" for item in checks))


if __name__ == "__main__":
    raise SystemExit(main())
