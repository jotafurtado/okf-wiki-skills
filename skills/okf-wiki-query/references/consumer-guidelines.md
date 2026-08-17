# Permissive v0.2 consumer guidelines

Query follows OKF v0.2 consumer behavior (see the framework spec): missing
optional families, unknown types, and broken links **never** cause the answer to
be refused. Producers fix those issues through ingest and lint; query reports
them and continues.

## Tolerate and continue

| Condition | Query behavior |
|-----------|----------------|
| Missing `generated`, `sources`, `status`, `verified`, `stale_after` | Read the page body; note absent families in the answer or a short **Coverage gaps** section. |
| Unknown `type` not in local taxonomy | Read if the file is Markdown with a body; do not refuse the bundle. |
| Broken local Markdown link | Note the broken target; follow other links and index entries. |
| Missing `profile` or unknown profile | Read the concept; do not block the answer. |
| Legacy v0.1 `timestamp` or `# Citations` | Treat as readable fallback; prefer v0.2 `generated` and footnoted `sources` when both exist. |
| Empty or minimal frontmatter on non-reserved files | Use title and body; flag weak provenance. |

## Surface without discarding

When gaps affect trust, list them explicitly, for example:

- "No `sources` frontmatter on [Page](…); claims below are from body text only."
- "Link to [Missing](wiki/missing.md) is broken; related content was not loaded."
- "`verified` is absent; human review is undetermined."

## Do not

- Refuse to answer because lint would report errors on the same pages.
- Invent missing metadata to fill gaps.
- Run ingest, capture, or governance changes during a read-only query.
- Write to `wiki/` unless the user explicitly approved durable synthesis
  persistence (see `synthesis-persistence.md`).
