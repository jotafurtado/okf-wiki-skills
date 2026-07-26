# Implementation Plan: Vault Setup and Framework Hardening (v0.3)

**Branch**: `001-vault-setup-hardening` | **Date**: 2026-07-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-vault-setup-hardening/spec.md`

## Summary

Ship the missing floor of the framework — a sixth skill that bootstraps, adopts, and updates a
vault — and make the framework's own guarantees verifiable. The setup skill drives a
deterministic script that plans every write before touching disk, records a hashed install
manifest, and uses that manifest to distinguish a fresh vault from an adoption from an update.
The governance validator grows to cover every rule the published policy claims, gains a
hardened frontmatter parser, and becomes the shared arbiter of "valid vault" for both the audit
and setup. Reference vaults, a pytest suite, and a CI workflow turn the constitution's merge
gates from prose into failing builds.

## Technical Context

**Language/Version**: Python 3.9+ for both scripts (`from __future__ import annotations` keeps
modern annotation syntax available on the interpreter macOS ships). Markdown with YAML
frontmatter for all skill, template, and vault artifacts.

**Primary Dependencies**: None at runtime — standard library only, by decision. `pytest` for the
test suite and GitHub Actions for CI, both development-time only.

**Storage**: Plain files. Vault state lives in Markdown with YAML frontmatter; the install
manifest is a YAML document at the vault root, outside the validated `wiki/` bundle. No database,
no network.

**Testing**: `pytest` at the repository root, exercising both scripts directly and running setup
end-to-end into `tmp_path` fixtures.

**Target Platform**: A local developer machine (macOS and Linux) running Claude Code or Codex.
The vault is private, may be offline, and may hold confidential material.

**Project Type**: Agent Skills package — instruction files plus supporting deterministic
scripts. No application, no service.

**Performance Goals**: Validation of a 1,000-page vault completes in under 5 seconds on a
laptop; setup of a fresh vault completes in under 2 seconds excluding user interaction. Neither
is demanding — they exist so a future regression is visible.

**Constraints**: Zero runtime dependencies; each skill must work when installed alone; nothing
may reach the network; no vault content may enter this repository; writes are never made without
explicit approval and commits are never automatic.

**Scale/Scope**: Six skills, one maintainer, vaults expected up to a few thousand Markdown
files. This release touches five existing skills lightly, adds one, and rewrites the validator.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Derived from `.specify/memory/constitution.md` v1.1.0.

- [x] **I. Immutable sources** — PASS. Setup creates the `sources/` directory tree but writes no
      source into it; nothing in this feature reads, edits, or deletes a captured source.
- [x] **II. Controlled taxonomy** — PASS. Setup writes the governed taxonomy and may prune it per
      user answer; validation of `type` against `allowed_types` is preserved and extended, never
      relaxed. No new type is introduced.
- [x] **III. Provenance before synthesis** — N/A for setup, PASS for the audit. This feature
      writes no knowledge page. It strengthens provenance by making `sources:` references
      validated instead of assumed.
- [x] **IV. Explicit relations** — PASS. The relationship vocabulary moves from prose into
      machine-readable governance and becomes enforceable; no second link syntax is added.
- [x] **V. No silent conflict resolution** — PASS, and reinforced. Setup never overwrites a
      customized file: it surfaces the difference and defers to the user, which is the same rule
      applied at file level.
- [x] **VI. Framework invariants over local governance** — PASS. Setup reads governance before
      writing when any exists; the questionnaire can restrict the taxonomy but cannot disable a
      required field, a provenance rule, or a validation check.
- [x] **VII. Agent-neutral core** — PASS. `SKILL.md` and `agents/openai.yaml` are required for
      every shipped skill; CI verifies discovery metadata only. Vault `AGENTS.md` and `CLAUDE.md`
      are behavior-bearing setup assets and are reviewed and exercised where changed; no
      meaningless metadata edit is required for prose-only changes.
- [x] **Repository boundary and language** — PASS. Reference vaults stay synthetic; no vault
      content, credential, or real source is added. Framework-owned documentation, templates,
      specifications, and root agent instructions are English; generated vault prose follows the
      selected vault language.
- [x] **Git and consent** — PASS. Git is mandatory. Refusing initialization is a pre-approval
      abort with zero vault writes; successful initialization occurs before the final manifest
      write and is included in the rollback journal.
- [x] **Quality gates** — PASS. CI enforces tests, expected fixture results, generated-output
      validation, vendored identity, metadata/listing structure, and the isolated installed-skill
      path. A synthetic-fixture exercise and behavior-review record provide the mandatory manual
      evidence. ADR 0004 records the amendment before this plan is finalized.

Principles I–VII admit no recorded exception: a violating plan must be changed, not justified in
Complexity Tracking.

**Post-Phase 1 re-check**: Re-evaluated after the design below. All gates still PASS. One
deliberate duplication is recorded in Complexity Tracking; it is a trade-off the constitution
permits, not a principle violation.

## Project Structure

### Documentation (this feature)

```text
specs/001-vault-setup-hardening/
├── plan.md              # This file (/speckit-plan command output)
├── spec.md              # Feature specification
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── setup-cli.md
│   ├── validator-cli.md
│   ├── install-manifest.md
│   └── governance-frontmatter.md
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
skills/
├── okf-wiki-setup/                     # NEW
│   ├── SKILL.md                        # Questionnaire, approval, script orchestration
│   ├── agents/openai.yaml              # Codex surface
│   ├── scripts/
│   │   ├── okf_setup.py                # plan / apply / status
│   │   └── validate_governance.py      # Vendored, byte-identical to the canonical copy
│   ├── references/
│   │   └── questionnaire.md            # The five questions and their allowed answers
│   └── assets/vault/                   # MOVED from templates/vault/ — single source
│       ├── AGENTS.md
│       ├── CLAUDE.md
│       ├── gitignore.template
│       └── wiki/
│           ├── index.md
│           ├── log.md
│           └── governance/
│               ├── taxonomy.md
│               ├── link-policy.md
│               ├── policy.md           # NEW — the dangling reference, materialized
│               └── profiles/synthesis.md
├── okf-wiki-lint/
│   ├── SKILL.md
│   ├── references/lint-policy.md       # Rules relabelled automatic vs judgment
│   └── scripts/validate_governance.py  # CANONICAL
├── okf-wiki-capture/SKILL.md           # Names policy.md and the keys it reads (FR-008a)
├── okf-wiki-ingest/SKILL.md            # Reads policy.md; cites link-policy relations
├── okf-wiki-governance/SKILL.md        # Adds policy.md to its read-before-changing list
└── okf-wiki-query/SKILL.md             # Honors sensitivity from policy.md

