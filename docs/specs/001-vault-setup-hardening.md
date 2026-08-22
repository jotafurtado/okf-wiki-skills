# Feature Specification: Vault Setup and Framework Hardening (v0.2)

**Feature Branch**: `001-vault-setup-hardening`

**Created**: 2026-07-25

**Status**: Draft

**Input**: User description: "OKF Wiki Skills v0.2 hardening: add an okf-wiki-setup skill that bootstraps a vault (moving templates/vault into the skill so it is actually distributed by npx skills add), with greenfield/brownfield detection driven by a hashed install manifest, additive merge plus template updating that never overwrites user-customized files, a vendored copy of the governance validator with a CI identity test, expanded mechanical validation in validate_governance.py with a hardened stdlib-only YAML parser, aligned valid and invalid fixtures plus a test that the setup output passes the validator, GitHub Actions enforcing the constitution gates, an English-only repository language policy with root CLAUDE.md and AGENTS.md, a constitution amendment to 1.1.0, ADR 0004, and a docs/backlog.md capturing deferred findings."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Bootstrap a usable vault from a fresh install (Priority: P1)

Someone installs the OKF Wiki skills, creates an empty folder for their new vault, opens
their agent in it, and asks to set up the vault. A short guided conversation asks for the
vault name, the content language, the default sensitivity, the authorized AI providers, and
whether to prune the starting taxonomy. The agent shows exactly what it will create, waits
for approval, then writes the full vault: immutable-source folders, the wiki bundle with a
seeded index and log, an outputs folder, governance files reflecting the answers given,
agent instruction files, a gitignore, and a version-controlled repository. Nothing is
committed.

**Why this priority**: This is the missing floor of the whole framework. Every other skill
opens by reading the vault's governance, and today nothing in the product creates it — the
vault templates are not even delivered by the published install command. Until this works,
the other four skills cannot be used at all by anyone who installed them.

**Independent Test**: Install only the published setup skill into an empty directory through
the supported install command, run it without any sibling skill present, answer the questions,
and confirm the resulting vault passes governance validation.

**Acceptance Scenarios**:

1. **Given** an empty folder, **When** the user runs setup and approves the plan, **Then**
   the complete vault structure exists, governance reflects every answer given, and version
   control is initialized with no commit made.
2. **Given** an empty folder, **When** the user is shown the write plan and declines,
   **Then** no file or directory is created.
3. **Given** a folder containing only unrelated harmless content such as existing version
   control data, an editor configuration folder, or a gitignore, **When** setup runs,
   **Then** that content is preserved untouched, the user is not asked about it, and the
   vault is created alongside it.
4. **Given** the user answers that a subset of the starting taxonomy should be pruned,
   **When** the vault is written, **Then** the taxonomy contains only the retained types and
   validation accepts the reduced list.
5. **Given** a completed setup, **When** governance validation runs against the new vault,
   **Then** it reports zero errors and zero warnings.

---

### User Story 2 - Adopt a folder that already holds material (Priority: P2)

Someone has already been collecting documents and notes in a folder, possibly with a sources
directory of their own, before discovering the framework. They run setup in that folder. The
agent recognizes that this is not a framework vault — there is no install manifest — treats
the situation as adoption, and proposes an additive merge: it lists precisely what is missing
and will be created, and what already exists and will not be touched. Only after approval
does it write.

**Why this priority**: Adoption is the realistic path into the framework and the case a
strict "folders must not exist" rule would block. It is separable from P1: the greenfield
flow delivers value on its own, but without adoption every existing collection must be
manually rearranged before the framework can be used.

**Independent Test**: Create a folder containing a sources directory with arbitrary files and
no manifest, run setup, and confirm the pre-existing files are byte-identical afterwards
while the missing framework pieces have been added.

**Acceptance Scenarios**:

1. **Given** a folder with a pre-existing sources directory containing files and no install
   manifest, **When** setup runs, **Then** it reports the adoption plan separating what will
   be created from what will be left alone, and writes only after approval.
