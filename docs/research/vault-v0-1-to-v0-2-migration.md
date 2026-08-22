# Migrating an existing OKF Wiki vault to v0.2

**Date:** 2026-08-17  
**Status:** Current-state analysis; not an implemented migration procedure

## Conclusion

Updating the installed skills does not update an existing vault. The current
`okf-wiki-setup` package can adopt a compatible vault and update
framework-managed templates, but it does not perform a complete migration of
v0.1 concepts, provenance, capture records, or processing state to v0.2.

A production v0.1 vault therefore has no supported one-command migration today.
The safe long-term solution is a deterministic, approval-gated migration helper.
Until that exists, migration requires a disposable copy or Git branch, an
explicit file-by-file plan, mechanical validation, qualitative review, and a
human-created commit.

## Evidence from the current implementation

### Setup updates framework files, not knowledge content

The setup skill explicitly owns initialization, adoption, and framework template
updates. It requires a plan, explicit write approval, decisions for every
conflict, and Git initialization consent when needed. It never creates a commit.
See [`okf-wiki-setup/SKILL.md`](../../skills/okf-wiki-setup/SKILL.md).

In `build_plan()` and `apply()` in
[`okf_setup.py`](../../skills/okf-wiki-setup/scripts/okf_setup.py):

- a vault without `.okf-framework.yml` is handled as an initialization or
  additive adoption;
- adoption creates only missing framework assets and leaves existing files
  untouched;
- a vault with a manifest is updated by comparing the installed template hash,
  the current file hash, and the newly rendered template hash;
- unchanged framework files can be updated after explicit acceptance;
- customized files become conflicts requiring `keep`, `apply`, or `alongside`;
- `alongside` writes the new template as `<path>.new.md`;
- writes are staged, applied with atomic replacement, and rolled back on failure;
- no branch or Git commit is created automatically.

The managed asset renderer covers the files distributed under
[`assets/vault`](../../skills/okf-wiki-setup/assets/vault/). It does not scan and
rewrite arbitrary concepts under `wiki/`, reconstruct source provenance, or
infer processing relationships.

### A v0.1 vault may be rejected before setup can update it

`validate_adoption()` runs the current governance validator when an existing
`wiki/` directory is present. `build_plan()` returns `mode: abort` when that
validation has blocking errors. This happens before setup proposes framework
writes.

Consequently, a v0.1 vault with blocking v0.2 structural failures may not reach
the normal adoption or update path. A common example is a bundle root that does
not declare:

```yaml
---
okf_version: "0.2"
---
```

The setup skill deliberately does not repair an invalid vault automatically; it
directs the operator to lint and review it first. See
[`okf-wiki-setup/SKILL.md`](../../skills/okf-wiki-setup/SKILL.md) and
`validate_adoption()` in
[`okf_setup.py`](../../skills/okf-wiki-setup/scripts/okf_setup.py).

### The validator identifies legacy content but is not a migrator

The current lint policy and validator detect v0.1 constructs, including:

- `legacy-timestamp` for the superseded `timestamp` field;
- `legacy-citations` for a body `# Citations` section;
- `sources-missing` when a knowledge concept lacks structured provenance;
- malformed `generated`, `verified`, `status`, or `stale_after` values;
- missing or invalid bundle version declarations;
- taxonomy, profile, link, index, lifecycle, and provenance problems.

These findings are described in
[`lint-policy.md`](../../skills/okf-wiki-lint/references/lint-policy.md) and
implemented by
[`validate_governance.py`](../../skills/okf-wiki-lint/scripts/validate_governance.py).
The validator reports problems; it does not transform pages or resolve ambiguous
provenance.

## Two distinct upgrade operations

### 1. Framework template update

This operation updates framework-owned files such as:

- `AGENTS.md` and `CLAUDE.md`;
- `.gitignore`;
- `wiki/governance/policy.md`;
- `wiki/governance/link-policy.md`;
- `wiki/governance/taxonomy.md`;
- profiles under `wiki/governance/profiles/`;
- reserved files distributed by setup.

