# 03 — Vault templates and setup v0.2 modernization

**What to build:** Update vault asset templates and setup routines to bootstrap conformant OKF v0.2 vaults that validate cleanly out of the box.

**Blocked by:** 01 — Repo rules and skill packaging baseline, 02 — OKF 0.2 validator and lint policy alignment

**Status:** resolved

- [x] Vault templates generate a bundle root declaring OKF v0.2 versioning and standard reserved files.
- [x] Default taxonomy includes `Attested Computation` alongside standard types.
- [x] The synthesis profile template is populated with required fields and sections rather than an empty stub.
- [x] Vault name from the setup questionnaire is properly interpolated into generated vault titles.
- [x] Bootstrapping a greenfield vault produces a complete directory structure that passes governance validation with zero errors.
- [x] Non-destructive adoption and update mechanics preserve pre-existing files and user customizations.

## Comments

- Claimed by implement-with-subagents.
- Completed in commit `35fc45e00b7308c03f2a5adca842df7273aefc50`; 48 tests passed and 1 published-install test was skipped by its documented environment gate. Greenfield smoke: nonexistent target planned as `init`, rendered the configured title and required taxonomy types, and validated with zero findings. Review: Spec pass; Standards degraded-pass after fixing all reported P0/P1 findings when the re-review agent stalled.
- Follow-up `da9dd6f` rejects fingerprint-free write plans and closes rollback gaps for staging failures and nested directories. The repository suite passes with 52 tests, 1 documented skip.
- Follow-up `5125a56` prevents managed-path symlink escapes, journals before atomic replacement, restores atomically, and strips inherited `GIT_*` variables from `git init`. Regression tests cover each path; the repository suite passes with 72 tests and 1 documented skip.
- Follow-up `ae9b0ac` locks ancestor-directory symlink rejection with an outside-write regression test.
