# Tasks: Vault Setup and Framework Hardening

**Input**: Design documents from `specs/001-vault-setup-hardening/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, and
`.specify/memory/constitution.md`

**Tests**: Mandatory. The specification and constitution require deterministic unit, integration,
packaging, fixture, and invariant gates. Tests are written before their implementation task and
must fail for the intended missing behavior.

**Organization**: Tasks are grouped by user story. A task marked `[P]` changes a distinct file
and can proceed once its stated prerequisites are complete.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish the test layout and synthetic-only inputs used by every implementation
phase.

- [X] T001 Create shared pytest helpers for temporary vaults and deterministic answer files in `tests/conftest.py`
- [X] T002 [P] Create default and pruned questionnaire fixtures in `tests/data/answers-default.json` and `tests/data/answers-pruned.json`
- [X] T003 [P] Add the test-suite invocation and Python 3.9 matrix baseline in `.github/workflows/ci.yml`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish the single distributable template source and the setup skill surface before
any vault can be created.

**⚠️ CRITICAL**: Complete this phase before implementing any user story.

- [X] T004 Move the sole vault template bundle from `templates/vault/` to `skills/okf-wiki-setup/assets/vault/` and remove the old source directory
- [X] T005 [P] Create setup skill frontmatter, consent, approval, and script orchestration in `skills/okf-wiki-setup/SKILL.md`
- [X] T006 [P] Create valid setup discovery metadata in `skills/okf-wiki-setup/agents/openai.yaml`
- [X] T007 [P] Define exactly the five initialization questions and allowed answers in `skills/okf-wiki-setup/references/questionnaire.md`
- [X] T008 Add machine-readable relation and policy governance to `skills/okf-wiki-setup/assets/vault/wiki/governance/link-policy.md` and `skills/okf-wiki-setup/assets/vault/wiki/governance/policy.md`
- [X] T009 Update rendered vault agent instructions in `skills/okf-wiki-setup/assets/vault/AGENTS.md` and `skills/okf-wiki-setup/assets/vault/CLAUDE.md` for governed setup behavior
- [X] T010 Create the standard-library setup command skeleton and `FRAMEWORK_VERSION` source of truth in `skills/okf-wiki-setup/scripts/okf_setup.py`

**Checkpoint**: The package has one template source, a discoverable setup skill, and no setup
logic relies on a repository-root template.

---

## Phase 3: User Story 1 - Bootstrap a usable vault from a fresh install (Priority: P1) 🎯 MVP

**Goal**: A separately installed setup skill can plan and create a governed, Git-initialized
vault without a commit or a sibling skill.

**Independent Test**: Install only `okf-wiki-setup` from a staged local package with `npx skills
add`, bootstrap a clean temporary vault, and validate the resulting `wiki/` using the installed
vendored validator.

### Tests for User Story 1

- [X] T011 [P] [US1] Write init-plan, questionnaire, no-write-before-approval, and Git-decline tests in `tests/test_setup_plan.py`
- [X] T012 [P] [US1] Write fresh-apply, Git-without-commit, manifest-last, rollback, and partial-state-report tests in `tests/test_setup_apply.py`
- [X] T013 [P] [US1] Write setup-output validation tests in `tests/test_setup_output_validates.py`
- [X] T014 [P] [US1] Write staged-package single-skill installer and bootstrap test in `tests/test_published_install.py`

### Implementation for User Story 1

- [X] T015 [US1] Implement template rendering, SHA-256 managed-file inventory, and manifest serialization in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T016 [US1] Implement read-only `status` and `plan` commands with complete proposed writes and state fingerprints in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T017 [US1] Implement approved `apply` staging, journaled moves, mandatory `--initialize-git`, rollback, and final-manifest ordering in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T018 [US1] Vendor the standalone validator copy in `skills/okf-wiki-setup/scripts/validate_governance.py` from `skills/okf-wiki-lint/scripts/validate_governance.py`
- [X] T019 [US1] Update policy-consuming guidance to name `policy.md` and its keys in `skills/okf-wiki-capture/SKILL.md`, `skills/okf-wiki-ingest/SKILL.md`, `skills/okf-wiki-governance/SKILL.md`, and `skills/okf-wiki-query/SKILL.md`
- [X] T020 [US1] Make the installed-package test execute the installed setup script and prove it resolves only `skills/okf-wiki-setup/assets/vault/` and its vendored validator in `tests/test_published_install.py`
- [X] T021 [US1] Run the P1 test subset and record the exact synthetic bootstrap command and result in `specs/001-vault-setup-hardening/evidence.md`

**Checkpoint**: A clean machine/project can install the single setup skill and produce a
validated, uncommitted Git vault with no hand-created files.

---

## Phase 4: User Story 2 - Adopt a folder that already holds material (Priority: P2)

**Goal**: Setup validates and additively adopts a manifest-free folder without changing its
existing files.

**Independent Test**: Seed `sources/`, `.git`, editor files, and a hand-made governance file;
confirm an adoption plan names them untouched and their byte digests remain identical after apply.

### Tests for User Story 2

- [X] T022 [P] [US2] Add manifest-free adoption, reserved-empty-directory, and byte-preservation cases to `tests/test_setup_plan.py`
- [X] T023 [P] [US2] Add adoption apply, decline, and invalid-existing-governance abort cases to `tests/test_setup_apply.py`

### Implementation for User Story 2

- [X] T024 [US2] Implement manifest-free framework-folder validation and `adopt` mode detection in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T025 [US2] Implement additive merge planning that lists creates, untouched files, and never overwrites existing paths in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T026 [US2] Add adoption explanation, approval, and validation-failure handoff to `skills/okf-wiki-setup/SKILL.md`
- [X] T027 [US2] Run the P2 test subset and record the synthetic adoption exercise and result in `specs/001-vault-setup-hardening/evidence.md`

**Checkpoint**: An existing folder is either safely adopted without modifying prior content or
rejected before any write with actionable validation findings.

---

## Phase 5: User Story 3 - Update a vault without losing customizations (Priority: P3)

**Goal**: Setup detects per-file changes and requires an independent resolution for every
conflict.

**Independent Test**: Create a vault, edit two managed files, change their templates, select
`keep` for one and `alongside` for the other, and verify the selected result for each file.

### Tests for User Story 3

- [X] T028 [P] [US3] Add five-state hash comparison, current-version, missing-file, and noop cases to `tests/test_setup_plan.py`
- [X] T029 [P] [US3] Add per-path `keep`, `apply`, and `alongside` conflict-resolution tests to `tests/test_setup_apply.py`
- [X] T030 [P] [US3] Add stale-plan, omitted-conflict-choice, malformed-manifest, and failed-update rollback cases to `tests/test_setup_apply.py`

### Implementation for User Story 3

- [X] T031 [US3] Parse and validate install manifests, including duplicate and escaping paths, in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T032 [US3] Implement `unchanged`, `updatable`, `customized`, `conflict`, and `missing` state computation with unified diffs in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T033 [US3] Implement repeatable `<path>=keep|apply|alongside` resolution validation and manifest refresh in `skills/okf-wiki-setup/scripts/okf_setup.py`
- [X] T034 [US3] Document per-file update review, no defaults, and audit handoff in `skills/okf-wiki-setup/SKILL.md` and `specs/001-vault-setup-hardening/contracts/setup-cli.md`
- [X] T035 [US3] Run the P3 test subset and record the two-conflict synthetic exercise and surface review in `specs/001-vault-setup-hardening/evidence.md`

**Checkpoint**: No customized file can be changed by update unless its own explicit decision
authorizes it.

---

## Phase 6: User Story 4 - Trust the audit (Priority: P4)

**Goal**: The canonical validator correctly parses the supported frontmatter subset and reports
every decidable published rule with useful findings.

**Independent Test**: Run the validator on the valid and invalid synthetic vaults and compare
the complete error, warning, and information finding sets to their declarations.

### Tests for User Story 4

- [X] T036 [P] [US4] Add supported and unsupported frontmatter shape tests in `tests/test_frontmatter.py`
- [X] T037 [P] [US4] Add one test per automatic validator rule, exact finding fields, and exit-code cases in `tests/test_validator_rules.py`
- [X] T038 [P] [US4] Add a 1,000-page synthetic-vault performance budget case in `tests/test_validator_rules.py`

### Implementation for User Story 4

- [X] T039 [US4] Implement the strict stdlib-only frontmatter parser and `frontmatter-unsupported` findings in `skills/okf-wiki-lint/scripts/validate_governance.py`
- [X] T040 [US4] Implement governed relation, source-reference, origin, sensitivity, orphan, index-gap, and root-only exemption checks in `skills/okf-wiki-lint/scripts/validate_governance.py`
- [X] T041 [US4] Emit stable text and JSON `Finding` objects with severity, detection, file, message, suggestion, and summary in `skills/okf-wiki-lint/scripts/validate_governance.py`
- [X] T042 [US4] Label every audit rule as automatic or judgment and document skipped-governance-key behavior in `skills/okf-wiki-lint/references/lint-policy.md`
- [X] T043 [US4] Update valid synthetic governance and declared findings in `fixtures/synthetic-vault/` and `fixtures/synthetic-vault/expected-findings.md`
- [X] T044 [US4] Create one specimen per automatic finding and its declared set in `fixtures/invalid-vault/` and `fixtures/invalid-vault/expected-findings.md`
- [X] T045 [US4] Copy the completed canonical validator byte-for-byte to `skills/okf-wiki-setup/scripts/validate_governance.py`
- [X] T046 [US4] Run the P4 test subset and record the validator synthetic-fixture exercise and review in `specs/001-vault-setup-hardening/evidence.md`

**Checkpoint**: The audit's documented automatic rules are all mechanically evidenced, and setup
and lint share exactly the same validator.

---

## Phase 7: User Story 5 - Maintain the framework with enforced gates (Priority: P5)

**Goal**: Every constitutional automated gate is enforced, while behavior-bearing surface
consistency is documented by reviewable evidence rather than a misleading semantic-parity test.

**Independent Test**: Deliberately break each invariant in a scratch copy and confirm its named
test fails; review a behavior change and record the exercised fixture, affected surfaces, and
result.

### Tests for User Story 5

- [X] T047 [P] [US5] Add vendored-byte-identity, skill metadata, and published-list completeness tests in `tests/test_repo_invariants.py`
- [X] T048 [P] [US5] Add exact reference-findings and required finding-field failure-report tests in `tests/test_quality_gates.py`
- [X] T049 [P] [US5] Add English-scope and setup-version semantic-format checks in `tests/test_repo_invariants.py`

### Implementation for User Story 5

- [X] T050 [US5] List `okf-wiki-setup` in the published installation guidance in `README.md` and its package grouping in `skills.sh.json`
- [X] T051 [US5] Record deferred design findings with evidence and completion criteria in `docs/backlog.md`
- [X] T052 [US5] Add the full pytest, fixture-result, generated-output, identity, metadata/listing, and installed-package jobs to `.github/workflows/ci.yml`
- [X] T053 [US5] Complete the affected-surface inventory, synthetic-fixture commands, results, and reviewer sign-off in `specs/001-vault-setup-hardening/evidence.md`
- [X] T054 [US5] Verify the English governance and amendment record remains synchronized across `.specify/memory/constitution.md`, `.specify/templates/plan-template.md`, `.specify/templates/spec-template.md`, `.specify/templates/tasks-template.md`, `AGENTS.md`, `CLAUDE.md`, and `docs/decisions/0004-vault-setup-and-hardening.md`
- [X] T055 [US5] Run the P5 invariant and CI-equivalent test subset and record deliberate gate-failure evidence in `specs/001-vault-setup-hardening/evidence.md`

**Checkpoint**: A broken gate fails deterministically, while non-mechanical behavioral review has
durable, inspectable evidence.

---

## Phase 8: Polish and Cross-Cutting Validation

**Purpose**: Execute the published verification path and ensure artifacts are synchronized.

- [X] T056 [P] Run every scenario and update observed commands/results in `specs/001-vault-setup-hardening/quickstart.md`
- [X] T057 [P] Recheck all setup, manifest, validator, and governance contracts against implementation in `specs/001-vault-setup-hardening/contracts/`
- [X] T058 Run the full test suite, CI-equivalent commands, and whitespace validation; record results in `specs/001-vault-setup-hardening/evidence.md`
- [X] T059 Run `/speckit-analyze` after all artifacts and evidence are complete, recording any remaining findings in `specs/001-vault-setup-hardening/evidence.md`

---

## Dependencies and Execution Order

### Phase Dependencies

- **Phase 1**: Starts immediately.
- **Phase 2**: Depends on Phase 1 and blocks every story.
- **US1 (Phase 3)**: Depends on Phase 2; it is the MVP.
- **US2 (Phase 4)**: Depends on the setup command from US1 and the shared validator.
- **US3 (Phase 5)**: Depends on the manifest and apply protocol from US1.
- **US4 (Phase 6)**: Can begin after Phase 2, but T045 must complete before US1 and US2 final
  validation tests pass.
- **US5 (Phase 7)**: Depends on all implementation subjects from US1–US4.
- **Phase 8**: Depends on the desired stories and all required constitutional gates.

### User Story Dependencies

- **US1 (P1)**: MVP; no dependency on another user story.
- **US2 (P2)**: Reuses US1's plan/apply skeleton and the validator.
- **US3 (P3)**: Reuses US1's manifest and journal protocol.
- **US4 (P4)**: Provides the validator required by setup validation; its standalone rule work may
  proceed in parallel after Phase 2, then is integrated before final setup validation.
- **US5 (P5)**: Enforces the completed work of US1–US4.

## Parallel Opportunities

- Phase 2 tasks T005–T009 can run in parallel after T004 establishes the destination tree.
- Within US1, T011–T014 can run in parallel; T015–T018 are sequential core work.
- Within US4, T036–T038 can run in parallel, as can fixture work T043–T044 once validator rule
identifiers are stable.
- Within US5, T047–T049 can run in parallel; T050 and T051 can run in parallel with them.

## Parallel Example: User Story 4

```text
Task: "Add supported and unsupported frontmatter shape tests in tests/test_frontmatter.py"
Task: "Add one test per automatic validator rule in tests/test_validator_rules.py"
Task: "Add a 1,000-page synthetic-vault performance budget case in tests/test_validator_rules.py"
```

## Implementation Strategy

### MVP First

1. Complete Phases 1 and 2.
2. Complete US1, including the installed-package test and generated-output validation.
3. Validate the generated vault independently before beginning adoption or updates.

### Incremental Delivery

1. Deliver the distributable fresh setup (US1).
2. Add safe adoption (US2), then stateful updates (US3).
3. Harden and evidence the validator (US4).
4. Turn all gates and review evidence into mandatory release checks (US5).

## Format Validation

Every implementation task above uses the required checklist form: checkbox, sequential `T###`
identifier, optional `[P]`, user-story label for story phases, and an exact target path.

