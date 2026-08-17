---
name: okf-wiki-query
description: Answer questions from a governed OKF Wiki with traceable citations. Use when the user asks what the wiki knows, requests a comparison or synthesis, or wants to explore relationships in the knowledge graph. Do NOT use for auditing wiki integrity or linting (use okf-wiki-lint), compiling sources (use okf-wiki-ingest), capturing files (use okf-wiki-capture), or modifying governance taxonomy (use okf-wiki-governance).
license: Apache-2.0
---

# Query the wiki

## Retrieval

1. Read `wiki/index.md` first and identify relevant concepts.
2. Read the smallest useful connected set of pages, following standard Markdown
   links and `# Relations` as needed.
3. Consult source concepts, then immutable `sources/`, only when the wiki does
   not answer the question sufficiently.

## Answering

- Cite each material factual assertion with a Markdown link to its wiki concept.
- Distinguish sourced facts, interpretation, unresolved contradiction and your
  own inference.
- Read `wiki/governance/policy.md` and respect its `sensitivity_levels` and
  `default_sensitivity`: do not surface confidential material outside the scope
  authorized by the user.
- Do not write a query result to `wiki/` automatically. Offer a synthesis page
  only when it is durable and the user explicitly asks to save it.

If saving is approved, create the page under `wiki/synthesis/` with
`type: Concept` and `profile: synthesis`. Read
`wiki/governance/profiles/synthesis.md` first. If it is absent, create it
through the governance workflow before creating the page; then update the index
and append the query operation to the log.
