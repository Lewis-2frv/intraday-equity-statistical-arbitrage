# Release QA Summary

Publication QA completed on **21 August 2026**.

## Checks

| Check | Status |
|---|---|
| Editable package build/install (offline, no dependency resolution) | PASS |
| `python -m compileall -q src scripts` | PASS |
| Unit tests | **16 passed** |
| Committed result-integrity validator | PASS |
| Internal Markdown links | PASS |
| Raw-data redistribution check | PASS |

The exact command outputs are retained in `release/qa/`.

## Result identity verified

- Strategy: CrossImpact v5.2
- Experiment ID: `838126f9fbf2`
- 1x ending equity: `$1,092,672.35`
- 1x geometric annualized development return: `23.45%`
- Public performance scope: 1x target gross only

## Environment note

This execution environment has no outbound package-network access, so a fresh dependency download was not repeated during release QA. The local editable package build/install succeeded with already installed dependencies, and the repository's GitHub Actions workflow performs the normal `pip install -e '.[dev]'` path on Python 3.11 and 3.12.
