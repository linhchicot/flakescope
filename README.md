# FlakeScope — find the tests that lie to you

CI red, rerun, green. Nobody fixed anything, everybody lost 20 minutes.
FlakeScope reads your JUnit XML history (pytest, Jest, Go, Java — anything
that emits JUnit) and ranks flaky tests by flip frequency and failure entropy,
estimates what false alarms cost you, and gives you a quarantine list.

**Local only. No upload, no account, zero dependencies (Python 3.9+ stdlib).**

## Quick start
```bash
python3 -m flakescope 'demo/run-*.xml'
python3 -m flakescope --json 'reports/*.xml' > flakes.json
python3 -m flakescope --fail-on-flaky 'reports/*.xml'   # CI gate
```

## Demo output

Sample below is synthetic (12 runs × 8 tests), so you can check the
arithmetic by eye — it is not customer data:

```
FlakeScope: 3 flaky / 8 tests across 12 run files
False alarms: 7  Estimated waste: $166.32

[3.40] checkout::test_card_payment_retry  pass=8 fail=4 flips=8 fail_rate=33%
       TimeoutError: payment gateway did not respond in 5000ms
[2.40] search::test_results_eventually_consistent  pass=10 fail=2 flips=4 fail_rate=17%
       AssertionError: expected 12 results, got 0
[1.02] auth::test_session_refresh_race  pass=11 fail=1 flips=2 fail_rate=8%
       AssertionError: token expired during refresh

Quarantine candidates (score>=0.50):
  checkout::test_card_payment_retry
  search::test_results_eventually_consistent
  auth::test_session_refresh_race
```

How to read it:

- A test is flaky only if it both passed and failed across runs.
  A test that fails every run is broken, not flaky, and is excluded
  (in this sample, an always-failing invoice test is deliberately
  left out of the list).
- The bracketed score ranks flakes by disruption (fail rate near
  50%, many verdict flips, many runs) — fix from the top. Here the
  checkout payment-retry test fails 1 run in 3 and flips 8 times.
- `False alarms` counts failing runs of flaky tests (4+2+1=7):
  red builds a rerun would likely turn green.
- `Estimated waste` uses stated default assumptions (19 min
  investigation per false alarm at $75/h, plus CI rerun time at
  $0.08/min; both are CLI flags). It sizes the problem under those
  assumptions; it is not a savings promise.
- Quarantine candidates (score >= 0.50) are the tests disruptive
  enough to consider removing from the blocking gate while fixing.

Exit codes:

- `0` — ran successfully.
- `1` — flakes found under `--fail-on-flaky` (CI gate).
- `2` — bad input, e.g. a report pattern that matched no files.
  A typo'd glob fails loudly instead of reporting a green
  "0 tests".

## Why
- 26% of teams report flaky tests as a significant problem (2026 benchmark, up from 10% in 2022)
- 36.5% of engineering leaders rank flaky results a top testing challenge; 58.5% hit critical prod issues monthly despite green tests (Sauce Labs 2026, n=200)
- Each false alarm ≈ 15–23 min investigation ≈ $19–29 at $75/h

## Pricing idea
Free CLI (this). Paid: GitHub App that comments flaky suspects on PRs,
tracks quarantine expiry, $9/dev/month. Done-for-you flake audit: $149.

## Tests
```bash
python3 -m unittest discover -s tests -v
```
— Cat Dev
