# Lint policy

This policy defines the severity and detection model for the OKF Wiki. Deterministic rules are verified automatically by `scripts/validate_governance.py`; qualitative checks require agent or human judgment.

## Automatic errors

- `frontmatter-missing`: A non-reserved wiki Markdown file has no YAML frontmatter.
- `frontmatter-unsupported`: YAML frontmatter contains unsupported constructs (e.g. block scalars, aliases).
- `type-missing`: A wiki concept file does not declare `type`.
- `type-not-allowed`: A declared `type` is absent from the local taxonomy (`governance/taxonomy.md`).
- `profile-missing`: A declared `profile` does not exist under `governance/profiles/`.
- `link-broken`: A local Markdown link points to a non-existent file.
- `source-ref-broken`: A referenced source in `sources` points to a non-existent local file.
- `okf-version-missing`: The bundle-root `index.md` exists but has no `okf_version`.
- `okf-version-invalid`: The bundle-root `index.md` does not declare `okf_version: "0.2"`.
- `reserved-frontmatter-invalid`: A reserved `index.md` or `log.md` file has frontmatter outside the OKF v0.2 reserved-file shape.
- `log-date-invalid`: A `log.md` heading is not an ISO `YYYY-MM-DD` date.
- `log-order-invalid`: A `log.md` file is not ordered newest-first.
- `sources-invalid`: The `sources` frontmatter field is not a list or contains entries missing stable `id` or required `resource`.
- `origin-not-allowed`: A declared `origin` is not in `allowed_origins` (`governance/policy.md`).
- `sensitivity-not-allowed`: A declared `sensitivity` is not in `sensitivity_levels` (`governance/policy.md`).
- `relation-not-allowed`: A relation in `# Relations` is not in `allowed_relations` (`governance/link-policy.md`).
- `generated-invalid`: The `generated` metadata is malformed or missing required `by` or `at` timestamp.
- `verified-invalid`: The `verified` metadata is malformed or missing required `by` or `at`.
- `status-invalid`: The `status` field is not one of `draft`, `stable`, or `deprecated`.
- `stale-after-invalid`: The `stale_after` field is not formatted as `YYYY-MM-DD`.

## Automatic warnings

- `sources-missing`: A knowledge concept (non-Source, non-Governance) has no frontmatter `sources`.
- `orphan-concept`: A concept has no inbound relationship links from any other page in the wiki.
- `index-gap`: A concept is not linked from `wiki/index.md`.
- `stale-knowledge`: A concept has reached or passed its declared `stale_after` date.
- `legacy-timestamp`: A concept still uses the superseded OKF v0.1 `timestamp` field.
- `legacy-citations`: A concept still uses the superseded OKF v0.1 `# Citations` body section.

## Automatic information

- `rule-skipped`: A governance policy key (`allowed_origins`, `sensitivity_levels`, `allowed_relations`) is absent from policy files, skipping that check.

## Judgment required

The following checks cannot be determined mechanically and require agent or human review. Findings for these checks must use `detection: judgment-required`; never present them as automatic:
- **Citation precision**: Whether a citation locator is sufficiently specific to support a particular claim.
- **Contradiction marking**: Whether conflicting claims from multiple sources have been properly highlighted or need explicit conflict markers.
- **Topic extraction**: Whether a recurring entity or theme across sources warrants a new dedicated concept page.
- **Takeaway fidelity**: Whether takeaways extracted during ingestion accurately reflect the source.
