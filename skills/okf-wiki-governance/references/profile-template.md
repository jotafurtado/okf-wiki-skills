# Profile template

Lightweight profiles add fields and sections on an existing type without changing
that type's lifecycle or query semantics. Read `classification.md` before creating
or extending a profile.

```markdown
---
type: Governance
title: Legal contract profile
profile: legal-contract
applies_to: Artifact
description: Structure for a legal agreement represented as an artifact.
generated: { by: okf-wiki-governance/1, at: 2026-07-24T00:00:00Z }
---

# Required fields

- `parties`
- `effective_date`
- `governing_law`
- `sources` entries with stable `id` and `resource`

# Required sections

- Summary
- Relations
- Human Notes

# Boundary

Use for signed agreements and amendments. Use `Rule` for a specific obligation
extracted from an agreement.
```

Pages using this profile attribute claims with Markdown footnotes whose labels
match `sources[].id`; they do not add a body `# Citations` section.
