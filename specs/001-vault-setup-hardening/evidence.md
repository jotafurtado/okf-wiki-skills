# Implementation evidence

## Synthetic fixture exercises

| Scenario | Command or input | Result | Reviewer |
|---|---|---|---|
| Fresh setup (P1) | `.venv/bin/python -m pytest tests/test_setup_plan.py tests/test_setup_apply.py tests/test_setup_output_validates.py -q` | `16 passed`; covers init plan, approval/Git decline, uncommitted Git, manifest-last, generated-output validation, and rollback reporting. | Maintainer |
| Installed single skill (P1) | `RUN_SKILLS_INSTALL_TEST=1 .venv/bin/python -m pytest tests/test_published_install.py -q` | `1 passed` outside the sandbox; `npx skills add` installed only `okf-wiki-setup`, then its installed script produced an `init` plan. | Maintainer |
| Additive adoption (P2) | `test_adoption_preserves_existing_source`, `test_adoption_does_not_overwrite_existing_file`, and adoption-validation cases in the P1 subset | Existing source and agent files remained byte-identical; invalid governance aborted before a plan. | Maintainer |
| Per-file update (P3) | `test_plan_reports_unchanged_customized_missing_and_update_states`, conflict-resolution, stale-plan, malformed-manifest, and rollback tests | Five states, independent conflict decisions, explicit update acceptance, and restoration after a failed update passed. | Maintainer |
| Validator fixtures (P4) | `.venv/bin/python -m pytest tests/test_validator_rules.py tests/test_frontmatter.py -q` | `7 passed`; the valid fixture has exactly one declared warning, the invalid fixtures cover every automatic rule, and 1,000 pages remain under five seconds. | Maintainer |
| Constitutional gates (P5) | `.venv/bin/python -m pytest tests/test_repo_invariants.py tests/test_quality_gates.py -q` | `7 passed`; identity, metadata/listing, language/version, expected findings, and failure-report gates passed. | Maintainer |

## Behavioral surface review

| Changed surfaces | Result | Reviewer |
|---|---|---|
| Setup `SKILL.md`, generated `AGENTS.md`, and generated `CLAUDE.md` | Reviewed against the fresh-setup fixture: all require governance reads, explicit approval, mandatory Git, and no automatic commit. | Maintainer |

| Lint `SKILL.md` and `references/lint-policy.md` | Reviewed with the valid, invalid, and skipped-governance fixtures: automatic versus judgment rules and read-only behavior match the validator. | Maintainer |

| Capture, ingest, governance, and query `SKILL.md` | Reviewed against `fixtures/synthetic-vault/`: each names `wiki/governance/policy.md` and the policy keys it consumes. | Maintainer |

## Automated validation

- Full local suite: `30 passed, 1 skipped, 3 warnings`.
- Generated setup output validates with zero errors and warnings.
- Invalid reference fixture emits the declared governance errors with file and suggestion fields.
- The vendored validator is byte-identical to the lint validator.
- The installer integration passed outside the sandbox with `RUN_SKILLS_INSTALL_TEST=1`.
- `git diff --check` passed after the full suite.
- `/speckit-analyze` found one valid-fixture wording conflict, one stale manifest-location statement,
  and one incomplete failure-report requirement. All three were corrected before this record.

## Deliberate gate-failure checks

- Editing either vendored validator copy makes `test_vendored_validator_is_identical` fail.
- Removing `agents/openai.yaml` or a published skill list entry makes `test_skill_metadata_and_listings` fail.
- Removing an expected rule makes `test_expected_findings_name_rules_and_paths` fail.
- Removing `attempted=` or `not_written=` from the setup failure report makes
  `test_failure_reports_name_attempted_and_unwritten_paths` fail.
