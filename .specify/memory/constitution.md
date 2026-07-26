<!--
Sync Impact Report
==================
Version change: 1.0.0 → 1.1.0
Bump rationale: MINOR. The amendment materially expands repository language
governance, distinguishes behavioral parity from structural agent metadata,
moves the canonical vault template path, and makes quality gates explicit.
No core principle is removed.

Modified principles:
- I. Immutable sources, compiled knowledge → wording translated; semantics unchanged
- II. Controlled taxonomy, extensible profiles → wording translated; semantics unchanged
- III. Provenance before synthesis → wording translated; semantics unchanged
- IV. Explicit relations, one link syntax → wording translated; semantics unchanged
- V. No silent contradiction resolution → wording translated; semantics unchanged
- VI. Framework invariants above local governance → wording translated; semantics unchanged
- VII. Agent-neutral core → behavior-bearing surfaces and structural metadata clarified

Added sections:
- None

Removed sections:
- None

Dependent artifacts:
- ✅ .specify/templates/plan-template.md — v1.1.0 gates and surface definitions
- ✅ .specify/templates/spec-template.md — constitution constraints made explicit
- ✅ .specify/templates/tasks-template.md — mandatory governance tasks made explicit
- ✅ docs/decisions/0004-vault-setup-and-hardening.md — amendment proposal and migration plan
- ✅ docs/method.md — translated to the repository language
- ✅ docs/decisions/0001-framework-and-vault.md — translated
- ✅ docs/decisions/0002-knowledge-lifecycle.md — translated
- ✅ docs/decisions/0003-taxonomy-links-and-validation.md — translated
- ✅ AGENTS.md and CLAUDE.md — repository language rule added
- ✅ .agents/skills/speckit-tasks/SKILL.md — constitutional gate exception added
- ✅ other .agents/skills/speckit-*/SKILL.md files — reviewed; no stale guidance
- ✅ README.md — reviewed; no constitutional wording change required

Follow-up TODOs:
- Implement and automate the v1.1.0 gates as part of feature 001.
- Move templates to skills/okf-wiki-setup/assets/vault/ as part of feature 001.
- Regenerate feature 001 spec, plan, and tasks from the amended constitution.
-->

# OKF Wiki Skills Constitution

This constitution governs the `okf-wiki-skills` repository, which publishes the
framework: skills, templates, documentation, and synthetic fixtures. It does not
govern the private content of an individual vault; it governs the rules that the
framework imposes on vaults. Every principle below is a verifiable obligation on
repository artifacts.

## Core Principles

### I. Immutable sources, compiled knowledge

Skills MUST treat `sources/` as immutable after capture and MUST restrict durable
knowledge writes to `wiki/`. A correction MUST enter as a new source, erratum, or
reviewed conversion, never as an edit to the original source. No skill may rewrite
or delete a captured source.

Within a wiki page, only the `# Human Notes` section is preserved across
recompilations; all other content is agent-compiled and replaceable. Material from
`outputs/` MUST NOT become durable knowledge without explicit user approval:
either its original is captured as a new source, or the synthesis is written as a
governed page based only on existing sources.

**Rationale:** Traceability depends on a stable evidence base. Editing a source
breaks the chain between a claim and its origin.

### II. Controlled taxonomy, extensible profiles

Every non-reserved concept written under `wiki/` MUST have valid YAML frontmatter
with a non-empty `type`, and that `type` MUST belong to the current local taxonomy.
`type` describes the shape of knowledge; `profile` describes specialized structure;
tags and facets describe subject matter.

Skills MUST prefer a profile over a new type. A new type is permitted only when no
existing type fits and the category has its own lifecycle, template, and query
behavior, with a clear boundary and expected recurring use. In that case, the skill
MUST update `allowed_types`, increment `taxonomy_version`, and record the rationale
in `wiki/log.md`.

**Rationale:** A small, stable vocabulary keeps queries predictable, while profiles
absorb domain variation without inflating the taxonomy.

### III. Provenance before synthesis (NON-NEGOTIABLE)

Facts, figures, rules, and interpretations written under `wiki/` MUST cite their
source and, when available, a precise locator such as a page, section, timestamp,
or excerpt. Personal notes MUST use `origin: human`.

Conclusions from AI sessions MUST be marked `origin: ai-assisted` and MUST NOT be
presented as primary evidence. They carry context, references, open questions, and
a confidence level. Automated conversions MUST record the tool, version, command,
and output path and MUST pass a coverage check before being declared complete. A
skill MUST NOT claim completeness without that check.

**Rationale:** Without a locator and origin, a claim cannot be audited or revoked
when its source changes.

### IV. Explicit relations, one link syntax

Skills MUST use standard Markdown links for internal relationships and MUST NOT
introduce a competing link syntax. Meaningful relationships MUST be declared in
`# Relations` using the controlled vocabulary: `supports`, `contradicts`,
`supersedes`, `depends_on`, `part_of`, and `related_to`. Links created only for
incidental mentions MUST be avoided.

**Rationale:** One syntax keeps the bundle portable and mechanically validatable;
named relationships make the graph queryable rather than decorative.

### V. No silent contradiction resolution

When competing claims are detected, a skill MUST display them with provenance and
MUST NOT choose a winner by overwriting one. A contradiction is closed only by an
objective source or an explicit user decision, recorded with `supersedes` and
noted in the operation log.

Ingestion MUST present its principal findings and wait for confirmation before
writing to the wiki. Lint always reports and MUST NOT fix content without a user
request. Query MUST NOT persist its answer without an explicit request.

**Rationale:** Conflict is information. Hiding it by overwrite converts a visible
disagreement into a silent error.

### VI. Framework invariants above local governance

