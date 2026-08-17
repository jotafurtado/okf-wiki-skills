---
status: accepted
---

# Adopt OKF v0.2 and the Agent Skills specification

The framework targets OKF v0.2 rather than preserving v0.1 as its authoring
model. Concept pages use `sources` and matching attribution footnotes,
`generated` and `verified` actors, lifecycle fields, and the optional trust and
freshness signals defined by v0.2. Readers remain permissive when optional
families are absent, while the framework validator enforces the declared v0.2
shape and local governance policy.

Every distributed skill follows the Agent Skills specification and official
authoring practices: concise `SKILL.md` instructions, explicit positive and
negative triggers, Apache-2.0 metadata, runtime compatibility declarations,
progressive disclosure through `references/`, deterministic helpers for fragile
writes, evaluations, and unified `agents/openai.yaml` discovery metadata.
Repository tests and `skills-ref` validation keep those package contracts from
drifting.

This clean cutover avoids two competing authoring models and makes provenance,
trust, lifecycle, installation, and routing mechanically reviewable. Historical
v0.1 documents remain useful context, but new templates, fixtures, examples,
and generated vault content use v0.2 only.
