# 06 — Query and governance v0.2 alignment

**What to build:** Align the query skill with permissive OKF v0.2 consumer guidelines and structured synthesis persistence, while updating governance rules for profile creation and computational boundaries.

**Blocked by:** 02 — OKF 0.2 validator and lint policy alignment, 03 — Vault templates and setup v0.2 modernization, 05 — Ingest v0.2 concepts and reingest update path

**Status:** resolved

- [x] Query behaves as a permissive consumer that tolerates missing optional fields and broken links while highlighting staleness and trust tiers.
- [x] Sourced facts, interpretations, contradictions, and agent inferences are clearly distinguished in answers.
- [x] Saving an answer as durable synthesis requires explicit approval and follows the governed synthesis profile.
- [x] Query reference documentation provides concrete examples of cited responses.
- [x] Governance instructions define clear boundaries between lightweight profile extensions, new taxonomy types, and attested computations.

## Comments

- Claimed by implement-with-subagents.
- Completed in commit `da58d1a`: query now consumes imperfect OKF v0.2 bundles permissively, labels four evidence classes, evaluates trust and staleness from observable signals, and persists synthesis only through an approval-gated standalone helper with staged lint, collision protection, Human Notes preservation, newest-first logging, and crash recovery. Governance now defines profile, type, and Attested Computation boundaries with positive and negative examples. Verification: 94 tests passed, 1 documented published-install skip; query, governance, and setup packages passed `skills-ref validate`. Review: Spec pass; Standards pass.