It is supported when the vault is structurally acceptable to the current
validator. The setup plan shows creates, automatic update candidates,
customized paths, and conflicts before writing anything.

### 2. Knowledge and operational-state migration

This operation changes existing concepts and reconstructs enough provenance and
state for the v0.2 capture, ingest, re-ingest, query, and lint workflows. It is
not currently implemented as a setup command.

Conflating these operations is unsafe: accepting every new framework template
does not convert existing concepts, and rewriting concepts does not establish
capture or re-ingestion state automatically.

## Required v0.1 to v0.2 transformations

### Bundle and governance

A migration needs to:

1. Declare `okf_version: "0.2"` in the bundle-root `wiki/index.md`.
2. Preserve reserved-file rules for `index.md` and `log.md`.
3. Update the local taxonomy and include `Attested Computation` where the
   framework-required taxonomy floor applies.
4. Update policy, relationship vocabulary, and profiles without weakening local
   sensitivity or provider restrictions.
5. Preserve the vault's configured content language.
6. Keep `wiki/log.md` in newest-first dated sections.

The current v0.2 method and architectural decision are recorded in
[`docs/method.md`](../method.md) and
[`ADR 0001`](../adr/0001-okf-v0-2-and-agent-skills-compliance.md).

### Concept frontmatter and attribution

For each non-reserved concept, migration must review:

- the required `type` and its presence in the local taxonomy;
- any legacy `timestamp`, which is superseded by `generated.at`;
- any legacy `# Citations` section, which is superseded by structured `sources`;
- material claims that need per-claim Markdown footnotes whose labels match
  stable `sources[].id` values;
- optional `verified`, `status`, and `stale_after` fields when evidence supports
  them;
- valid actor identities for `generated.by` and `verified[].by`;
- local `origin` and `sensitivity` policy;
- index membership, relationships, profiles, and inbound links.

Migration must not invent authorship, verification, source identity, confidence,
or freshness. Missing optional metadata means unknown, not false. A concept
whose provenance cannot be established should remain visibly unverified rather
than receiving fabricated trust signals.

### Human-authored material

Every `# Human Notes` section must be preserved verbatim. A migration may move
machine-generated attribution definitions outside that section when needed, but
it must not rewrite or normalize the human text.

### Captured source identity

The current capture workflow uses a SHA-256 content hash as stable identity. A
canonical URL is recorded as provenance for web captures, but URL equality is
not source identity. See the capture workflow in
[`capture_source.py`](../../skills/okf-wiki-capture/scripts/capture_source.py)
and the current method in [`docs/method.md`](../method.md).

An older vault may contain source files without corresponding entries in
`sources/manifest.json`. Backfilling those records requires hashing the exact
captured bytes and retaining only provenance that can be demonstrated. It must
not silently duplicate, rename, or replace immutable originals.

### Ingest and synthesis state

The v0.2 helpers use operational state to constrain later writes:

- `wiki/ingest-state.json` associates a captured source identity with its
  compiled wiki pages;
- `wiki/synthesis-state.json` tracks persisted synthesis pages.

A v0.1 vault may have concepts without these associations. Guessing them would
make re-ingestion unsafe. State should be backfilled only when existing
provenance proves the relationship. Otherwise, the migration must flag the page
for human mapping or leave it outside deterministic re-ingestion until its
source is established.

## Safe manual sequence with the current tooling

This sequence is possible but remains operator-managed and should be performed
on a disposable copy or branch, not directly on the only production vault.

1. **Create a recoverable baseline.** Ensure the vault is a Git repository,
   review its status, commit the current state, and create a migration branch or
   full filesystem copy.
2. **Run the current lint read-only.** Save the automatic findings and separately
   review citation precision, contradictions, topic extraction, and takeaway
   fidelity.
3. **Classify every finding.** Separate blocking v0.2 structure, legacy metadata,
   missing provenance, framework template drift, broken links, and qualitative
   questions.
4. **Prepare a complete migration proposal.** Include exact before/after content
   for every affected file. Mark uncertain provenance or actor identity as a
   human decision rather than choosing a value automatically.