2. **Given** the same folder, **When** the merge completes, **Then** every pre-existing file
   is unchanged and the vault now passes governance validation.
3. **Given** a folder with no manifest but with a hand-made taxonomy file in the expected
   governance location, **When** setup runs, **Then** that file is listed as
   existing-and-untouched and setup does not replace it with the template version.
4. **Given** an adoption plan, **When** the user declines, **Then** nothing is written.

---

### User Story 3 - Update a vault without losing customizations (Priority: P3)

Someone who set up a vault months ago upgrades the skills and runs setup again. The agent
finds the install manifest, confirms the vault is valid, and reports what changed in the
framework since installation. Files it wrote that the user never touched are offered for
update. Files the user edited are never overwritten: the agent shows the difference and lets
the user decide to keep, apply, or save the new version alongside. Anything newly added by
the framework is offered as an addition.

**Why this priority**: It is what makes the framework maintainable over time rather than a
one-shot scaffold, and it is the payoff of recording fingerprints at install time. It is
separable because the first install is useful before any update exists.

**Independent Test**: Set up a vault, hand-edit two generated files, change their templates,
re-run setup, choose different resolutions for the two conflicts, and confirm each selected
outcome is applied without changing the other file.

**Acceptance Scenarios**:

1. **Given** a vault whose install manifest is present and whose validation passes, **When**
   setup runs again, **Then** it reports the framework version installed, the version now
   available, and the per-file update plan.
2. **Given** a generated file whose content still matches its recorded fingerprint, **When**
   the user approves the update, **Then** the file is replaced with the new template version
   and its recorded fingerprint is refreshed.
3. **Given** multiple generated files whose content no longer matches their recorded
   fingerprints, **When** the update runs, **Then** no file is overwritten automatically; the
   user is shown every difference and chooses keep, apply, or alongside independently for each
   file, with one choice never affecting another file.
4. **Given** a vault whose install manifest is present but whose validation fails, **When**
   setup runs, **Then** it writes nothing, reports why validation failed, and directs the
   user to the audit skill rather than attempting repair.
5. **Given** a vault already at the current framework version with no customizations,
   **When** setup runs, **Then** it reports that nothing needs to change and writes nothing.

---

### User Story 4 - Trust the audit (Priority: P4)

Someone runs the audit and needs to know that a clean report means something. The published
audit policy states which findings are detected mechanically and which depend on the agent's
judgment, and every mechanical rule is proven by a reference case that fails without it. The
audit correctly reads the metadata shapes the framework itself prescribes, including nested
blocks, rather than silently mangling them.

**Why this priority**: The audit is the framework's only enforcement mechanism, and today it
implements roughly half of the policy it publishes while quietly flattening nested metadata.
It is separable: setup delivers a usable vault whether or not the audit's coverage grows.

**Independent Test**: Run the audit against a deliberately invalid reference vault containing
one instance of every mechanical finding and confirm each is reported with its file and a
suggested fix; run it against the valid reference vault and confirm its exact declared finding
set (zero errors, with any declared warnings retained).

**Acceptance Scenarios**:

1. **Given** a page whose declared relationship label is outside the governed vocabulary,
   **When** the audit runs, **Then** the page and the offending label are reported.
2. **Given** a page whose metadata cites a source file that does not exist, **When** the
   audit runs, **Then** the missing reference is reported.
3. **Given** a concept that no other page links to and that the index omits, **When** the
   audit runs, **Then** both the orphan and the index gap are reported.
4. **Given** a page whose metadata uses a value outside the allowed set for origin or
   sensitivity, **When** the audit runs, **Then** the invalid value is reported.
5. **Given** a source record containing a nested conversion block, **When** the audit runs,
   **Then** the nested values are read correctly and no false finding is produced.
6. **Given** the published audit policy, **When** a reader consults it, **Then** every listed
   rule is marked as either automatically detected or requiring human judgment.

