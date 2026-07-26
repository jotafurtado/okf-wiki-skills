# Lint policy

## Automatic errors

- A non-reserved wiki Markdown file has no YAML frontmatter or no `type`.
- A `type` is absent from the local taxonomy.
- A declared profile does not exist under `governance/profiles/`.
- A local Markdown link points to a missing file.

## Automatic warnings

- A knowledge page has no citations or source reference.
- A concept has no inbound relationships.
- Contradictory claims lack an explicit conflict marker.
- The index omits a concept.

## Automatic information

- A source is old or lacks a precise locator.
- A frequently mentioned topic has no focused concept.

## Judgment required

- Whether a citation is sufficiently precise for a claim.
- Whether a contradiction has been resolved by adequate evidence.