5. **Migrate blocking bundle structure and governance.** Establish the v0.2 root
   declaration and minimally valid governance without overwriting local policy.
6. **Migrate concepts.** Replace legacy constructs, add structured attribution
   where evidence exists, preserve Human Notes, and keep contradictions visible.
7. **Backfill source and processing state conservatively.** Hash existing source
   bytes, preserve immutable originals, and create source-to-page mappings only
   when supported by recorded evidence.
8. **Run `okf-wiki-setup plan`.** Once the vault passes blocking structural
   validation, use setup to propose missing or updated framework templates.
9. **Resolve setup decisions path by path.** Use `keep` for the current file,
   `apply` for the new template, or `alongside` to write a reviewable
   `<path>.new.md`. Accept non-conflicting template updates explicitly.
10. **Apply only the approved plan.** Recompute the plan if any vault file changed
    since planning; the state fingerprint intentionally rejects stale plans.
11. **Run lint again.** Require zero automatic errors, review remaining warnings,
    and perform the four judgment checks.
12. **Review the complete Git diff and commit manually.** Setup and other helpers
    must not create the commit.

This is a safety outline, not a claim that the current skills automate the
sequence end to end.

## Risks of manual migration

- Assigning a source to the wrong concept can make later re-ingestion overwrite
  unrelated knowledge.
- Converting a page-wide citation list into claim-level attribution requires
  judgment; a text replacement cannot determine which source supports which
  sentence.
- Inventing `verified` actors or dates falsely upgrades trust.
- Applying a governance template wholesale can weaken a vault's existing
  sensitivity or provider restrictions.
- Writing operational state before every associated page is known can fragment
  concepts or make legitimate updates fail closed.
- Editing Human Notes while restructuring footnotes violates the preservation
  invariant.
- Running setup before blocking v0.2 validation errors are addressed can produce
  an abort rather than an upgrade plan.

## Recommended implementation

Add a deterministic migration surface to `okf-wiki-setup`, separate from normal
setup planning:

```text
okf_setup.py migrate-plan \
  --vault <path> \
  --from 0.1 \
  --to 0.2 \
  --format json

okf_setup.py migrate-apply \
  --vault <path> \
  --plan <migration-plan.json>
```

### `migrate-plan` contract

The planning command should:

- require Git and identify the current bundle version;
- fingerprint the complete vault state;
- run the validator and preserve its original findings;
- classify deterministic transformations separately from human decisions;
- propose exact content changes without writing;
- identify legacy timestamps and citations;
- propose source IDs and footnote joins only when unambiguous;
- report missing capture manifests and processing-state mappings;
- preserve Human Notes byte-for-byte;
- distinguish framework template updates from knowledge migration;
- include a rollback inventory and post-migration validation expectations.

### `migrate-apply` contract

The apply command should:

- reject stale or incomplete plans;
- require explicit approval for every transformation and ambiguity;
- stage the complete candidate vault;
- reject symlink escapes and unmanaged overwrites;
- run the v0.2 validator against the staged candidate;
- write atomically with a durable recovery journal;
- restore every modified file on failure;
- update index, log, manifests, and state as one transaction;
- never create a Git commit;
- return a machine-readable result suitable for mandatory review.

### Test seams

The migration feature should be proven against:

1. a minimal valid v0.1 fixture;
2. legacy timestamps and body citations;
3. missing and ambiguous provenance;
4. customized governance conflicts;
5. exact Human Notes preservation;
6. source-manifest and ingest-state backfill;
7. stale-plan rejection;
8. symlink confinement;
9. mid-write failure and complete rollback;
10. idempotence when the migrated vault is planned again;
11. final v0.2 validator conformance;
12. a disposable copy of a real vault before production use.

## Decision

Do not present `okf-wiki-setup plan/apply` as a complete v0.1-to-v0.2 migration.
It is currently a safe framework template manager around already acceptable
vault structure. Implement and validate the dedicated migration workflow before
recommending an in-place production-vault upgrade.
