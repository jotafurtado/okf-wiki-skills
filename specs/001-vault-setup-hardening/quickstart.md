# Quickstart: validating this feature

Runnable scenarios that prove the feature works end to end. Each maps to a user story and states
what to observe. Contracts are in [contracts/](contracts/); the state model is in
[data-model.md](data-model.md).

## Prerequisites

- Python 3.9 or newer (`python3 --version`)
- `pytest` (`python3 -m pip install pytest`) — development only
- Git 2.28 or newer for the `-b main` path; older Git exercises the fallback in R11
- Node.js and the Skills CLI runner for the installed-package scenario

The setup and validation paths have no runtime network dependency. The installer scenario uses a
local staged source; obtaining the CLI runner is a development/CI concern.

## The full suite

```bash
python3 -m pytest -q
```

Expected: all tests pass. This is what CI runs, and it covers every scenario below plus the
repository invariants.

Observed for this change: `30 passed, 1 skipped, 3 warnings` in approximately one second. The
one skipped test is the installer integration when its explicit environment flag is absent.

To exercise the real local-source installer integration (CI enables this automatically):

```bash
RUN_SKILLS_INSTALL_TEST=1 python3 -m pytest tests/test_published_install.py -q
```

---

## Scenario 1 — Fresh vault (US1)

```bash
mkdir /tmp/vault-demo && cd /tmp/vault-demo
python3 <repo>/skills/okf-wiki-setup/scripts/okf_setup.py plan \
    --vault . --answers <repo>/tests/data/answers-default.json --format text
```

Expect mode `init` and a list of files to create, with nothing written yet — confirm with
`ls -A`, which should still be empty.

```bash
python3 <repo>/skills/okf-wiki-setup/scripts/okf_setup.py plan \
    --vault . --answers <repo>/tests/data/answers-default.json --format json > /tmp/plan.json
python3 <repo>/skills/okf-wiki-setup/scripts/okf_setup.py apply \
    --vault . --plan /tmp/plan.json --initialize-git
python3 <repo>/skills/okf-wiki-lint/scripts/validate_governance.py ./wiki
```

Expect: the full vault exists, `.okf-framework.yml` lists every written file with a digest,
`git status` works and shows no commit, and the validator reports zero errors and zero warnings.

**Proves**: FR-005, FR-006, FR-009, FR-011, SC-001, SC-005.

---

## Scenario 2 — Declining writes nothing (US1)

Run `plan` in an empty directory and do not run `apply`. Expect `ls -A` to show nothing.

When the skill asks to initialize Git, decline before approving the plan. Expect the same result:
the script is not invoked in write mode and no staging directory, manifest, or `.git` exists.

**Proves**: FR-006, FR-009, FR-010, SC-003.

---

## Scenario 3 — Adoption (US2)

```bash
mkdir -p /tmp/vault-adopt/sources && cd /tmp/vault-adopt
printf 'existing\n' > sources/notes.md
git init -q .
python3 <repo>/skills/okf-wiki-setup/scripts/okf_setup.py plan --vault . --answers ... --format text
```

Expect mode `adopt`, `sources/notes.md` listed under `untouched`, and `.git` never mentioned.
After `apply`, compare the digest of `sources/notes.md` before and after — it must be identical.
Repeat with a malformed governance file: `plan` must abort before it can show an adoption plan.

**Proves**: FR-013, FR-016, FR-017, SC-004.

---

## Scenario 4 — Update preserves customization (US3)

From the Scenario 1 vault:

```bash
printf '\nMy own note.\n' >> wiki/governance/policy.md    # first conflict
printf '\nMy second note.\n' >> wiki/governance/link-policy.md # second conflict
# change a template in the repository, then:
python3 .../okf_setup.py plan --vault . --format text
```

Expect both edited files in `conflicts`, each with a unified diff, and an untouched file in
`updates`. Run `apply --conflict wiki/governance/policy.md=keep --conflict
wiki/governance/link-policy.md=alongside`; expect the first file byte-identical, the second
alongside file present, and the untouched file updated with a refreshed digest in the manifest.
Omit either conflict flag and expect exit `2` with zero writes.

