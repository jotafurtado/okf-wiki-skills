---
name: okf-wiki-capture
description: Capture immutable inputs for an OKF Wiki into sources/. Use when adding a PDF, office document, web clipping, video transcript, existing Markdown note, or AI-assisted session conclusion to a vault's sources/ directory before ingestion. Do NOT use for compiling sources into wiki concepts or creating pages in wiki/ (use okf-wiki-ingest), answering questions (use okf-wiki-query), or bootstrapping a vault (use okf-wiki-setup).
license: Apache-2.0
compatibility: "Python >= 3.10; MarkItDown CLI 0.1.6 for conversion"
---

# Capture sources

Read `wiki/governance/` before acting. Capture changes `sources/` only; never
create or update wiki concepts.

## Workflow

1. Read `wiki/governance/policy.md`; honor its sensitivity levels and provider
   restrictions.
2. Classify the input, then run `scripts/capture_source.py` with the input and
   `--vault <path>`. Add `--convert` only when a Markdown extraction adds value:

   ```bash
   python3 scripts/capture_source.py <input-or-url> --vault <path> \
     --source-kind original --sensitivity private
   python3 scripts/capture_source.py <input-or-url> --vault <path> \
     --convert --verification partial
   ```

3. If the command reports `duplicate` and exits 2, stop. Report the existing
   source; do not write a second copy or ingest it.
4. For converted documents, compare the capture with the original for section
   coverage, tables, images, attachments and OCR quality. Use `partial` until
   those checks pass; rerun capture as an erratum rather than editing an
   immutable source.
5. For an AI-assisted conclusion, use `--origin ai-assisted --source-kind
   knowledge-note`; preserve context, references and open questions in the
   input. Do not present it as primary evidence or preserve a full chat unless
   the user explicitly requests that.
6. Report the manifest identity, original path, derived capture path when
   present, canonical URL and verification status. Do not ingest automatically.

## Boundaries

- Read `wiki/governance/policy.md` before processing content; honor its
  `default_sensitivity`, `sensitivity_levels`, and `authorized_providers`.
- Do not ingest automatically. Tell the user what was captured and wait for an
  explicit ingest request.
- Do not preserve full AI chat transcripts unless the user explicitly requests
  it.

Read `references/source-metadata.md` when choosing metadata or handling an
AI-assisted session.
