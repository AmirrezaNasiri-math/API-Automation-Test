# COM Simulator Performance Tests

[راهنمای کامل فارسی](README_FA.md) · [English test cases](docs/PERFORMANCE_CASES_EN.md) · [Traceability](docs/traceability.csv)

This folder is separate from the existing pytest project. It contains six standard JMeter plans, shared Groovy request/response scripts, and a Python result summary. No extra JMeter plugins or Python packages are required.

| Case | Profile | Users | Scheduled time |
|---|---|---|---|
| PERF-S0-001 | baseline | 1 | 60 seconds |
| PERF-S0-002 | load | 100 | 300 seconds |
| PERF-S0-003 | stress | 50, 100, 250, 500, then 50 | 5 × 120 seconds |
| PERF-S0-004 | spike | 25, 500, then 25 | 60 + 60 + 120 seconds |
| PERF-S0-005 | soak | 100 | 900 seconds |
| PERF-S0-006 | mixed | 100 | 300 seconds |

## Start

Keep the normal simulator running on port **8083**. Ports 8084 and 8085 are not needed for these plans. Run no other tests against the same simulator during a measurement.

```bash
cd "/home/amirreza/Desktop/Interview_Task/Slice0_Automation/performance/jmeter"
bash run.sh baseline
```

Run one profile at a time. Replace `baseline` with `load`, `stress`, `spike`, `soak`, or `mixed` when ready. Start with baseline and investigate errors before adding load. Runs are never started automatically.

The launcher finds your existing JMeter 5.6.3 in Downloads. It uses the isolated Java 17 runtime in `.runtime/java17` when present. This does not change system Java. On another computer, install Java 17 and JMeter, and set `JMETER_JAVA_HOME` / `JMETER_HOME` if needed. Third-party runtime licenses remain in `.runtime/java17/legal` and its runtime files.

To view a plan without starting it:

```bash
bash open_gui.sh baseline
```

Use `run.sh` for full load runs. It uses CLI mode and creates a new result folder every time. Open the printed `dashboard/index.html` path in a browser. Read `summary.md`, `summary.json`, `run-config.json`, `command.txt` and `jmeter.log` alongside it. JMeter results are separate from the existing Allure reports.

## Change the load

The Thread Group user count, ramp and duration are plain numbers in the GUI. Edit them directly and save with Ctrl+S. The launcher reads the saved plan and records the actual settings, so GUI changes are respected. It keeps an `executed-plan.jmx` copy in each result folder. If an older version is already open, reopen the plan before editing it.

```bash
bash run.sh load -Jphase.load.users=150 -Jphase.load.ramp=60 -Jphase.load.seconds=300
```

Common overrides: `-Jhost=127.0.0.1`, `-Jport=8083`, `-Jprotocol=http`, `-Jthink_ms=250`, `-Jconnect_timeout=2000`, `-Jresponse_timeout=5000`. Times here are milliseconds, except phase ramp/duration, which are seconds. A phase's ramp must not exceed its duration.

The workload is closed: users wait for responses; concurrency is not a fixed requests-per-second target. The six mixed routes are BA_S, BA_F, AB_S, AB_F, ZERO_S and GIFT_I. Expected F/I outcomes pass when the response is correct. Wrong HTTP 200 content always requires review, even within an aggregate 1% error budget.

## Interpretation

Targets are proposed for this local simulator, not a company SLA. Baseline: p95 ≤ 500 ms and no errors. Load/soak/mixed: p95 ≤ 1000 ms and errors ≤ 1%. Stress/spike apply these latter timing/error targets to recovery only; pressure results remain visible. Any wrong HTTP 200 content or incomplete phase also requires review.

`run.sh` exits with code 2 when the summary needs review. A JMeter process error returns its own nonzero code. Inspect failed assertions and logs; do not rely only on the process exit code or aggregate percentiles.

The simulator has artificial 50–200 ms latency and shares your machine with JMeter. Results do not measure real NGPG, bank operations, production COM capacity, or real activation time. Fifteen minutes is only a short soak. CPU/RAM collection is manual; this suite does not prove the absence of memory leaks.

Verification evidence is in `docs/verification.json`. Preparation used only plan loading, script compilation and synthetic offline checks. No product load or HTTP requests were sent.
