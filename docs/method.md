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

1. The bundle root declares `okf_version: "0.2"`.
2. Captured bytes under `sources/` are immutable and have a stable SHA-256
   identity; repeated capture reports the existing record instead of copying it.
3. Every non-reserved concept under `wiki/` has valid YAML frontmatter and a
   non-empty `type`.
4. Every used `type` belongs to the current local taxonomy.
5. Taxonomy changes are recorded and versioned.
6. Material claims use `sources` entries and matching attribution footnotes.
7. Internal relationships use standard Markdown links, not competing syntaxes.
8. Missing optional trust or lifecycle metadata never makes an otherwise valid
   concept unreadable.
9. Human Notes are preserved verbatim through agent-managed updates.
10. The agent never resolves contradictions silently.

## Lifecycle

### Capture

Capture computes a stable identity before writing. File inputs use their
SHA-256 content hash; URL inputs also record a canonical URL. The helper stores
one immutable original under `sources/originals/` and one manifest record.
Repeating the same bytes reports the existing source record and does not create
a second source. Canonical URLs remain provenance metadata rather than identity.

The content may be an original, a clipped page, a transcript, a MarkItDown
conversion, or a reviewed conclusion from an AI session. A session conclusion
is an `ai-assisted` source, not primary evidence. It must contain context,
references, open questions, and a confidence level. The full conversation
transcript is optional and is not preserved by default. Conversions record
their tool, version, command, and coverage result before capture completes.

### Ingestion

The agent reads the captured source and local governance, presents three to
five durable takeaways, and waits for explicit approval before writing. New
pages use OKF v0.2 frontmatter, stable `sources[].id` values, and matching
per-claim attribution footnotes. The ingest helper stages the complete
candidate bundle, runs the mechanical validator, then atomically updates pages,
the index, the newest-first operation log, and source processing state.

Re-ingestion is explicit. It may update only pages already associated with the
captured source, must retain every associated path, and preserves `# Human
Notes` verbatim. New knowledge from a new source may update an existing concept
only when that path is declared in the proposal; it never creates a parallel
concept to avoid an update.

### Query

The agent starts from the index and reads only the smallest relevant connected
set. Optional OKF v0.2 metadata may improve trust and freshness reporting but
its absence does not block an answer. Material statements are separated into
sourced facts, interpretation, contradiction, and agent inference. Trust is
derived from attributable body evidence and declared metadata, never invented,
and the vault sensitivity policy limits disclosure.

A useful answer does not become persistent knowledge without an explicit
request. Approved synthesis uses the governed synthesis profile, preserves
Human Notes, updates the index and newest-first log atomically, and passes
mechanical validation before commit.

### Lint

Lint combines structural OKF v0.2 validation with local rules for taxonomy,
profiles, links, provenance, lifecycle, and index consistency. Deterministic
findings are automatic; citation precision, contradiction marking, topic
extraction, and takeaway fidelity remain explicit judgment checks. An available
upstream OKF checker is a separate recorded gate, and its absence is reported
as unavailable rather than a pass. During the pilot lint runs after every
ingestion, but it fixes content only when asked.

## Classification

`type` describes the shape of knowledge and remains small, controlled, and
stable. `profile` describes specialized structure. Tags and facets describe the
subject. For example, `legal-contract` may be a profile of `Artifact`, avoiding
a new type for every domain.

Initial taxonomy:

`Source`, `Entity`, `Artifact`, `Concept`, `Claim`, `Rule`, `Decision`,
`Procedure`, `Event`, `Metric`, `Question`, `Governance`, and
`Attested Computation`.

The agent may create a new profile automatically. It may create a new type only
when no suitable type exists and the category requires its own lifecycle,
template, and query behavior; the review must update the taxonomy and operation
log.

## Provenance and relationships

Every material claim uses a Markdown footnote whose label matches a stable
`sources[].id`. The source entry names a resolvable resource and may carry
objective credibility signals such as author, usage count, usage window, and
last modification date. Personal notes use `origin: human`.

`generated` records who produced the current content and when it changed;
`verified` records independent confirmation events. Consumers derive trust
from those signals rather than storing a subjective score. `status` declares
draft, stable, or deprecated content, while `stale_after` provides an absolute
freshness boundary. Missing optional families mean unknown, not invalid.

Meaningful relationships appear under `# Relations` using the controlled
vocabulary: `supports`, `contradicts`, `supersedes`, `depends_on`, `part_of`,
and `related_to`. Links created only for incidental mentions are avoided.

## Personal operation and publication

The vault is private, may contain confidential material, and may be processed
only by AI providers authorized by the user. The framework repository contains
only rules, templates, documentation, and synthetic fixtures. Git is mandatory
for both the framework and vault; commits are never automatic.