---

### User Story 5 - Maintain the framework with enforced gates (Priority: P5)

A maintainer opens a change to the framework. Automated checks enforce the constitution's
deterministic gates: the test suite passes, reference vaults match their declared findings,
setup output validates, duplicated audit logic is identical, skill metadata is structurally
valid, and published skill lists are complete. The maintainer records synthetic-fixture
exercise and review evidence that behavior-bearing agent surfaces remain consistent. Every
framework artifact is in English, and the language rule lives where agents actually read it, so
generated commit messages follow it too.

**Why this priority**: These gates protect the previous four stories from silently rotting.
They deliver no user-visible capability on their own, which is why they come last, but the
constitution ratified for this project currently states merge gates that nothing enforces.

**Independent Test**: Deliberately break every deterministic gate in a scratch branch — diverge
the two validator copies, remove required skill metadata, omit a published skill from its list,
and change a reference expectation — and confirm each produces a failing check. Review a
behavioral change against its affected instruction surfaces and record the evidence.

**Acceptance Scenarios**:

1. **Given** a change that makes the two copies of the audit logic differ, **When** the
   automated checks run, **Then** they fail and name the divergence.
2. **Given** a framework skill missing its required agent metadata or carrying invalid metadata,
   **When** the automated checks run, **Then** they fail and identify the skill.
3. **Given** the repository, **When** a contributor or an agent inspects it for the project
   language, **Then** English is declared in the repository's own agent instruction files, and
   commit messages generated by tooling follow it.
4. **Given** the deferred findings from the design review, **When** a maintainer plans the
   next release, **Then** each is recorded in the repository with its evidence and its
   completion criterion.
5. **Given** the release is complete, **When** a maintainer inspects the governance record,
   **Then** the constitution states the new language policy and the new template location at a
   raised version, a numbered architecture decision records the added skill, and the published
   skill list and packaged grouping both include it.
6. **Given** a change alters method behavior, **When** it is prepared for merge or release,
   **Then** its record identifies the synthetic-fixture exercise and the reviewed
   behavior-bearing surfaces with the result of each review.

---

### Edge Cases

- A folder contains an empty directory with a reserved framework name: treated as adoption,
  since no manifest is present, and the missing contents are proposed as additions.
- The install manifest exists but is unreadable or internally inconsistent: setup writes
  nothing and reports the manifest as the problem, rather than assuming a fresh install and
  overwriting files.
- A generated file recorded in the manifest was deleted by the user: it is reported as
  missing and offered as a re-addition, never restored silently.
- Setup runs twice with no framework change and no user edits: the second run reports that
  there is nothing to do and writes nothing.
- The target folder is already under version control: it is left as it is and no
  initialization is attempted.
- The user declines version control: setup aborts before approval, creates no vault files, and
  states that version history is mandatory for a governed vault.
- The target folder is not writable: detected before approval, so nothing is written and the
  folder is left as it was found.
- Writing fails partway after approval: setup states exactly what was and was not written, and
  no manifest is left claiming a complete installation.
- A pruned taxonomy is later offered an update that would reintroduce types: pruning is a user
  customization, so the file is never overwritten automatically.
- A vault's content language is not English while identifiers remain English: the audit must
  not treat non-English content as a finding.
- The same source is captured twice, or an already-ingested source is ingested again: out of
  scope here and recorded in the deferred backlog.

## Requirements *(mandatory)*

### Functional Requirements

**Distribution and packaging**

- **FR-001**: The vault templates MUST be delivered by the published install command, so a
  user who installs the skills has everything needed to create a vault without cloning the
  repository.
- **FR-002**: The vault templates MUST have exactly one location in the repository, so no
  second copy can drift from it.
- **FR-003**: The setup capability MUST be fully functional when installed on its own, without
  requiring any other skill of the set to be present.
- **FR-003a**: The published installation path for the setup skill MUST be exercised in an
  automated packaging test that installs the distributed artifact, not a copied source directory,
  and completes a bootstrap without sibling skills.
