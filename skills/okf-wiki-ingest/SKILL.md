---
name: okf-wiki-ingest
description: Compile immutable sources into a governed, interlinked OKF Wiki. Use when the user asks to ingest a captured source, process material in sources/, or update knowledge from a new document. Do NOT use for capturing raw files into sources/ (use okf-wiki-capture), answering questions from the wiki (use okf-wiki-query), modifying taxonomy or profiles without a source (use okf-wiki-governance), or bootstrapping a vault (use okf-wiki-setup).
license: Apache-2.0
---

# Ingest a source

Treat `wiki/` as the OKF bundle. Read `wiki/index.md`, `wiki/log.md`, and all
relevant files under `wiki/governance/` before writing.

## Workflow

1. Identify the requested unprocessed source; never alter it.
2. Read it completely, including important referenced images or attachments.
3. Present three to five key takeaways and wait for the user's confirmation
   before changing the wiki.
4. Create or update a `Source` concept under `wiki/sources/` with provenance,
   sensitivity, summary, citations and precise locators where available.
5. Extract only distinct, durable concepts. Prefer updating an existing concept
   over creating a near-duplicate.
6. Select a `type` from `governance/taxonomy.md` and a profile when applicable.
   Follow the extension rule when neither fits; record every taxonomy revision.
7. Use relative standard Markdown links. State meaningful edges in `# Relations`
   using the local relationship vocabulary.
   Read `wiki/governance/policy.md` for `default_sensitivity` and
   `sensitivity_levels` before assigning sensitivity.
8. Preserve `# Human Notes` verbatim in any page updated by the agent.
9. Add citations for facts, numbers, rules and interpretations. Do not silently
   resolve contradictions; record both positions and their sources.
10. Update `wiki/index.md`, append an entry to `wiki/log.md`, then run the lint
    skill. Report changes but do not commit them.

## Frontmatter baseline

Every concept requires `type`. Use `title`, `description`, `tags`, `timestamp`,
`sources`, `origin`, `sensitivity`, `confidence` and `profile` where useful.
Unknown keys are allowed by OKF but must follow local governance.

Read `references/concept-template.md` for the standard shape of a concept.
