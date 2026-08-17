---
name: okf-wiki-lint
description: Audit an OKF Wiki for structural compliance, taxonomy violations, broken links, provenance gaps, contradictions, orphan pages, and stale knowledge. Use after ingestion, before important synthesis, or when the user asks to lint, audit, or health-check the wiki. Do NOT use for bootstrapping or fixing a vault automatically (use okf-wiki-setup), answering user questions (use okf-wiki-query), or compiling sources (use okf-wiki-ingest).
license: Apache-2.0
compatibility: "Python >= 3.10"
---

# Lint the wiki

Run `scripts/validate_governance.py <vault>/wiki --format json` first. If an
upstream OKF checker is installed in the host environment, run it as a separate
gate and report its command and version. When none is installed, state that
upstream conformance was not independently checked. Treat the framework
validator as additional policy, not a replacement for the OKF specification.

Return an `upstream_check` object beside `findings` and `summary`. When a
checker is available, record `status`, its exact `command`, and `version`.
When unavailable, use `{"status": "unavailable", "command": null,
"version": null}` so absence is recorded rather than treated as a pass. Keep
upstream conformance errors distinct from framework-policy findings.

## Audit

1. Report structural errors from the validator, including OKF v0.2 reserved
   files, provenance, trust, lifecycle, and taxonomy checks.
2. Review citation precision, contradictions, topic extraction, and takeaway
   fidelity separately. These are judgment-only checks.
3. Return one machine-readable result with `findings` and `summary`. Preserve
   validator findings with `detection: automatic`; label every judgment-only
   finding `detection: judgment-required`. Include exact files and suggested
   fixes, grouped by severity.
4. Append the lint result to `wiki/log.md` only when the user asks to record the
   operation. Never fix findings without explicit approval.

Read `references/lint-policy.md` for the severity model.
