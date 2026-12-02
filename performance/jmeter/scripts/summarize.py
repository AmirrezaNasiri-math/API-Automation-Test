"""Read JMeter CSV results. No requests are sent by this script."""

import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path


def percentile(values, percent):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * percent / 100) - 1)]


def metrics(rows):
    if not rows:
        return None
    times = [int(row["elapsed"]) for row in rows]
    failures = [row for row in rows if row["success"].lower() != "true"]
    start = min(int(row["timeStamp"]) for row in rows)
    end = max(int(row["timeStamp"]) + int(row["elapsed"]) for row in rows)
    seconds = max((end - start) / 1000, 0.001)
    return {
        "requests": len(rows),
        "failures": len(failures),
        "error_pct": round(100 * len(failures) / len(rows), 4),
        "average_ms": round(sum(times) / len(times), 2),
        "p95_ms": percentile(times, 95),
        "p99_ms": percentile(times, 99),
        "max_ms": max(times),
        "observed_seconds": round(seconds, 3),
        "requests_per_second": round(len(rows) / seconds, 3),
        "response_codes": dict(Counter(row["responseCode"] for row in rows)),
        "failure_examples": [
            {"label": row["label"], "code": row["responseCode"],
             "message": row.get("failureMessage") or row.get("responseMessage", "")}
            for row in failures[:5]
        ],
    }


def summarize(result_path, profile):
    root = Path(__file__).resolve().parents[1]
    spec = json.loads((root / "profiles.json").read_text())[profile]
    with result_path.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    guards = [row for row in rows if row["label"].startswith("SETUP |")]
    orders = [row for row in rows if row["label"].startswith(spec["id"] + " |")]
    phases = defaultdict(list)
    routes = defaultdict(list)
    for row in orders:
        parts = row["label"].split(" | ")
        phases[parts[1]].append(row)
        routes[parts[-1]].append(row)

    problems = []
    if not guards or any(row["success"].lower() != "true" for row in guards):
        problems.append("Simulator health/identity check did not pass.")
    if any(row["responseCode"] == "200" and row["success"].lower() != "true" for row in orders):
        problems.append("An HTTP 200 order response failed its correctness checks.")
    for phase, _, _, _ in spec["phases"]:
        if phase not in phases:
            problems.append("No order results for phase: " + phase)
    config_path = result_path.with_name("run-config.json")
    if config_path.exists():
        run_config = json.loads(config_path.read_text())
    else:
        run_config = {"phases": [
            {"name": name, "users": users, "ramp": ramp, "seconds": seconds}
            for name, users, ramp, seconds in spec["phases"]
        ], "note": "No run-config.json found; plan defaults were assumed."}
    for phase in run_config["phases"]:
        values = metrics(phases.get(phase["name"], []))
        # Prevent a very short/interrupted run from receiving TARGETS_MET.
        if values and values["observed_seconds"] < phase["seconds"] * 0.9:
            problems.append("Phase ended too early: " + phase["name"])
    if profile == "mixed":
        expected_routes = {"BA_S", "BA_F", "AB_S", "AB_F", "ZERO_S", "GIFT_I"}
        if set(routes) != expected_routes:
            problems.append("The mixed run did not cover all six routes.")

    # Stress/spike allow exploratory overload errors; only recovery is gated.
    assessed = phases.get("recovery", []) if spec["kind"] == "exploratory" else orders
    assessed_metrics = metrics(assessed)
    if assessed_metrics:
        if assessed_metrics["p95_ms"] > spec["p95_ms"]:
            problems.append("p95 is above the proposed local target.")
        if assessed_metrics["error_pct"] > spec["max_error_pct"]:
            problems.append("Error rate is above the proposed local target.")
    else:
        problems.append("No order samples available for target evaluation.")

    summary = {
        "case_id": spec["id"], "profile": profile,
        "scope": "Local COM simulator only; not production capacity or an agreed SLA.",
        "status": "TARGETS_MET" if not problems else "REVIEW_REQUIRED",
        "problems": problems,
        "target_scope": "recovery phase only" if spec["kind"] == "exploratory" else "all order samples, including ramp-up",
        "proposed_targets": {"p95_ms": spec["p95_ms"], "max_error_pct": spec["max_error_pct"]},
        "run_configuration": run_config,
        "overall": metrics(orders),
        "by_phase": {name: metrics(values) for name, values in phases.items()},
        "by_route": {name: metrics(values) for name, values in routes.items()},
        "notes": ["Percentiles use nearest rank and include failed order samples.",
                  "Health samples are excluded from this summary, but remain in the JMeter dashboard.",
                  "Expected F/I business responses count as successful samples when their assertions pass.",
                  "Throughput is completed order samples divided by their observed start-to-end window.",
                  "An exploratory run is not proof that the simulator reached its capacity limit.",
                  "Capture server CPU/RAM separately; this summary cannot prove a memory leak."]
    }
    result_path.with_name("summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    lines = ["# " + spec["id"] + " / " + profile, "", summary["status"], "",
             summary["scope"], "", "Target scope: " + summary["target_scope"], "",
             "| Phase | Requests | Error % | p95 ms | p99 ms | Requests/s |",
             "|---|---:|---:|---:|---:|---:|"]
    for name, values in summary["by_phase"].items():
        lines.append(f'| {name} | {values["requests"]} | {values["error_pct"]} | {values["p95_ms"]} | {values["p99_ms"]} | {values["requests_per_second"]} |')
    lines += ["", "Proposed targets: p95 <= " + str(spec["p95_ms"]) + " ms; error <= " + str(spec["max_error_pct"]) + "%.", ""]
    lines += ["- " + problem for problem in problems]
    lines += ["", "## Measurement notes", ""] + ["- " + note for note in summary["notes"]]
    result_path.with_name("summary.md").write_text("\n".join(lines) + "\n")
    print(summary["status"])
    for problem in problems:
        print("- " + problem)
    return 0 if not problems else 2


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 scripts/summarize.py samples.jtl profile")
    raise SystemExit(summarize(Path(sys.argv[1]), sys.argv[2]))
