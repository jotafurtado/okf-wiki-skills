# Concept template

```markdown
---
type: Concept
title: Example title
description: One sentence describing the concept.
tags: [example]
generated: { by: okf-wiki-ingest/1, at: 2026-08-16T00:00:00Z }
verified: { by: human/operator, at: 2026-08-16T00:00:00Z }
status: stable
sources:
  - id: source-claim
    resource: ../sources/example.md
origin: external
sensitivity: private
confidence: medium
---

# Definition

This durable claim is attributable to a precise source location.[^source-claim]

# Relations

`supports` [Related concept](related-concept.md).

[^source-claim]: [Source title](../sources/example.md), section “Example”.

# Human Notes

<!-- Preserved verbatim by the ingest helper. -->
```

Each proposal is a JSON object with `source_id`, three to five approved
`takeaways`, and `pages`. Every page has a path relative to `wiki/`, a title,
and the complete Markdown content shown above. Add `update_paths` when a new
source intentionally updates existing pages; re-ingestion already derives its
required existing paths from processing state. Omit `profile`, `verified`,
`status`, or local extension fields when they do not apply. Do not restore the
v0.1 `timestamp` field or a `# Citations` section.

A proposal must include one page under `wiki/sources/` whose frontmatter has
`captured_source_id: <proposal.source_id>`. This binds the compiled provenance
page and processing state to the immutable capture manifest entry.