- **FR-004**: Where logic is necessarily duplicated across skills to satisfy FR-003, an
  automated check MUST fail when the copies differ.

**Setup: creation**

- **FR-005**: Setup MUST create the vault's immutable-source areas, the wiki bundle with a
  seeded index and operation log, the outputs area, the governance files, the agent
  instruction files for every supported agent, and a gitignore.
- **FR-006**: Setup MUST initialize version control when the target is not already under
  version control, MUST NOT create a commit, and MUST abort before approval with zero writes if
  the user declines initialization.
- **FR-007**: The initial creation questionnaire MUST ask for the vault name, the content
  language, the default sensitivity, the authorized AI providers, and whether to prune the
  starting taxonomy, and MUST NOT ask anything else. Approval prompts required elsewhere —
  the write plan in FR-009, the adoption confirmation in FR-016, and the per-file choice in
  FR-019 — are separate from this questionnaire and unaffected by its limit.
- **FR-008**: The answers to FR-007 MUST be materialized as governance the other skills can
  read, including the sensitivity and provider policy that existing skill instructions already
  refer to but which does not exist today.
- **FR-008a**: The instructions of every skill that must honor that policy MUST name the file
  and the keys they read. A governance file no skill is told to consult would reproduce the
  dangling-reference defect in the opposite direction.
- **FR-009**: Setup MUST present the complete set of intended writes for approval and MUST NOT
  write anything before approval is given.
- **FR-010**: Every decision that stops setup before approval — a declined plan, a failed
  validation, an unreadable manifest — MUST leave the target folder byte-identical to how it
  was found.
- **FR-010a**: If writing fails after approval has been given, setup MUST report exactly which
  files were written and which were not, and MUST NOT leave an install manifest that claims a
  complete installation. Whether writes are staged and moved atomically or unwound on failure
  is a design question for planning; the guarantee this specification makes is that the
  resulting state is never silently misreported.

**Setup: detection**

- **FR-011**: Setup MUST record an install manifest holding the framework version and a
  content fingerprint for every file it writes.
- **FR-012**: Setup MUST use the presence of the install manifest to distinguish a framework
  vault from any other folder.
- **FR-013**: Content unrelated to the framework — including existing version control data,
  editor configuration, and a pre-existing gitignore — MUST be preserved without prompting.
- **FR-014**: When framework folders exist, setup MUST validate them before proposing any
  write, including manifest-free folders considered for adoption.
- **FR-015**: When a manifest is present and validation fails, setup MUST write nothing,
  report the findings, and direct the user to the audit skill; it MUST NOT attempt repair.
- **FR-016**: When no manifest is present, setup MUST treat the folder as adoption and propose
  an additive merge listing what will be created and what will be left untouched.

**Setup: merge and update**

- **FR-017**: A merge MUST only add what is missing; it MUST NOT delete or overwrite existing
  content.
- **FR-018**: When a file's current content matches its recorded fingerprint and the template
  has changed, setup MUST offer to update it to the current template version.
- **FR-019**: When a file's current content does not match its recorded fingerprint, setup
  MUST NOT overwrite it; it MUST present the difference and let the user choose to keep the
  file, apply the new version, or write the new version alongside. Each conflict MUST accept an
  independent choice that affects only that file.
- **FR-020**: After an approved update, the manifest MUST be refreshed to reflect what is now
  on disk.
- **FR-021**: Setup MUST report the installed framework version, the available framework
  version, and the per-file consequence before any update is applied.

**Audit**

- **FR-022**: The audit MUST detect every finding that is decidable without interpreting
  meaning: orphan concepts, index omissions, relationship labels outside the governed
  vocabulary, metadata source references pointing at files that do not exist, and values
  outside the allowed sets for origin and sensitivity — in addition to the structural checks
  already performed.
