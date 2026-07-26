# 0004 — Add vault setup and harden framework governance

**Status:** Accepted

**Date:** 2026-07-25

## Decision

Add an independently installable `okf-wiki-setup` skill that creates, adopts,
and updates governed vaults. Move the canonical vault template bundle from
`templates/vault/` to `skills/okf-wiki-setup/assets/vault/` so the published
skill contains everything required for setup.

Amend the constitution to version 1.1.0 with these governance changes:

- all framework-owned artifacts and commit messages use English;
- generated vaults remain free to use their declared content language;
- behavior-bearing agent surfaces are distinguished from discovery metadata;
- structural metadata parity is automated, while behavioral consistency remains
  a mandatory review gate;
- framework quality gates explicitly cover tests, reference-vault expectations,
  setup-output validation, vendored-code identity, skill metadata, and published
  skill listings;
- Git remains mandatory for generated vaults, and setup aborts without writing
  when initialization is declined.

## Context

The existing vault templates are stored outside any published skill, so a user
installing through the supported command does not receive the files needed to
create a vault. Existing skills also refer to governance that no workflow
materializes.

Constitution version 1.0.0 requires Portuguese for internal documentation and
commit messages, while the feature and repository-facing agent guidance require
English. It also treats `agents/*.yaml` as a behavioral surface even though those
files contain discovery metadata only, making the stated parity gate impossible
to verify honestly.

The amendment resolves those conflicts before implementation begins.

## Affected principles and skills

- Principle VII is clarified to preserve behavioral consistency across surfaces
  that actually carry behavior and to define deterministic metadata checks.
- Repository language and quality-gate governance are materially expanded.
- Principles I–VI retain their existing semantics.
- The new `okf-wiki-setup` skill owns vault creation and the canonical templates.
- `okf-wiki-capture`, `okf-wiki-ingest`, `okf-wiki-governance`, and
  `okf-wiki-query` will read the governance created by setup.
- `okf-wiki-lint` remains the canonical governance validator; setup carries a
  byte-identical vendored copy so it works when installed alone.

## Compatibility and migration

Existing vaults remain compatible because no OKF content invariant or governed
path inside a vault changes. The setup skill adopts vaults without a manifest
additively and preserves all existing files. Vaults created by setup receive an
install manifest that enables future non-destructive updates.

Repository contributors must write framework artifacts and commit messages in
English after this amendment. Existing Portuguese method documentation and ADRs
are translated without changing their decisions.

The framework template source moves once. Stale references to
`templates/vault/` must be updated to
`skills/okf-wiki-setup/assets/vault/`; no second template copy remains.

## Rejected alternatives

- Keep templates at repository root: rejected because single-skill installation
  would still omit them.
- Require the lint skill alongside setup: rejected because every published skill
  must work when installed independently.
- Claim behavioral parity is mechanically checked: rejected because semantic
  equivalence between prose surfaces cannot be determined reliably in CI.
- Make Git optional for generated vaults: rejected because version history is a
  framework invariant and is required for auditable, reversible updates.
- Translate only new documents: rejected because two repository languages would
  leave agent instructions and generated commit messages inconsistent.

## Consequences

- The constitution and dependent Spec Kit templates move to version 1.1.0.
- Automated gates state only what they verify deterministically.
- Behavioral parity remains mandatory and requires review evidence when it
  cannot be checked mechanically.
- Feature planning must include migration, validation, documentation, packaging,
  and failure-path tasks required by the amended constitution.
