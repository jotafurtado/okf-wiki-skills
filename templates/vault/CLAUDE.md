# OKF Wiki — Claude Code instructions

Read `wiki/index.md` and `wiki/governance/` before changing the wiki.

- Treat `sources/` as immutable.
- Treat `wiki/` as an OKF bundle. Every non-reserved Markdown file needs YAML
  frontmatter and a `type` from `wiki/governance/taxonomy.md`.
- Use standard Markdown links for internal relationships.
- Preserve `# Human Notes` unchanged unless the user explicitly asks otherwise.
- Do not ingest, persist query answers, fix lint findings, or commit Git changes
  without explicit user approval.
- Record every write operation in `wiki/log.md` and update `wiki/index.md`.
- Represent contradictions with sources; do not silently choose a winner.
