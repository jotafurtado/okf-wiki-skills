---
type: Governance
title: Local taxonomy
description: Controlled vocabulary for this OKF Wiki instance.
taxonomy_version: 0.1.0
allowed_types:
  - Source
  - Entity
  - Artifact
  - Concept
  - Claim
  - Rule
  - Decision
  - Procedure
  - Event
  - Metric
  - Question
  - Governance
timestamp: 2026-07-24T00:00:00Z
---

# Taxonomy

| Type | Use when the page represents | Do not use for |
|---|---|---|
| Source | An immutable source or its captured representation | A synthesized claim |
| Entity | A person, organization, product, tool or identifiable actor | An abstract idea |
| Artifact | A concrete document, system, dataset or deliverable | The source file itself |
| Concept | An abstract idea, pattern, model or theory | A claim from one source |
| Claim | A source-backed assertion | A normative obligation |
| Rule | A policy, requirement, obligation or constraint | A factual observation |
| Decision | A confirmed choice and its rationale | An unconfirmed recommendation |
| Procedure | Repeatable steps | A one-off event |
| Event | A time-bound occurrence | A persistent entity |
| Metric | A defined measurement | An isolated number without definition |
| Question | An open research or decision question | A resolved conclusion |
| Governance | Rules that govern this wiki | Domain knowledge |

## Extension rule

Create a profile before creating a type whenever an existing type can represent
the knowledge shape. Add a type only when it needs distinct lifecycle,
template, query behavior and recurrent use. Record every type addition in
`/log.md` with rationale and version change.
