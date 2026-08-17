# Trust tiers and staleness

Assess trust and freshness **only from metadata and attributable body evidence
present on the pages you cite**. A missing signal is unknown, not negative.
Assign a tier only when the remaining observable evidence supports it; otherwise
report **undetermined**. Never invent `verified`, `stale_after`, or `confidence`.

## Staleness signals

Apply in order when the field exists:

| Signal | Present when | Query treatment |
|--------|----------------|-----------------|
| `status: deprecated` | Frontmatter | Treat content as superseded; say so near citations. |
| `stale_after` before today | Frontmatter date | Flag as **stale**; do not present as current fact without caveat. |
| `status: draft` | Frontmatter | Flag as **draft**; not finalized knowledge. |
| `status: stable` | Frontmatter | No lifecycle caveat from status alone. |
| None of the above | — | Do not claim staleness or stability from lifecycle metadata. |

`stale_after` in the future or absent does **not** imply staleness.

## Trust tiers (transparent)

Derive a tier per cited page from **observable** metadata. Multiple signals can
apply; use the lowest applicable tier and explain why.

### Tier A — verified current

All of:

- `status: stable` (or status absent but no draft/deprecated signal)
- `verified` present with at least one `{ by, at }` entry
- Not past `stale_after` when `stale_after` is declared
- `sources` list present with valid-looking `id` and `resource` entries

### Tier B — sourced, unverified

- `sources` present **or** body footnotes attribute claims, **and**
- `verified` absent, **and**
- Not `deprecated` and not past `stale_after`

### Tier C — weak or aging provenance

Any of:

- `status: draft`
- Past `stale_after`
- No `sources` and no attributable body footnotes on a knowledge concept
- `origin: ai-assisted` without `verified`

### Tier D — superseded or unreliable

- `status: deprecated`, **or**
- Broken `sources[].resource` for the claim you rely on (note the break)

### Undetermined

- The page role or available content is too incomplete or malformed to decide
  which tier applies.
- State the ambiguity: e.g. "Frontmatter is unreadable and page role is unclear."

## Local extensions

When present, mention but do not over-weight:

- `confidence: high | medium | low` — operator-assigned ingest judgment.
- `origin: external | human | ai-assisted` — provenance class, not verification.
- `sensitivity` — enforce policy; do not cite confidential pages outside scope.

## Answer pattern

Include a short **Trust notes** section when any cited page is not Tier A:

```markdown
### Trust notes
- [Concept](wiki/…) — Tier C (draft, no verified)
- [Page](wiki/…) — undetermined (frontmatter unreadable; page role unclear)
```
