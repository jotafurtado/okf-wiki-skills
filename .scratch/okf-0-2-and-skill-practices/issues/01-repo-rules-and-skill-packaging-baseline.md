# 01 — Repo rules and skill packaging baseline

**What to build:** Establish repository-wide compliance with the Agent Skills specification as a non-negotiable rule in agent instructions, and bring the frontmatter and discovery metadata of all six skills up to the standard with explicit trigger conditions and negative triggers.

**Blocked by:** None — can start immediately.

**Status:** resolved

- [x] Repository agent instruction files explicitly require all skills in this repository to comply with the Agent Skills specification and authoring guides.
- [x] Root instructions declare the project language policy so generated tooling artifacts stay in English.
- [x] All six skills declare compliant YAML frontmatter with `name` matching directory, `license: Apache-2.0`, and `compatibility` where runtime dependencies exist.
- [x] Every skill description includes clear trigger criteria and negative triggers to prevent false activations.
- [x] Discovery metadata across all skills shares a single unified schema.
- [x] Packaging invariants and metadata integrity checks pass in automated validation.

## Comments

- Claimed by implement-with-subagents
- Completed in commit `74d97ff1e9ae7c6df2c4bb5c2cf660fb551a9441`; 35 tests passed and 1 published-install test was skipped by its documented environment gate. Review: Spec pass; Standards degraded-pass after the reviewer stalled.