- **FR-023**: The audit MUST correctly read every metadata shape the framework itself
  prescribes, including nested blocks, inline and block lists, quoted values, and comments.
- **FR-024**: The audit MUST apply its reserved-name exemptions only to the bundle's own index
  and operation log, not to same-named files elsewhere in the bundle.
- **FR-025**: The published audit policy MUST state, for every rule it lists, whether the rule
  is detected automatically or requires the agent's judgment.
- **FR-026**: Findings MUST continue to be grouped by severity and to name the exact file, and
  MUST NOT be fixed without explicit approval.

**Evidence and gates**

- **FR-027**: The repository MUST hold a valid reference vault — setup's governance populated
  with synthetic knowledge pages — and an invalid reference vault containing at least one
  instance of every automatically detected finding. Each reference vault MUST declare the exact
  findings it is expected to produce, including warnings; "expected to be clean" means matching
  that declaration, not producing no output. This is distinct from FR-028, which checks the
  output of setup itself, and which produces no knowledge pages at all.
- **FR-028**: An automated test MUST run setup into a temporary location and require that its
  output passes the audit, so the two can never diverge unnoticed.
- **FR-029**: Automated checks MUST run on every proposed change and MUST enforce: the full
  test suite; exact declared findings for both reference vaults; validation of generated setup
  output; the identity required by FR-004; the structural metadata rules in Constitution
  Principle VII; and complete published skill listings in `README.md` and `skills.sh.json`.
- **FR-029a**: Every change to a framework skill MUST record the result of exercising its
  affected behavior against a synthetic fixture and, when behavior changes, the review of every
  affected behavior-bearing surface required by Constitution Principle VII.

**Repository governance**

- **FR-030**: The framework's own documentation and governance MUST be in English — method
  documentation, architecture decisions, specifications, the constitution, the README, skill
  instructions, the backlog, and commit messages; existing Portuguese artifacts MUST be
  migrated. This does NOT extend to the human-readable content of the vault template bundle or
  the reference vaults, which follow the vault language rule: identifiers in English, content
  in the language the vault declares.
- **FR-031**: The language rule MUST be declared in the repository's own agent instruction
  files for each supported agent, because that is the source consulted by tooling that
  generates commit messages.
- **FR-032**: The constitution MUST be amended to version 1.1.0 to reflect the English language
  policy, the new template location, behavior-bearing surfaces, structural metadata, and
  automated versus review gates. Its change report, version line, planning template, specification
  template, task template, repository agent instructions, and amendment ADR MUST be updated in
  the same change set.
- **FR-033**: The addition of a skill MUST be accompanied by a numbered architecture decision
  record, as the constitution requires.
- **FR-034**: The published skill list and the packaged skill grouping MUST include the new
  skill.
- **FR-035**: Findings deliberately excluded from this release MUST be recorded in the
  repository, each with its evidence and the condition under which it is considered done.

### Key Entities

- **Vault**: A user-owned, private, version-controlled folder holding immutable sources, the
  governed wiki bundle, and directed outputs. It is never part of the framework repository.
- **Install manifest**: The record setup leaves inside a vault stating which framework version
  produced it and a fingerprint of every file it wrote. It is the sole means of distinguishing
  a framework vault from an arbitrary folder, and an untouched file from a customized one.
- **Vault template bundle**: The set of starting files setup writes into a vault — governance,
  agent instructions, seeded index and operation log. Versioned with the framework.
- **Governance policy**: The vault-local declaration of content language, default sensitivity,
  and authorized AI providers. Referenced by existing skill instructions today but absent from
  the product.
- **Reference vault**: A synthetic vault kept in the framework repository as test evidence. One
  is valid and mirrors what setup produces; one is invalid and carries a specimen of every
  automatically detected finding.
- **Audit finding**: A single reported problem carrying a severity, the exact file, and a
  suggested fix, plus whether it was determined mechanically or by judgment.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A person who has never used the framework goes from installing the skills to a
  validated, version-controlled vault in a single guided session, creating zero files by hand.
