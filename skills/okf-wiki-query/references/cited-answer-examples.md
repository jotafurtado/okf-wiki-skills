# Cited answer examples

Concrete response patterns for `okf-wiki-query`. Paths are illustrative.

## Example 1 — straightforward sourced facts

**Question:** What retention period does the wiki record for customer data?

**Wiki state:** [retention-policy](wiki/concepts/retention-policy.md) has
`status: stable`, `verified`, `sources`, not past `stale_after`.

```markdown
### Sourced facts
- Customer backups are retained for **90 days** after contract end
  [retention-policy](wiki/concepts/retention-policy.md).

### Trust notes
- [retention-policy](wiki/concepts/retention-policy.md) — Tier A
```

## Example 2 — missing optional metadata (permissive)

**Question:** Summarize the onboarding checklist.

**Wiki state:** [onboarding](wiki/concepts/onboarding.md) has `type` and body but
no `sources`, `verified`, or `status`. Link
`[trainer-guide](wiki/concepts/trainer-guide.md)` in Relations is broken.

```markdown
### Coverage gaps
- [onboarding](wiki/concepts/onboarding.md) has no `sources` or `verified` metadata.
- Link to [trainer-guide](wiki/concepts/trainer-guide.md) is broken; that page was not loaded.

### Sourced facts
- The checklist requires account creation, MFA enrollment, and policy acknowledgment
  [onboarding](wiki/concepts/onboarding.md).

### Trust notes
- [onboarding](wiki/concepts/onboarding.md) — Tier C (no sources, unverified)
```

## Example 3 — contradiction

**Question:** Is remote work allowed?

**Wiki state:** [hr-policy-2024](wiki/concepts/hr-policy-2024.md) says hybrid
required; [exec-memo-remote](wiki/concepts/exec-memo-remote.md) says fully remote
allowed for engineers. Neither is `deprecated`.

```markdown
### Contradictions
- [hr-policy-2024](wiki/concepts/hr-policy-2024.md) requires hybrid attendance
  for all staff.
- [exec-memo-remote](wiki/concepts/exec-memo-remote.md) allows fully remote work
  for engineering roles.

### Interpretation
- The wiki holds conflicting policy positions; ingest marked neither as superseding
  the other (based on Relations sections of both pages).

### Inference
- Inference: the effective rule may depend on role or date of publication; the wiki
  does not resolve this — confirm with governance or a new decision concept.

### Trust notes
- Both pages — Tier B (sourced, unverified)
```

## Example 4 — inference beyond sources

**Question:** Will the Q3 launch slip?

**Wiki state:** [q3-milestones](wiki/concepts/q3-milestones.md) lists two of five
gates complete; [risk-register](wiki/concepts/risk-register.md) flags vendor delay.
No page states a slip.

```markdown
### Sourced facts
- Two of five launch gates are complete [q3-milestones](wiki/concepts/q3-milestones.md).
- Vendor delivery is flagged high risk [risk-register](wiki/concepts/risk-register.md).

### Interpretation
- Incomplete gates plus vendor risk suggest schedule pressure (from
  [q3-milestones](wiki/concepts/q3-milestones.md) and
  [risk-register](wiki/concepts/risk-register.md)).

### Inference
- Inference: a slip is plausible but **not stated** in the wiki; no page records
  an official revised date.

### Trust notes
- [q3-milestones](wiki/concepts/q3-milestones.md) — Tier B
- [risk-register](wiki/concepts/risk-register.md) — Tier C (draft)
```

## Example 5 — stale and deprecated

**Wiki state:** [old-pricing](wiki/concepts/old-pricing.md) has
`status: deprecated`; [price-list](wiki/concepts/price-list.md) has
`stale_after: 2026-01-01` (past relative to query date).

```markdown
### Sourced facts
- Legacy per-seat pricing is described in [old-pricing](wiki/concepts/old-pricing.md)
  (deprecated).
- The 2025 price list remains in [price-list](wiki/concepts/price-list.md).

### Trust notes
- [old-pricing](wiki/concepts/old-pricing.md) — Tier D (deprecated)
- [price-list](wiki/concepts/price-list.md) — Tier C (past stale_after)
```

Do not offer to save Examples 2–4 as synthesis unless the user explicitly asks
after seeing the caveats.
