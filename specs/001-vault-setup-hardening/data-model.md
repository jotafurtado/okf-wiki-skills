# Phase 1 Data Model

Entities are files and in-memory records — there is no database. Field names below are the exact
keys used on disk and in the JSON the scripts emit.

---

## Vault

The user-owned directory setup operates on. Never part of this repository.

```text
<vault>/
├── .okf-framework.yml         # Install manifest (R3)
├── .gitignore
├── AGENTS.md
├── CLAUDE.md
├── sources/{originals,captures,sessions}/
├── outputs/
└── wiki/
    ├── index.md
    ├── log.md
    ├── governance/{taxonomy.md,link-policy.md,policy.md,profiles/}
    ├── concepts/
    ├── sources/
    └── synthesis/
```

**Validation rules**

- `wiki/` is the OKF bundle; the manifest deliberately sits outside it.
- Directories are created empty except `wiki/index.md`, `wiki/log.md`, and `wiki/governance/*`.
- Nothing under `sources/` is ever written by this feature.

---

## InstallManifest

`<vault>/.okf-framework.yml`. Written by `apply`, read by `plan` and `status`. Its presence is
the sole discriminator between a framework vault and any other folder (FR-012).

| Field | Type | Notes |
|---|---|---|
| `framework_version` | string | Semantic version taken from `FRAMEWORK_VERSION` (R13) |
| `generated` | string | ISO 8601 UTC timestamp of the last successful apply |
| `answers` | Answers | The questionnaire, stored so rendered files can be re-rendered (R3) |
| `files` | list of ManagedFile | One entry per file setup wrote |

**Validation rules**

- Every `files[].path` is relative to the vault root and never escapes it.
- `framework_version` must parse as semantic versioning; a manifest that fails to parse aborts
  setup with the manifest named as the problem, and is never treated as absent.
- A manifest listing a path outside the vault, or containing a duplicate path, is inconsistent
  and aborts setup.

---

## ManagedFile

One entry inside the manifest, and the unit the five-state comparison operates on.

| Field | Type | Notes |
|---|---|---|
| `path` | string | Vault-root-relative, forward slashes |
| `sha256` | string | Hex digest of the bytes written at install or last approved update |
| `template` | string | Installed asset identifier, e.g. `assets/vault/wiki/governance/taxonomy.md` |
| `rendered` | boolean | True when the file is produced from the answers rather than copied verbatim |

---

## Answers

The five questions of the initial questionnaire (FR-007), stored in the manifest and used to
render templates.

| Field | Type | Allowed values | Default |
|---|---|---|---|
| `vault_name` | string | Non-empty | — |
| `content_language` | string | BCP 47 tag | `en` |
| `default_sensitivity` | string | One of `sensitivity_levels` | `private` |
| `authorized_providers` | list of string | Free-form provider names; empty list means none authorized | `[]` |
| `retained_types` | list of string | Subset of the shipped taxonomy; must include `Source`, `Concept`, and `Governance` | the full shipped list |

**Validation rules**

- `retained_types` may only remove types, never add them — adding a type is the governance
  skill's job and requires the extension rule, a version bump, and a log entry.
- An empty `authorized_providers` list is valid and meaningful: it records that the user
  authorized none, which the capture skill must honor.

---

## FileState

Computed, never stored. Derived from three hashes: `recorded` (manifest), `current` (disk), and
`expected` (fresh render of the current template with the stored answers). See R4.

| State | Condition | Behavior |
|---|---|---|
| `unchanged` | current = recorded, expected = recorded | No action |
| `updatable` | current = recorded, expected ≠ recorded | Offer update (FR-018) |
| `customized` | current ≠ recorded, expected = recorded | Report; never touch |
| `conflict` | current ≠ recorded, expected ≠ recorded | Show difference; require an independent per-path decision (FR-019) |
| `missing` | file absent from disk | Offer re-addition; never restore silently |

---

## SetupMode

Computed by `plan` before any write. Determines which behavior applies.

