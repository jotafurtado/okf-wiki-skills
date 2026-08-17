# 05 — Ingest v0.2 concepts and reingest update path

**What to build:** Update the ingestion skill to compile captured material into governed OKF v0.2 concepts with attribution footnotes, human confirmation gates, and an explicit update path for re-ingestion.

**Blocked by:** 02 — OKF 0.2 validator and lint policy alignment, 03 — Vault templates and setup v0.2 modernization, 04 — Capture source identity and duplicate detection

**Status:** resolved

- [x] Ingest extracts durable concepts formatted with OKF v0.2 frontmatter families and per-claim attribution footnotes.
- [x] Presenting key takeaways and receiving operator approval remains mandatory before modifying the wiki bundle.
- [x] Ingestion records source processing state to recognize previously ingested sources.
- [x] Re-ingesting an existing source offers an explicit update path rather than creating fragmented duplicate concepts.
- [x] Human notes sections in updated concept pages are preserved verbatim.
- [x] Pre-lint mechanical consistency checks verify links, taxonomy compliance, and index updates.

## Comments

- Claimed by implement-with-subagents.
- Completed in commit `7571b21`: ingest proposals now require approved takeaways, captured source identity, OKF v0.2 provenance and claim footnotes. The helper records processing state, distinguishes new/update mode, preserves Human Notes, blocks fragmented or unmanaged overwrites, updates dated log/index entries, and pre-lints a staged candidate with a vendored validator. Multi-file writes have persisted crash recovery. Verification: 69 tests passed, 1 published-install test skipped by its documented environment gate; the ingest package passed `skills-ref validate`; CLI ingest and re-ingest paths are exercised end to end. Review: Spec pass; Standards pass.
