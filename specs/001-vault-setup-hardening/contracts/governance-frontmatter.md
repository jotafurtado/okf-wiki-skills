# Contract: machine-readable governance

The vocabulary the validator enforces lives in the vault's governance frontmatter, not in the
framework. These keys are what R5 adds; `allowed_types` already exists and is unchanged.

## `wiki/governance/taxonomy.md`

```yaml
type: Governance
title: Local taxonomy
taxonomy_version: 0.1.0
allowed_types: [Source, Entity, Artifact, Concept, Claim, Rule, Decision, Procedure, Event, Metric, Question, Governance]
```

Unchanged. `retained_types` from the questionnaire renders `allowed_types` and the table body.

## `wiki/governance/link-policy.md`

```yaml
type: Governance
title: Link policy
allowed_relations: [supports, contradicts, supersedes, depends_on, part_of, related_to]
```

**New key**: `allowed_relations`. The prose list under `# Relations` stays for human readers and
must agree with the frontmatter; the validator reads only the frontmatter.

## `wiki/governance/policy.md` (new file)

```yaml
type: Governance
title: Vault policy
content_language: en
default_sensitivity: private
sensitivity_levels: [public, private, confidential]
allowed_origins: [external, human, ai-assisted]
authorized_providers: []
```

This is the file `okf-wiki-capture/SKILL.md` already tells the agent to respect and which does not
exist today. Its body states, in prose, what the agent must do with confidential material and with
an unauthorized provider.

## Degradation

If a key is absent, the rule that depends on it is **skipped and reported** as a `rule-skipped`
information finding naming both the rule and the missing key. It is never silently treated as a
pass. A vault created before these keys existed therefore validates with information findings
rather than errors, and the update path offers to add the keys.

## Ownership

These are local governance, extendable by the vault owner within the constitution's limits: a
vault may remove a type, add a sensitivity level, or authorize a provider. It may not remove
`type` as a required field, drop provenance, or disable a validation rule — the framework
invariants are not expressible here, by design.
