# 0002 — Compile knowledge from immutable sources

## Decision

Use `sources/`, `wiki/`, and `outputs/`. The agent manages the wiki, and sources
are immutable after capture.

## Consequences

- Corrections enter as a new source, erratum, or reviewed conversion.
- A wiki page preserves only its `# Human Notes` section.
- Conclusions from AI sessions are `ai-assisted` sources, not primary evidence.
- Emails and other directed material remain in `outputs/` until the user decides
  to preserve a decision or durable knowledge.
