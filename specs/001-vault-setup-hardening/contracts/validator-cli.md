# Contract: `validate_governance.py`

Canonical at `skills/okf-wiki-lint/scripts/validate_governance.py`; a byte-identical copy ships in
`skills/okf-wiki-setup/scripts/`. Standard library only, Python 3.9+.

## Invocation

```bash
python3 validate_governance.py <vault>/wiki [--format text|json]
```

The positional argument stays the bundle directory, unchanged from today, so existing skill
instructions keep working.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | No errors. Warnings and information may still be present |
| `1` | At least one error |
| `2` | Usage error, or the bundle has no readable `governance/taxonomy.md` |

## Rules

Each rule has a stable identifier and a fixed severity. `detection` is `automatic` for everything
this script implements; rules marked `judgment` in `lint-policy.md` are the agent's work and are
not listed here.

| Rule | Severity | Trigger |
|---|---|---|
| `frontmatter-missing` | error | Non-reserved page has no parseable YAML frontmatter |
| `frontmatter-unsupported` | error | Frontmatter uses a construct outside the supported subset (R7) |
| `type-missing` | error | No `type`, or `type` is empty |
| `type-not-allowed` | error | `type` is absent from `allowed_types` |
| `profile-missing` | error | Declared `profile` has no file under `governance/profiles/` |
| `link-broken` | error | Local Markdown link points at a missing file |
| `relation-not-allowed` | error | Relation label is absent from `allowed_relations` |
| `source-ref-broken` | error | A `sources:` entry that is a local path points at a file that does not exist. Entries carrying a URI scheme — `source://sessions/x`, `https://…` — are out of the filesystem's reach and are never flagged, matching how body links already treat schemes |
| `origin-not-allowed` | error | `origin` is absent from `allowed_origins` |
| `sensitivity-not-allowed` | error | `sensitivity` is absent from `sensitivity_levels` |
| `citations-missing` | warning | Knowledge page has no `# Citations` section |
| `orphan-concept` | warning | No inbound reference from any page other than `index.md` (R6) |
| `index-gap` | warning | Page is not linked from `index.md` (R6) |
| `rule-skipped` | information | A governance key the rule depends on is absent (R5) |

## Exemptions

- `index.md` and `log.md` are exempt **only at the bundle root**, not wherever they appear
  (FR-024).
- Pages under `governance/` are exempt from `orphan-concept` and `index-gap`.
- `Source` and `Governance` pages remain exempt from `citations-missing`, as today.

## Output

Text output keeps the current shape — `ERROR`/`WARN` lines followed by a count — with an
`INFO` line added for skipped rules. JSON output emits a list of `Finding` objects
(see [data-model.md](../data-model.md)) plus a summary count per severity, so `okf_setup.py` can
consume results without scraping text.

## Guarantees

- Read-only. The validator never modifies the vault, and never fixes a finding.
- Every finding names an exact file and carries a suggestion.
- An unsupported frontmatter construct produces a finding; it is never parsed approximately.