README.md                               # Sixth skill listed (FR-034)
skills.sh.json                          # Sixth skill grouped (FR-034)
.specify/templates/{plan,spec,tasks}-template.md  # Constitution gates synchronized (FR-032)
.specify/memory/constitution.md         # Amended to 1.1.0 (FR-032)
docs/method.md                          # Translated (FR-030)
docs/decisions/0001..0004               # English ADR record; 0004 is the amendment

fixtures/
├── synthetic-vault/                    # Valid reference vault, realigned
│   └── expected-findings.md            # NEW — declared findings, asserted by the suite
└── invalid-vault/                      # NEW — one specimen per automatic finding
    └── expected-findings.md            # NEW

tests/                                  # NEW
├── test_frontmatter.py                 # Parser shapes
├── test_validator_rules.py             # One test per automatic rule, both fixtures
├── test_setup_plan.py                  # Mode detection: init / adopt / update / noop
├── test_setup_apply.py                 # Writes, manifest, rollback, idempotence
├── test_setup_output_validates.py      # FR-028: setup output passes the audit
├── test_published_install.py           # Installed single-skill package works in isolation
├── test_quality_gates.py               # Fixture results and failure-report contract
└── test_repo_invariants.py             # Vendor identity, metadata/listing structure

.github/workflows/ci.yml                # NEW — the constitution gates
CLAUDE.md                               # NEW — repository language and conventions
AGENTS.md                               # NEW — same, Codex surface
docs/backlog.md                         # NEW — deferred findings
docs/decisions/0004-vault-setup-and-hardening.md  # NEW — required by the constitution
```

**Structure Decision**: The repository keeps its current shape — `skills/`, `fixtures/`,
`docs/` — with two changes. `templates/vault/` moves wholesale into
`skills/okf-wiki-setup/assets/vault/` so the published install command actually delivers it, and
the root `templates/` directory disappears. A `tests/` directory and `.github/workflows/` appear
at the root, which is where a single-package Python suite and CI belong. The installed-skill test
uses the supported local source form, `npx skills add <staged-package> --skill okf-wiki-setup
--copy --yes`, against a clean project; it verifies the same distributable layout a repository
installation discovers without depending on a pre-existing remote release.

## Implementation Sequencing and Dependencies

The task generator must preserve these phases; later phases may add tests but may not replace the
acceptance evidence required by an earlier phase.

1. **Constitution and amendment baseline (complete)** — v1.1.0, its synchronized templates,
   ADR 0004, and the English scope are already established. All subsequent artifacts cite this
   baseline rather than re-amending it.
2. **Package boundary and setup inputs** — move vault templates into the setup skill's assets,
   add the setup metadata and questionnaire, and materialize `policy.md`. This precedes setup
   logic because the installed skill must render only installed assets.
3. **Deterministic setup core** — implement the manifest, adoption validation, five-state plan,
   per-file conflict decisions, mandatory-Git consent, journal rollback, and manifest-last
   protocol. Unit and end-to-end setup tests are created with this phase.
4. **Canonical validation and fixtures** — harden the canonical validator, vendor its exact
   copy, update governance vocabulary, and declare expected findings in valid and invalid
   fixtures. The setup-output validation test depends on both phases 2 and 4.
5. **Framework surfaces and evidence** — update affected existing skills, README, `skills.sh.json`,
   lint policy, and agent/vault behavior-bearing instructions. Record a synthetic-fixture
   exercise and a human behavior review for each changed behavior-bearing surface.
6. **Quality-gate integration** — add invariant, fixture-result, failure-report, isolated
   installed-package, and CI checks only after their subjects exist. CI is the final integrator;
   it must run the full automated suite and retain/manual-link the review evidence.

No phase may initialize, modify, or inspect a real vault. The published-install check uses a
temporary project and staged local package; it does not wait for a remote release.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No principle violation. One deliberate duplication is recorded because it is the kind of
trade-off a reviewer should see argued rather than discover.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| `validate_governance.py` exists twice — canonical in `okf-wiki-lint`, vendored in `okf-wiki-setup` | FR-003 requires each skill to work installed alone, and the published README documents single-skill installs. Setup must validate an existing vault before proposing any write (FR-014), so it cannot assume the lint skill is present. | Declaring lint a prerequisite breaks the documented single-skill install on the very first command. A second, lighter checker would create two competing definitions of "valid vault" inside one framework. Byte-identical vendoring with a CI identity test (FR-004) turns drift into a build failure instead of a silent bug. |
