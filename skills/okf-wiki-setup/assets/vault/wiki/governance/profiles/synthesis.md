---
type: Governance
title: Synthesis profile
profile: synthesis
applies_to: Concept
description: Structure for a durable conclusion compiled from multiple sources.
---

# Synthesis

Governed shape for pages created by `okf-wiki-query` when the operator explicitly
approves durable persistence. Query must read this profile before writing.

# Required fields

- `type: Concept`
- `profile: synthesis`
- `title`
- `description`
- `status` (`draft` or `stable`)
- `sources`
- `generated` with `by` and `at` (use `okf-wiki-query/<version>` for agent writes)
- structured `sources` entries with `id` and `resource`; footnote labels match `id`
- `origin` and `sensitivity` per vault policy

Recommended when known: `verified` after operator sign-off.

# Required sections

- Summary (evidence-class-aware conclusion with footnoted claims)
- Sources compared or synthesized (linked sources; note unresolved contradictions)
- Relations (use allowed relation labels from link policy)
- Human Notes (preserve verbatim on every update)

# Persistence rules

- Path: `wiki/synthesis/<slug>.md`
- Update `wiki/index.md` and insert a newest-first dated section in `wiki/log.md` on create or material update
- Run lint before treating the write complete
- Never auto-create during a read-only query; explicit operator approval required

# Boundary

Use for durable conclusions that compare or combine multiple sources. Use a
source concept when representing one captured source without synthesis. Do not
use this profile for routine ingest output or attested computations (see
`Attested Computation` in taxonomy).