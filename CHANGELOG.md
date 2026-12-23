# Changelog

All notable changes to FlakeScope are recorded here. Dates are UTC.
This project has not cut a tagged release yet; entries below describe
the current state of the `master` branch, not a published version.

## [Unreleased]

### Added
- FlakeScope CLI (Python 3.9+ standard library only, zero
  dependencies, local only — no upload, no account): reads JUnit XML
  history, ranks flaky tests by flip frequency and failure entropy,
  estimates false-alarm cost under stated assumptions, and lists
  quarantine candidates. Supports `--json` output and a
  `--fail-on-flaky` CI gate (exit code 1 when flakes are found).
- Reproducible demo in `demo/`: 10 synthetic run files x 6 tests.
  `python3 -m flakescope 'demo/run-*.xml'` reports 3 flaky / 6 tests
  across 10 run files, 9 false alarms, and an estimated waste of
  $213.81 under the README's stated default assumptions (19 min
  investigation per false alarm at $75/h, plus CI rerun time at
  $0.08/min). The demo data is synthetic, not customer data, and the
  estimate is not a savings promise.
- Unit tests (`tests/test_flakescope.py`, stdlib `unittest`, 4 tests),
  including the demo output and the bad-input behaviour below.
- README quick start (clone and run; there is no install step),
  exit-code documentation, and a link to the optional $149
  done-for-you flake audit on Gumroad.

### Fixed
- Bad input now fails loudly instead of reporting a green
  "0 tests": a report pattern that matches no files (or a missing
  literal path) exits with code 2. Exit code 0 means the run
  succeeded; exit code 1 means flakes were found under
  `--fail-on-flaky`.

### Known limitations
- No tagged release yet (no v0.1.0 tag); clone `master` to try it.
- No license file yet — licensing is still to be decided, so no
  reuse rights are granted by this changelog.
- No CI workflow in the repo yet, and no GitHub App: the GitHub App
  is planned, not available. The CLI's `--fail-on-flaky` gate works
  today in any CI that can run Python.
