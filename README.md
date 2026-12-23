# FlakeScope — find the tests that lie to you

CI red, rerun, green. Nobody fixed anything, everybody lost 20 minutes.
FlakeScope reads your JUnit XML history (pytest, Jest, Go, Java — anything
that emits JUnit) and ranks flaky tests by flip frequency and failure entropy,
estimates what false alarms cost you, and gives you a quarantine list.

**Local only. No upload, no account, zero dependencies (Python 3.9+ stdlib).**

## Quick start

Clone and run the demo — there is no install step (Python 3.9+
stdlib only, zero dependencies):

```bash
git clone https://github.com/linhchicot/flakescope.git
cd flakescope
python3 -m flakescope 'demo/run-*.xml'
```

Then point it at your own JUnit reports:

```bash
python3 -m flakescope --json 'reports/*.xml' > flakes.json
python3 -m flakescope --fail-on-flaky 'reports/*.xml'   # CI gate
```

## Demo output

This is the actual output of the Quick start command above on the
synthetic reports in `demo/` (10 runs × 6 tests) — not customer data.
Clone the repo and run it; you should see exactly this:

```
FlakeScope: 3 flaky / 6 tests across 10 run files
False alarms: 9  Estimated waste: $213.81

[3.36] suite::test_checkout_timeout  pass=6 fail=4 flips=4 fail_rate=40%
       TimeoutError: element not clickable after 5000ms
[3.05] suite::test_search_race  pass=7 fail=3 flips=4 fail_rate=30%
       TimeoutError: element not clickable after 5000ms
[2.50] suite::test_payment  pass=8 fail=2 flips=3 fail_rate=20%
       TimeoutError: element not clickable after 5000ms

Quarantine candidates (score>=0.50):
  suite::test_checkout_timeout
  suite::test_search_race
  suite::test_payment
```

How to read it:

- A test is flaky only if it both passed and failed across runs.
  A test that fails every run is broken, not flaky, and is excluded
  (in this demo, `suite::test_always_broken` fails all 10 runs and
  is deliberately left out of the list).
- The bracketed score ranks flakes by disruption (fail rate near
  50%, many verdict flips, many runs) — fix from the top. Here the
  checkout-timeout test fails 4 runs in 10 and flips 4 times.
- `False alarms` counts failing runs of flaky tests (4+3+2=9):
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
Free CLI (this). Planned (not yet available): GitHub App that comments
flaky suspects on PRs, tracks quarantine expiry, $9/dev/month.
Done-for-you flake audit: $149 — https://chicotlinh.gumroad.com/l/flakescope-audit

## Tests
```bash
python3 -m unittest discover -s tests -v
```
— Cat Dev
