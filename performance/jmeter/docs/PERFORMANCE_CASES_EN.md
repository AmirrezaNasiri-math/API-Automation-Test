# COM Simulator Performance Test Cases

Owner: Amirreza Nasiri. Audience: Saei Company.

Status: designed and checked offline; no load was sent to the product during preparation.

Scope: direct requests from JMeter to the supplied local COM simulator. These tests do not use a real NGPG environment. Numbers below are suggested local targets, not an agreed company SLA.

## Common setup and checks

1. Start the normal simulator on `127.0.0.1:8083` with the existing `simulator_configs/local.json`. Keep its configuration unchanged between runs.
2. Use JMeter 5.6.3 and Java 17. Launch with the supplied scripts so data/script paths are correct.
3. Run one performance profile at a time. Stop other tests against this simulator.
4. Record the computer's CPU, RAM, operating system, Java/JMeter versions and simulator configuration. Note other applications using resources.
5. The setup group checks `/health`, service name, version and FU path. An unsuccessful setup must stop the plan before order load.
6. Each order gets new numeric string IDs from a JVM-wide counter. Each response is checked against its own request; `/last-request` is not used under concurrency.
7. Every order response must be HTTP 200 and valid JSON, with the correct mode, order/subscriber identity, business result and payment values.
8. Save the JTL, JMeter log, HTML dashboard, command, effective phase settings and summary. Failed assertions must remain visible.

All tests use a closed workload: each virtual user waits for its response, with a 250 ms pause before each request. User count is not a guaranteed request rate. A slow server reduces the offered rate. Ramps are included in phase durations. No separate warm-up is excluded; summary percentiles include ramp-up and failed order samples. The client connect timeout is 2 seconds and response timeout is 5 seconds. These are not TIMEOUT-mode tests.

## PERF-S0-001 — Baseline: check one user before adding load

- Plan: `plans/baseline.jmx`.
- Data: valid BA order, mode `S`.
- Load: 1 user, 1 second ramp, 60 seconds total scheduled phase time.
- Steps: run the health guard; send repeated independent BA orders; compare each response with its request; save timing and error metrics.
- Expected: BA success `S / 0 / SUCCESS`, unchanged bank payment, no AB charge; zero failed samples; p95 at most 500 ms.
- Purpose: create a low-load reference. Investigate a failed baseline before adding load.
- Evidence: count, throughput, p95/p99, errors and failure examples. This is a short local baseline, not a production benchmark.

## PERF-S0-002 — Load: check one hundred concurrent users

- Plan: `plans/load.jmx`.
- Data: valid BA orders, mode `S`.
- Load: 100 users, 60 second ramp, 300 seconds total scheduled phase time.
- Steps: run the guard; build up to one hundred users; keep each user sending independent orders until the scheduled end; inspect response correctness and timings.
- Expected: p95 at most 1000 ms; failed samples at most 1%; no responses with another order's identity. Every wrong identity/payment/mode is still a failed sample even if the aggregate error percentage meets the proposed target.
- Compare with baseline: report the increase in p95 and achieved throughput. Do not call one hundred users the expected production load without business input.

## PERF-S0-003 — Stress: increase users and check recovery

- Plan: `plans/stress.jmx`.
- Data: valid BA orders, mode `S`.
- Phases: 50, 100, 250 and 500 users; then a recovery phase with 50 users. Each phase lasts 120 scheduled seconds. Ramp: 30 seconds in each pressure phase, 15 seconds in recovery.
- Steps: run the guard; run each phase in order; record p95/p99, error rate and throughput by phase; return to fifty users and check that normal responses resume.
- Expected: overload errors and slower responses are measured, not hidden. The recovery phase must have p95 at most 1000 ms and error rate at most 1%.
- Interpretation: `TARGETS_MET` means the recovery targets passed. It does not mean all pressure phases were error-free or that the maximum capacity was reached. If the top stage does not create pressure, report that observation; higher stages need a deliberate new run.
- Implementation limit: phases are separate standard Thread Groups, run sequentially. They do not preserve the same user sessions across load levels.

## PERF-S0-004 — Spike: jump from twenty-five to five hundred users

