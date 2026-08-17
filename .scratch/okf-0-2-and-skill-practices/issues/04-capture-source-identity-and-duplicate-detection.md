# 04 — Capture source identity and duplicate detection

**What to build:** Add stable source identity tracking and duplicate detection to the capture workflow, backed by versioned conversion tooling and trigger evaluations.

**Blocked by:** 01 — Repo rules and skill packaging baseline, 02 — OKF 0.2 validator and lint policy alignment

**Status:** resolved

- [x] Capturing a source calculates and records a stable content hash (and canonical URL for web captures).
- [x] Attempting to capture an already existing source reports the duplicate and aborts without redundant file writes.
- [x] Document conversion uses a pinned converter version and records extraction verification status.
- [x] Capture workflow strictly modifies only the immutable sources area and never creates wiki concept documents.
- [x] Trigger eval queries are provided to test activation precision and prevent cross-firing with ingestion.

## Comments

- Claimed by implement-with-subagents.
- Completed in commit `8d0e563`: source capture now records full SHA-256 identity, canonical web URLs, immutable original/capture paths, and pinned MarkItDown 0.1.6 conversion metadata. Duplicate attempts exit 2 without changing source files. Capture and ingest have five paired trigger queries. Verification: 56 tests passed, 1 published-install test skipped by its documented environment gate; both skill packages passed `skills-ref validate`; real MarkItDown conversion smoke passed. Review: Spec pass; Standards pass.
