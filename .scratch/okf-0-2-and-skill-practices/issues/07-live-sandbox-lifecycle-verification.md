# 07 — Live sandbox lifecycle verification

**What to build:** Execute and verify the complete end-to-end knowledge lifecycle on the real OKF Sandbox vault.

**Blocked by:** 03 — Vault templates and setup v0.2 modernization, 04 — Capture source identity and duplicate detection, 05 — Ingest v0.2 concepts and reingest update path, 06 — Query and governance v0.2 alignment

**Status:** resolved

- [x] The sandbox vault is initialized cleanly with the modernized setup skill.
- [x] A real document is captured with content hashing and verified duplicate rejection on repeated capture.
- [x] Captured material is ingested into OKF v0.2 concept pages after confirming takeaways.
- [x] Re-ingestion follows the update workflow and updates existing concepts without fragmentation.
- [x] Query surfaces accurate citations, respects sensitivity rules, and produces a valid synthesis page upon request.
- [x] Governance audit reports clean conformance on automatic rules and presents actionable judgment prompts.

## Comments

- Claimed by implement-with-subagents.
- Live vault: `~/Obsidian/OKF Sandbox/` was reset under the user's explicit disposable-sandbox authorization, initialized as OKF v0.2 with Git, and validated with zero automatic findings.
- Capture proof: `docs/method.md` became immutable `sources/originals/method-e64a0389bf6d.md`; both files hash to `e64a0389bf6d525ebff9d6103c617b2127773003c11b6dce5b88ac0d3988e369`. Repeating capture returned `status: duplicate` and exit 2 without a second manifest entry.
- Ingest proof: four approved takeaways created `wiki/sources/method.md` and `wiki/concepts/governed-knowledge-lifecycle.md`. Status then reported `mode: update`; a write without `--update` exited 2. Approved re-ingestion updated the same two state-associated paths, preserved `Operator-approved live-cycle note.`, and created no parallel concept.
- Query proof: the private, verified, stable concept produced `wiki/synthesis/auditable-knowledge-lifecycle.md` through the approval-gated helper. The page separates sourced fact, interpretation, and agent inference while omitting the absent contradiction class; cites `sources[].id` with a matching footnote; declares `sensitivity: private`; and is registered in index, newest-first log, and synthesis state.
- Audit proof: the framework validator returned 0 errors, 0 warnings, and 0 information findings after the complete cycle. No upstream `okf` executable was installed, so `upstream_check` is `{\"status\":\"unavailable\",\"command\":null,\"version\":null}` rather than a pass.
- Judgment prompts: verify whether the method citations need section-level locators; check future sources for contradictions rather than treating absence as resolution; decide whether taxonomy/profile guidance recurs enough for a dedicated concept; compare these four approved takeaways against the captured method before publication: (1) captured sources remain immutable and retain provenance; (2) ingestion presents principal findings and waits for approval before wiki writes; (3) types remain controlled while profiles add specialized structure; and (4) query persistence is explicit and lint follows ingestion.
- Git proof: `git rev-parse --verify HEAD` failed with no revision, confirming setup and lifecycle helpers created no automatic commit.
- Review remediation: removed the empty contradiction class from the synthesis, moved all attribution footnotes above `# Human Notes`, retained the operator note verbatim, and set `generated.at`/`verified.at` to the actual `2026-08-17T04:32:44Z` remediation time. The log and helper state intentionally retain their earlier ingest, re-ingest, and synthesis operation timestamps.
- Standards remediation: replaced the ambiguous `verified.by: operator` with the truthful v0.2 actor `process:implement-with-subagents`; the synthesis now reports the resulting machine-confirmed Tier B rather than implying human review.
- Mandatory review: Spec pass and Standards pass. All P1 findings were remediated; the remaining actor-convention P2 was remediated with the process actor above. Final automatic validation remained 0/0/0.