## Phase 9: Convergence

- [X] T060 CRITICAL Remove the duplicate root template tree so `skills/okf-wiki-setup/assets/vault/` is the sole vault-template source per FR-002 and ADR 0004 (contradicts)
- [X] T061 CRITICAL Validate manifest-free adoption candidates with the vendored validator before emitting an adoption plan in `skills/okf-wiki-setup/scripts/okf_setup.py` per FR-014 and US2/AC1 (partial)
- [X] T062 CRITICAL Replace the installer stub with a staged-package `npx skills add <source> --skill okf-wiki-setup --copy --yes` bootstrap test in `tests/test_published_install.py` per FR-003a and SC-007 (missing)
- [X] T063 Complete the journal, state fingerprint, explicit update acceptance, per-file diff, and rollback reporting protocol in `skills/okf-wiki-setup/scripts/okf_setup.py` per FR-010a and FR-018–021 (partial)
- [X] T064 Add required nested-frontmatter support, exact validator-rule behavior, and contract-aligned source-reference resolution in `skills/okf-wiki-lint/scripts/validate_governance.py` per FR-022–026 (partial)
- [X] T065 Create complete valid and invalid reference-vault specimens with exact expected finding declarations in `fixtures/synthetic-vault/`, `fixtures/invalid-vault/`, and their `expected-findings.md` files per FR-027 (missing)
- [X] T066 Add exact fixture-result, failure-report, performance, and acceptance coverage in `tests/test_frontmatter.py`, `tests/test_validator_rules.py`, `tests/test_setup_plan.py`, `tests/test_setup_apply.py`, and `tests/test_quality_gates.py` per FR-028 and SC-001–006 (partial)
- [X] T067 Add the full constitutional test matrix to `.github/workflows/ci.yml` per FR-029 (missing)
- [X] T068 Update the obsolete root-template repository-layout statement in `README.md` per plan: Structure Decision (contradicts)
- [X] T069 Complete per-skill synthetic-fixture exercises and behavior-bearing-surface review evidence in `specs/001-vault-setup-hardening/evidence.md` per FR-029a and Constitution VII (partial)