| Mode | Condition | Behavior |
|---|---|---|
| `init` | No framework directory exists | Full creation after approval (US1) |
| `adopt` | Framework directories exist, no manifest, and validator passes | Validate first, then propose an additive merge (US2, FR-014, FR-016) |
| `update` | Manifest present, validation passes | Five-state plan per file (US3) |
| `noop` | Manifest present, nothing to change | Report and exit without writing |
| `abort` | Required validation fails, manifest is unreadable, target is unwritable, or required Git consent is declined | Write nothing, report cause (FR-006, FR-014, FR-015) |

**State transitions**

```text
init  --apply-->  update        (manifest now exists)
adopt --apply-->  update        (manifest now exists)
update --apply--> update | noop (manifest refreshed)
abort  --------->  (terminal; no write occurred)
```

`apply` is refused for any plan whose mode is `abort`, and for any plan whose recorded vault
state no longer matches disk — a plan is only valid against the state it was computed from.

---

## SetupPlan

The JSON `plan` emits and `apply` consumes. Nothing is written until a plan is approved.

| Field | Type | Notes |
|---|---|---|
| `mode` | SetupMode | |
| `vault` | string | Absolute path |
| `framework_version` | string | Version that produced the plan |
| `installed_version` | string or null | From the manifest; null when none |
| `creates` | list of path | Files that will be added |
| `updates` | list of path | Files in state `updatable`, offered for update |
| `conflicts` | list of Conflict | Files in state `conflict`, each with a unified diff |
| `requires_git_initialization` | boolean | True when the target is not already in a Git repository; `apply` requires explicit consent |
| `customized` | list of path | Reported, untouched |
| `missing` | list of path | Offered for re-addition |
| `untouched` | list of path | Pre-existing content the plan will not modify |
| `abort_reason` | string or null | Populated only when `mode` is `abort` |
| `state_fingerprint` | string | Digest of the observed vault state; `apply` refuses a stale plan |

## Conflict

One file in state `conflict`. A plan contains one record for every such path; `apply` must reject
the plan until it receives exactly one valid decision for each record.

| Field | Type | Notes |
|---|---|---|
| `path` | string | Vault-root-relative path; unique within the plan |
| `diff` | string | Unified diff between current and expected content |
| `allowed_actions` | list | Exactly `keep`, `apply`, `alongside` |

`keep` preserves current bytes, `apply` writes expected bytes, and `alongside` writes expected
bytes as `<name>.new.md` while preserving current bytes. A decision never applies to another
conflict implicitly.

---

## Finding

One reported problem from the validator. Extends today's output with the labelling FR-025
requires.

| Field | Type | Notes |
|---|---|---|
| `rule` | string | Stable identifier, e.g. `type-not-allowed`, `relation-not-allowed` |
| `severity` | enum | `error`, `warning`, `information` |
| `detection` | enum | `automatic` or `judgment` — every published rule carries one (FR-025) |
| `file` | string | Bundle-relative path |
| `message` | string | What is wrong |
| `suggestion` | string | What to do about it |

**Validation rules**

- A rule skipped because its governance key is absent emits an `information` finding naming the
  rule and the missing key. A skipped rule is never silently counted as a pass (R5).
- Only `error` affects the exit code.

---

## GovernanceVocabulary

The machine-readable vocabulary the validator reads from the vault, rather than hardcoding (R5).

| Key | Source file | Consumed by |
|---|---|---|
| `allowed_types` | `wiki/governance/taxonomy.md` | Type check (existing) |
| `taxonomy_version` | `wiki/governance/taxonomy.md` | Reported, not enforced here |
| `allowed_relations` | `wiki/governance/link-policy.md` | Relation label check (new) |
| `sensitivity_levels` | `wiki/governance/policy.md` | Sensitivity value check (new) |
| `allowed_origins` | `wiki/governance/policy.md` | Origin value check (new) |
| `content_language` | `wiki/governance/policy.md` | Reported; never a finding |
| `default_sensitivity` | `wiki/governance/policy.md` | Used by capture and ingest, not validated here |
| `authorized_providers` | `wiki/governance/policy.md` | Used by capture, not validated here |

**Relationships**

- A page's `type` must appear in `allowed_types`; a page's `profile` must resolve to a file under
  `governance/profiles/`.
- A relation label used in a page's `# Relations` section must appear in `allowed_relations`.
- A page's `sources:` entries must resolve to existing files.