- **SC-002**: Across any update, 100% of files a user has edited are preserved; the number of
  user edits lost to an update is zero.
- **SC-003**: Every setup run that stops before approval leaves the target folder
  byte-identical to how it was found; every run that fails after approval reports its exact
  partial state, and none leaves a manifest claiming an installation that did not complete.
- **SC-004**: A folder that already contains unrelated material can be adopted with 100% of
  its pre-existing files unchanged.
- **SC-005**: 100% of the rules published in the audit policy are labeled automatic or
  judgment-based, and every automatic rule has a reference case that fails without it.
- **SC-006**: Deliberately violating each constitutional automated gate causes a failing check;
  every required synthetic-fixture exercise and behavioral-surface review leaves traceable
  evidence in the change record.
- **SC-007**: The setup capability installed through the published single-skill path completes a
  full bootstrap with zero missing-dependency errors.
- **SC-008**: Zero framework documentation or governance artifacts remain in a language other
  than English, measured over the scope FR-030 defines.
- **SC-009**: Every finding raised in the design review is either delivered in this release or
  recorded in the repository with evidence and a completion criterion; none is lost.
- **SC-010**: Validation of a 1,000-page vault completes in under five seconds, and a fresh
  approved setup completes in under two seconds, excluding user interaction.

## Assumptions

- The user creates the vault folder themselves and runs setup from inside it; setup does not
  choose or create the parent location.
- Vault content may be written in any language the user chooses, while identifiers, field
  names, and paths remain English. This is unchanged from current governance and is distinct
  from FR-030, which governs the framework repository only.
- Only the two agent surfaces the framework supports today need instruction files; adding a
  third agent later is an additive change.
- The framework repository is public and its reference vaults are synthetic; no real vault
  content is ever committed to it.
- The existing architecture decisions and method document remain accurate in substance — the
  migration required by FR-030 is a translation, not a rewrite.
- The starting taxonomy shipped today is a reasonable default; pruning is offered because
  unused types create noise, not because the default is wrong.
- The user is the sole maintainer; nothing here assumes review by a second person.

### Decided Constraints

Settled in the design review that preceded this specification, recorded so planning does not
reopen them. These are decisions, not requirements.

- The vault templates move into the setup skill's own asset bundle, becoming the single source
  (FR-001, FR-002).
- The install manifest uses SHA-256 content hashes and lives at the vault root, outside the
  validated `wiki/` bundle.
- The audit stays dependency-free and runs on a stock Python 3 interpreter; its frontmatter
  parser is hardened by hand rather than replaced with a third-party library, and every
  prescribed shape is covered by a test.
- The canonical audit script stays in the audit skill; the setup skill carries a byte-identical
  vendored copy, guarded by the identity check in FR-004.
- Automated checks run on GitHub Actions; the test suite is pytest.
- Contradiction detection and staleness heuristics stay judgment-based and are out of scope,
  per FR-025.
- Specifications, like all other repository artifacts, are written in English.

## Out of Scope

Deliberately excluded from this release and recorded in the repository's backlog under FR-035:

- A skill owning the outputs leg of the architecture; today no skill writes there.
- Fingerprint-based verification that immutable sources have not been altered — the
  framework's first invariant is currently unverifiable, and the manifest introduced here is
  the groundwork for it.
- Idempotency of capture and ingestion: no marker records that a source has already been
  ingested, and re-capturing the same document is undefined.
- A specified format for the wiki's operation log, which three skills write to and none
  defines.
- Index maintenance at scale, where the manually curated index is the retrieval entry point
  and will drift.
- Automated semantic comparison of behavior-bearing agent instructions; their consistency is a
  mandatory recorded review gate in this release.
- Documentation linting for the framework repository itself, which would have caught the
  dangling policy reference this release fixes by hand.
- Cross-skill invocation: one skill's instructions tell the agent to run another skill, which
  is not a real mechanism in either supported agent.