- Plan: `plans/spike.jmx`.
- Data: valid BA orders, mode `S`.
- Phases: 25 users / 60 seconds / 10 second ramp; 500 users / 60 seconds / 1 second ramp; 25 users / 120 seconds / 10 second ramp.
- Steps: measure the initial low load; start the burst group with its fast ramp; reduce to the recovery group; inspect errors and response time before, during and after the burst.
- Expected: report burst errors and delays; recovery p95 at most 1000 ms and error rate at most 1%.
- Implementation limit: this is an abrupt phase change using separate Thread Groups, not an uninterrupted population of the same twenty-five users with 475 more added.

## PERF-S0-005 — Short soak: check stability over fifteen minutes

- Plan: `plans/soak.jmx`.
- Data: valid BA orders, mode `S`.
- Load: 100 users, 60 second ramp, 900 seconds total scheduled phase time.
- Steps: keep the load running for the full interval; inspect the dashboard over time; record server and JMeter CPU/RAM separately; compare early and late response behaviour.
- Expected: aggregate p95 at most 1000 ms and failed samples at most 1%. Investigate growing response times, rising errors, or resource growth even when aggregate targets pass.
- Limit: resource collection and a memory-growth gate are not automated. Fifteen minutes cannot prove the absence of a memory leak or replace a multi-hour endurance test. Extend the duration and capture resources for that claim.

## PERF-S0-006 — Mixed load: keep payment and identity correct across routes

- Plan: `plans/mixed.jmx`.
- Load: 100 users, 60 second ramp, 300 seconds total scheduled phase time.
- Data: rotate through six routes with approximately equal request shares. Each route starts from the matching supplied sample.

| Route | Expected business result | Additional checks |
|---|---|---|
| BA_S | S / 0 / SUCCESS | Bank payment unchanged; AB not charged |
| BA_F | F / 5001 / FULFILLMENT_FAILED | Bank payment unchanged; AB not charged |
| AB_S | S / 0 / SUCCESS | AB charged; parent/member amounts are 165000 |
| AB_F | F / 5001 / FULFILLMENT_FAILED | AB not charged; parent/member paid amounts are 0 |
| ZERO_S | S / 0 / SUCCESS | Payable and paid amounts are 0; AB not charged |
| GIFT_I | I / 5002 / PARTIAL_FULFILLMENT | Two generated items; first S / 0, second F / 5004; references present |

- Steps: run the guard; rotate routes independently in each user; verify each response against its own request and route; inspect per-route and total metrics.
- Expected: all six routes must appear; p95 at most 1000 ms and failed samples at most 1% overall. Inspect per-route metrics too; aggregate targets can hide a slow route.
- A deliberately expected business `F` or `I` is a successful JMeter sample when all assertions pass. A wrong business result is a failed sample.
- This profile checks concurrent mode/identity isolation without changing the simulator's shared default mode.

## Results and decisions

The summary uses nearest-rank p95/p99, and includes failed order samples in elapsed-time metrics. It excludes the setup health sample. The JMeter dashboard also contains setup results. Throughput is completed order samples divided by their observed first-start to last-end window.

`TARGETS_MET` means the proposed aggregate targets and completeness checks passed. `REVIEW_REQUIRED` means setup, coverage, duration or a target failed. Any phase shorter than 90% of its configured duration is flagged; this is an incomplete-run check, not a substitute for inspecting the log.

Any HTTP 200 order sample that fails its correctness assertions also requires review, even if the aggregate error rate is below 1%. This applies to pressure phases too. Wrong response content is not hidden inside the allowed transport/server error budget.

These targets are starting points for discussion. The simulator adds 50–200 ms of artificial latency and runs on the same computer as JMeter. Its Python server, connection queue, logging, generator CPU and shared hardware can limit results. Do not present these measurements as production COM capacity or real payment/activation timings. Compare runs only with the same configuration and record any change.

No real-bank load, NGPG load, distributed load, security test or automatic Allure integration is included. Use JMeter's native HTML dashboard for this section.

## References

- [Apache JMeter CLI and reporting](https://jmeter.apache.org/usermanual/get-started.html)
- [Apache JMeter component reference](https://jmeter.apache.org/usermanual/component_reference.html)
- [JMeter 5.6.3 release](https://lists.apache.org/thread/ptt2tdtyqkoop2mwgssb2dh5y4hry6g9)
- [Adoptium archive installation](https://adoptium.net/installation/archives/)
