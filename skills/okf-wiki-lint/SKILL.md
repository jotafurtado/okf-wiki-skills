---
name: okf-wiki-lint
description: Audit an OKF Wiki for structural compliance, taxonomy violations, broken links, provenance gaps, contradictions, orphan pages, and stale knowledge. Use after ingestion, before important synthesis, or when the user asks to lint, audit, or health-check the wiki. Do NOT use for bootstrapping or fixing a vault automatically (use okf-wiki-setup), answering user questions (use okf-wiki-query), or compiling sources (use okf-wiki-ingest).
license: Apache-2.0
compatibility: "Python >= 3.10"
---

# Lint the wiki

Run `scripts/validate_governance.py <vault>/wiki` first. Also run the official
OKF validator when it is available. Treat the framework validator as additional
policy, not a replacement for the OKF specification.

## Audit

1. Report structural errors: missing or invalid frontmatter, absent `type`,
   types outside the taxonomy, invalid profiles and broken local Markdown links.
2. Report knowledge-health warnings: missing citations, orphan concepts, stale
   claims, unresolved contradictions, missing cross-references and index gaps.
3. Group results as errors, warnings and information. Include exact files and
   suggested fixes.
4. Append the lint result to `wiki/log.md` only when the user asks to record the
   operation. Never fix findings without explicit approval.

Read `references/lint-policy.md` for the severity model.
