# Synthesis persistence

Durable synthesis is a **separate, explicit approval gate**. A useful chat answer
does not become wiki knowledge without operator consent.

## Gate sequence

1. Deliver the query answer in chat (with evidence classes and trust notes).
2. **Do not offer to save proactively.** Continue only when the user explicitly
   requests saving a synthesis (for example, "save this synthesis").
3. Read `wiki/governance/profiles/synthesis.md`. If missing, use
   `okf-wiki-governance` to create it — do not write a synthesis page first.
4. Draft the page and inspect processing state:

   ```bash
   python3 scripts/save_synthesis.py status --vault <path> --slug <slug>
   ```

5. Write a JSON proposal with `slug`, `title`, and complete Markdown `content`.
6. Show the operator the exact path (`wiki/synthesis/<slug>.md`), title, and
   `# Summary` excerpt. **Stop** until the user explicitly approves that draft.
7. Apply only after that approval, passing `--approve-synthesis`:

   ```bash
   python3 scripts/save_synthesis.py apply --vault <path> \
     --proposal <proposal.json> --approve-synthesis
   # For a previously saved synthesis:
   python3 scripts/save_synthesis.py apply --vault <path> \
     --proposal <proposal.json> --approve-synthesis --update
   ```

   The helper performs the atomic write under `wiki/synthesis/<slug>.md`,
   updates `wiki/index.md`, inserts a newest-first dated section in `wiki/log.md`,
   records `wiki/synthesis-state.json`, pre-lints the staged candidate, and
   journals multi-file writes with recovery on the next status or apply command.
8. Run `okf-wiki-lint` on the vault and report its findings. Fix producer errors
   before treating the operation complete.

Do not write synthesis pages, index links, or log entries by hand outside this
helper once a proposal is ready.

## Required page shape

```yaml
---
type: Concept
profile: synthesis
title: <human title>
description: <one sentence>
status: draft | stable
generated: { by: okf-wiki-query/1, at: <ISO-8601 UTC> }
sources:
  - id: <stable-key>
    resource: <wiki concept path or sources/ path>
    title: <optional>
origin: ai-assisted
sensitivity: <from policy>
---
```

Required body sections (from the synthesis profile):

- `# Summary` — conclusion in evidence-class-aware prose; footnote claims.
- `# Sources compared or synthesized` — list with links; note contradictions.
- `# Relations` — governed relation vocabulary.
- `# Human Notes` — preserve verbatim on update; use an empty section for new pages.

Footnote labels must match `sources[].id`. Do not restore a body `# Citations` list.

## Human Notes preservation

When updating an existing synthesis:

- Copy the existing `# Human Notes` section **verbatim**.
- Append new agent content to other sections only.
- Never delete or paraphrase operator notes.

## Lint before complete

Query does not bypass producer rules on write. A synthesis save is incomplete if
`okf-wiki-lint` reports structural errors on the new or touched pages. Judgment-only
lint findings may remain but must be reported.

## Do not

- Offer to save after every answer.
- Save without `profile: synthesis` and `type: Concept`.
- Skip index or log updates.
- Commit git changes in the vault unless the user explicitly asks.