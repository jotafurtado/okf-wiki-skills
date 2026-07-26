# OKF Wiki Method

## Purpose

Transform personal and professional sources into a navigable Markdown wiki in
Obsidian, maintained by agents and auditable by humans. The method follows the
LLM Wiki workflow and makes `wiki/` an OKF bundle.

## Responsibility boundaries

The framework defines invariants and extension points. Each vault defines its
concrete taxonomy, profiles, sensitivity, authorized providers, and link policy
under `wiki/governance/`.

The framework never allows local configuration to weaken these invariants:

1. `sources/` is immutable after capture.
2. Every non-reserved concept under `wiki/` has valid YAML frontmatter and a
   non-empty `type`.
3. Every used `type` belongs to the current local taxonomy.
4. Taxonomy changes are recorded and versioned.
5. Internal relationships use standard Markdown links, not competing syntaxes.
6. The agent never resolves contradictions silently.

## Lifecycle

### Capture

Place material under `sources/` and record its provenance. The content may be an
original, a clipped page, a transcript, a MarkItDown conversion, or a reviewed
conclusion from an AI session.

A session conclusion is an `ai-assisted` source, not primary evidence. It must
contain context, references, open questions, and a confidence level. The full
conversation transcript is optional and is not preserved by default.
Conversions record their tool, version, and command and pass a coverage check
before being considered complete.

### Ingestion

The agent reads the source and local governance, presents the principal
findings, and waits for confirmation before writing to the wiki. It then creates
or updates pages, relationships, citations, the index, and the operation log.

### Query

The agent starts from the index and reads only relevant pages. A useful answer
does not become persistent knowledge without an explicit request.

### Lint

Lint combines structural OKF validation with local rules for taxonomy, profiles,
links, provenance, contradictions, orphan pages, and index consistency. During
the pilot it runs after every ingestion, but it fixes content only when asked.

## Classification

`type` describes the shape of knowledge and remains small, controlled, and
stable. `profile` describes specialized structure. Tags and facets describe the
subject. For example, `legal-contract` may be a profile of `Artifact`, avoiding
a new type for every domain.

Initial taxonomy:

`Source`, `Entity`, `Artifact`, `Concept`, `Claim`, `Rule`, `Decision`,
`Procedure`, `Event`, `Metric`, `Question`, and `Governance`.

The agent may create a new profile automatically. It may create a new type only
when no suitable type exists and the category requires its own lifecycle,
template, and query behavior; the review must update the taxonomy and operation
log.

## Provenance and relationships

Facts, figures, rules, and interpretations must cite their source and, when
possible, a precise locator such as a page, section, timestamp, or excerpt.
Personal notes use `origin: human`.

Meaningful relationships appear under `# Relations` using the controlled
vocabulary: `supports`, `contradicts`, `supersedes`, `depends_on`, `part_of`,
and `related_to`. Links created only for incidental mentions are avoided.

## Personal operation and publication

The vault is private, may contain confidential material, and may be processed
only by AI providers authorized by the user. The framework repository contains
only rules, templates, documentation, and synthetic fixtures. Git is mandatory
for both the framework and vault; commits are never automatic.
