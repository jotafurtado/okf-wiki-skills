# 02 — OKF 0.2 validator and lint policy alignment

**What to build:** Update the governance validator to check OKF v0.2 bundle conformance and align the published lint policy so that only mechanically verified rules are labeled as automatic.

**Blocked by:** None — can start immediately.

**Status:** resolved

- [x] Validator verifies OKF v0.2 concept shapes including `generated`, `sources` entries with `resource` and `id`, `status`, `verified`, and `stale_after` date freshness.
- [x] Bundle root index is verified for `okf_version: "0.2"` declaration and reserved file conventions.
- [x] Local governance checks (taxonomy membership, allowed relationships, origin, sensitivity, orphan concepts, index gaps) remain enforced as producer policies.
- [x] The published lint policy clearly separates deterministic checks from rules requiring agent judgment.
- [x] Synthetic valid and invalid test fixtures declare exact expected findings for v0.2 rules.
- [x] Vendored validator copies in setup and lint skills remain byte-identical.

## Comments

- Claimed by implement-with-subagents
- Resolved: Updated validate_governance.py across setup and lint skills with OKF v0.2 shapes (generated, verified, status, stale_after, sources with resource/id), updated lint-policy.md, and added tests in test_validator_rules.py.
- Completed in commit `97e434e150f8f754b9d3ad5390415922fae329b8`; 42 tests passed and 1 published-install test was skipped by its documented environment gate. Review: Standards pass; Spec pass.
