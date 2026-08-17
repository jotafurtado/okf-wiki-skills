---
name: okf-wiki-governance
description: Maintain, extend, or review the local taxonomy, profiles, relationship vocabulary, and policy of an OKF Wiki. Use when a new knowledge shape does not fit existing governance, when reviewing type or profile changes, or when initializing governance for a vault. Do NOT use for initial vault setup (use okf-wiki-setup), routine source ingestion (use okf-wiki-ingest), capturing sources (use okf-wiki-capture), or querying the wiki (use okf-wiki-query).
license: Apache-2.0
---

# Govern the wiki

The framework is immutable at the vault level; local governance may extend it
without weakening source immutability, required types, provenance, link
integrity or validation.

## Read before changing

Read `wiki/governance/taxonomy.md`, the relevant profiles, `link-policy.md`,
`policy.md`, the index and log. Explain the proposed change before writing it.

## Classification rule

1. Use an existing type whenever it represents the knowledge shape.
2. Create a profile when the shape needs additional fields or a template but
   shares lifecycle and query behavior with an existing type.
3. Create a type only when no existing type fits and the new category has a
   distinct lifecycle, template, query behavior, clear boundary and expected
   recurrent use.
4. When adding a type, update `allowed_types`, increment `taxonomy_version`,
   define its boundary and examples, and append rationale to `wiki/log.md`.

Profiles live in `wiki/governance/profiles/<profile>.md` and declare the type
they apply to. Keep identifiers in English and use human-readable content in
the vault's chosen language.

Read `references/profile-template.md` before creating a profile.