Local vault governance under `wiki/governance/` defines the concrete taxonomy,
profiles, sensitivity policy, authorized providers, and link policy. Skills MUST
honor that configuration when it extends the framework and MUST NOT honor any
configuration that weakens Principles I–V.

Every skill that writes MUST read local governance before acting. Taxonomy changes
MUST be versioned and recorded.

**Rationale:** Extensibility without a common floor produces vaults that no longer
follow the same method and makes lint results meaningless.

### VII. Agent-neutral core

Method rules MUST remain agent-neutral. No `skills/*/SKILL.md` may make a framework
invariant conditional on a specific agent.

A behavioral change MUST reach every behavior-bearing surface affected by that
change in the same change set:

- `skills/<name>/SKILL.md` and its `references/`;
- `skills/okf-wiki-setup/assets/vault/AGENTS.md` and `CLAUDE.md` when the behavior
  is carried into a generated vault.

Files under `skills/<name>/agents/*.yaml` are discovery and interface metadata,
not an independent source of method behavior. Every framework skill MUST contain
`SKILL.md` and `agents/openai.yaml`; the skill frontmatter name MUST match its
directory, and `openai.yaml` MUST carry a non-empty `display_name` and
`short_description`. A behavioral change does not require a meaningless metadata
edit when those fields remain accurate.

Third-party tool installations under `.claude/skills/`, `.agents/skills/`, and
`.specify/` diverge by construction and MUST NOT be evaluated as framework agent
surfaces.

**Rationale:** Method behavior must stay consistent across the surfaces that carry
it, while automated gates must claim only what they can verify deterministically.

## Repository boundary and privacy

This public repository MUST contain only framework rules, templates,
documentation, and synthetic fixtures. Private vault content, confidential
material, real sources, and credentials MUST NOT be committed. Examples MUST use
`fixtures/synthetic-vault/` or another explicitly synthetic fixture.

Git is mandatory for both the framework repository and generated vaults. Agents
MUST NOT create commits automatically: the agent prepares changes and the human
decides whether to commit them. Setup MUST initialize Git when the target vault is
not already version-controlled; declining automatic initialization aborts setup
without creating a partially governed vault.

All framework-owned artifacts MUST be written in English, including `README.md`,
`docs/`, `specs/`, `.specify/memory/`, `.specify/templates/`,
`skills/*/SKILL.md`, `skills/*/references/`, `skills/*/agents/*.yaml`,
`AGENTS.md`, `CLAUDE.md`, the backlog, and commit messages. Framework identifiers,
field names, paths, and filenames MUST also be English.

Vault template and synthetic reference-vault prose MAY use the content language
declared by that vault, while identifiers, field names, paths, and filenames remain
English. Repository-owned agent instructions MUST declare the English framework
language rule. Commit messages MUST follow Conventional Commits.

The project is licensed under Apache-2.0. Derivative works MUST preserve applicable
copyright, license, and attribution notices from `NOTICE`. Compatibility with OKF
v0.1 is an independent implementation and MUST be described as such.

## Development workflow and quality gates

`docs/method.md` is the normative source for method invariants.
`docs/decisions/` records architecture and governance decisions. A structural
change—adding a skill, changing the boundary among `sources/`, `wiki/`, and
`outputs/`, or changing an invariant—MUST include a numbered ADR. A change to an
invariant MUST amend this constitution before implementation of the conflicting
behavior begins.

Before a framework change is merged or released, the following automated gates
MUST pass:

1. The full test suite.
2. The valid and invalid reference vaults produce exactly their declared findings.
3. `skills/okf-wiki-lint/scripts/validate_governance.py` passes against generated
   setup output.
4. Any vendored framework logic is byte-identical to its canonical source.
5. Every framework skill satisfies the structural metadata rules in Principle VII.
6. `README.md` and `skills.sh.json` include every published skill.

Each affected skill MUST also be exercised against
`fixtures/synthetic-vault/` or another purpose-built synthetic fixture. When the
exercise cannot be deterministic, the change record MUST name the scenario, result,
and reviewer. Behavioral surface consistency under Principle VII is a mandatory
review gate even when no deterministic semantic comparison exists.

The project is in a pilot phase. During the pilot, lint runs after every ingestion.
This is an operational cadence rather than an invariant and may change without an
amendment.

## Governance

This constitution supersedes all other project practices. When it conflicts with a
skill, template, specification, plan, or other document, the constitution prevails
and the divergent artifact MUST be corrected.

**Amendments.** An amendment MUST be proposed in a numbered ADR under
`docs/decisions/` before the constitution change is finalized. The ADR MUST state
the reason, affected principles and skills, compatibility impact, migration plan
for existing vaults when applicable, and rejected alternatives. The same change
set MUST update this file, its Sync Impact Report, its version line, and every
dependent template or runtime guidance document identified by the report.

**Versioning.** Semantic versioning applies:

- MAJOR: removal or backward-incompatible redefinition of a principle or
  governance obligation;
- MINOR: a new principle or section, or a material expansion or compatible
  clarification of governance;
- PATCH: wording, typo, or non-semantic clarification.

**Compliance.** The `Constitution Check` gate in
`.specify/templates/plan-template.md` MUST be evaluated before Phase 0 and again
after Phase 1. A plan that violates Principles I–VII or the repository boundary
MUST be changed. Other unresolved governance violations MUST either be corrected
or recorded in `Complexity Tracking` with the rejected simpler alternative and
the reason, but such a record never waives a constitutional MUST.

Every implementation task list MUST include the applicable automated gates,
manual review evidence, documentation synchronization, and ADR or migration work
required by this constitution. `/speckit-analyze` MUST treat uncovered
constitutional obligations as CRITICAL.

**Version**: 1.1.0 | **Ratified**: 2026-07-25 | **Last Amended**: 2026-07-25
