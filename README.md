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
```
FlakeScope: 3 flaky / 6 tests across 10 run files
False alarms: 9  Estimated waste: $213.81
[3.36] suite::test_checkout_timeout  pass=6 fail=4 flips=4 fail_rate=40%
```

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