**Proves**: FR-018, FR-019, FR-020, FR-021, SC-002.

---

## Scenario 5 — Broken vault aborts (US3)

Delete `wiki/governance/taxonomy.md` from a vault that has a manifest, then run `plan`.

Expect mode `abort`, exit code `1`, an `abort_reason` naming the validation failure, a pointer to
the lint skill, and no repair attempted. `ls` confirms nothing changed.

**Proves**: FR-014, FR-015.

---

## Scenario 6 — Nothing to do (US3)

Run `plan` twice in a row against an unmodified current vault. The second run yields mode `noop`
and zero writes.

**Proves**: SC-003, and that setup is safe to re-run.

---

## Scenario 7 — Every automatic rule fires (US4)

```bash
python3 skills/okf-wiki-lint/scripts/validate_governance.py fixtures/invalid-vault/wiki --format json
```

Expect one finding per automatic rule listed in [contracts/validator-cli.md](contracts/validator-cli.md),
each naming a file and a suggestion, and exit code `1`.

```bash
python3 skills/okf-wiki-lint/scripts/validate_governance.py fixtures/synthetic-vault/wiki
```

Expect zero errors and exit code `0`, plus exactly the warnings the fixture declares in its
expected-findings file — today that is one `orphan-concept` on
`synthesis/traceability-comparison.md`, which nothing links to except the index. That warning is
correct and representative: a synthesis leaf genuinely has no inbound reference. The test asserts
the declared set, not an empty set, so a fixture is never silently doctored to keep the linter
quiet.

**Proves**: FR-022, FR-023, FR-026, FR-027, SC-005.

---

## Scenario 8 — Setup output and the audit cannot drift (US4)

```bash
python3 -m pytest tests/test_setup_output_validates.py -q
```

Runs setup into a temporary directory and validates the result. Expect a pass.

**Proves**: FR-028.

---

## Scenario 9 — The gates actually fail (US5)

Each of these must produce a failing check. Run them in a scratch branch and revert.

| Break | Command | Expected |
|---|---|---|
| Diverge the vendored validator | append a blank line to the copy in `okf-wiki-setup` | `tests/test_repo_invariants.py` fails, naming both paths |
| Ship a skill without its Codex surface | delete an `agents/openai.yaml` | parity test fails |
| Remove a published listing | remove the setup skill from README or `skills.sh.json` | repository invariant fails, naming the missing listing |
| Break a reference vault expectation | change an expected finding | `tests/test_validator_rules.py` fails |
| Break a failure report | remove the file or suggestion from a known invalid finding | `tests/test_quality_gates.py` fails |

**Proves**: FR-004, FR-029, SC-006.

---

## Scenario 10 — Installed single-skill package (US1)

Stage the distributable repository layout, create an empty project, then install only the setup
skill using the supported installer path:

```bash
cd <empty-project>
npx skills add <staged-package> --skill okf-wiki-setup --copy --yes
python3 .agents/skills/okf-wiki-setup/scripts/okf_setup.py plan \
  --vault /tmp/installed-vault --answers <answers.json> --format json
```

Expect success: the installed tree includes `assets/vault/` and the vendored validator; setup and
validation resolve solely from the installed copy. The automated test must fail if the installed
skill references a sibling skill or a repository-root template.

Observed: `1 passed in 1.13s` with `RUN_SKILLS_INSTALL_TEST=1` outside the sandbox.

**Proves**: FR-001, FR-003, SC-007.

---

## Scenario 11 — Language policy (US5)

The verification is the enumerated file list in R14 — `docs/method.md`, ADRs `0001` through
`0004`, `.specify/memory/constitution.md`, and the three Spec Kit templates — each read and
confirmed English, plus root `CLAUDE.md` and `AGENTS.md` present and declaring the rule. Vault
templates and reference vaults are deliberately excluded; their content follows the vault
language rule.

```bash
grep -rlE '[áàâãéêíóôõúç]' docs/ .specify/memory/ README.md
```

This grep is a smoke test only. It passes on partially translated prose, so it catches an
untouched file but never proves a translated one; it does not substitute for reading the
enumerated list.

**Proves**: FR-030, SC-008.
