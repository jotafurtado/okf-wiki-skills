# Pilot readiness

**Date:** 2026-08-16
**Status:** Snapshot of current intent, not a ratified decision.

The skills are ready for a supervised personal pilot. They are not ready to
ship as a stable product. The README already states this: the repository is in
a pilot phase.

The floor of the framework — creating a vault and auditing its structure —
already works. The knowledge cycle (`capture` → `ingest` → `query` →
`governance`) is still an agent procedure. It has no evals, and the backlog
already records two operational holes: duplicate capture and repeat ingestion.

Use the six skills together, run setup in an empty vault, and treat
capture, ingest, and query as an assisted flow. The agent needs approval
before every write. The operator needs to reread what it records.

## Per-skill readiness

| Skill | State | Why |
|---|---|---|
| `okf-wiki-setup` | Ready | `plan`/`apply` script, templates inside the published package, mandatory Git, tests for init, adoption, update, and rollback. |
| `okf-wiki-lint` | Almost | Mechanical validator covered by fixtures. The published policy promises more than the script detects. |
| `okf-wiki-governance` | Usable | Clear instructions plus a profile template. No script and no eval. |
| `okf-wiki-capture` | Usable with supervision | Complete procedure, but no stable source identity. Duplicate capture is on the backlog. |
| `okf-wiki-ingest` | Usable with supervision | Good flow (takeaways → confirmation → pages). Re-ingestion is on the backlog. |
| `okf-wiki-query` | Usable with supervision | Retrieval from the index is well defined. No examples, empty `references/`, and the generated `synthesis` profile is a stub. |

Two skills are scripted (`okf-wiki-setup`, `okf-wiki-lint`). The other four are
prompt-only workflows with reference files.

## What is already solid

- Architecture `sources/ → wiki/ → outputs/` matches the method and the ADRs.
- Installation via the [`skills` CLI](https://github.com/vercel-labs/skills),
  with templates inside `okf-wiki-setup`, so isolated setup works.
- Skills are short, in the spirit of the
  [Agent Skills specification](https://agentskills.io/specification): lean
  `SKILL.md`, details in `references/`.
- The right invariants: immutable sources, no automatic commit, visible
  contradictions, `# Human Notes` preserved.
- CI plus fixtures for setup and for the structural validator (tests under
  `tests/` covering setup lifecycle, validator rules, fixtures, repo
  invariants, and published install).
- Setup is independently installable and carries a byte-identical vendored
  copy of the governance validator.

## Gaps versus claimed behavior

### Lint policy overclaims automatic detection

`skills/okf-wiki-lint/references/lint-policy.md` marks as automatic items that
`validate_governance.py` does not implement:

- contradictory claims without an explicit conflict marker
- an old source, or a source without a precise locator
- a frequently mentioned topic with no focused concept

Official skill practice is to be prescriptive only where the task is fragile,
and honest about what remains judgment. Either the validator grows those
rules, or the policy moves them to “judgment required”. A clean report today
overstates what was checked.

The lint `SKILL.md` also tells the agent to run “the official OKF validator
when it is available”, with no command, version, or fallback. Document how to
run it, or remove the sentence.

### Capture and ingest cannot detect repeats

Recorded in `docs/backlog.md`:

- capturing the same PDF or URL twice
- ingesting a source that has already been compiled

Without stable source identity and an explicit re-ingestion path, the wiki
accumulates duplicates and the agent improvises.

### Setup collects `vault_name` and never uses it

The questionnaire asks for a vault name. Templates never interpolate it.
Answers JSON in tests still carry `vault_name`, but `render_assets` only
substitutes `content_language`, `default_sensitivity`, and
`authorized_providers`.

### Query depends on an empty synthesis profile

Setup generates `wiki/governance/profiles/synthesis.md` as a stub. Query
requires that profile before saving a synthesis page. `okf-wiki-query` has an
empty `references/` directory and no cited-answer example.

### Repository packaging leftovers

- Root `CLAUDE.md` is missing. `tests/test_repo_invariants.py` requires the
  English-language rule in both `AGENTS.md` and `CLAUDE.md`.
- `skills/okf-wiki-setup/agents/openai.yaml` uses a different schema from the
  sibling skills (no `interface` / `default_prompt`).
- Skill frontmatter omits `license: Apache-2.0` and `compatibility` for
  `python3` (setup, lint) and `markitdown` (capture).
- `docs/specs/001-vault-setup-hardening.md` is still `Draft` and still talks
  about “the other four skills”.
- The README documents install, not a getting-started path that starts with
  setup.
- Root `AGENTS.md` still mixes graphify and issue-tracker guidance with this
  project; that confuses agents in the skills repository, not in a vault.

## Prioritized improvements

### 1. Close the cycle in a real vault

ADR 0001 already decided to validate the method in a separate private vault,
without bulk-migrating the old PARA collection. That is the next real step,
not more documentation. Without real execution traces, capture, ingest, and
query stay in pilot. This is the loop described in the official
[skill evaluation guide](https://agentskills.io/skill-creation/evaluating-skills).

### 2. Align lint policy with the validator

Move unimplemented automatic rules to judgment, or implement them. Remove or
specify the official OKF validator instruction.

### 3. Source identity and re-ingestion

Give capture a stable source identity (hash, canonical URL, or both) and
report duplicates. Give ingest a processing record and an explicit update
path. These are the completion criteria already in the backlog.

### 4. Turn capture and ingest into testable scripts

The official
[scripts guide](https://agentskills.io/skill-creation/using-scripts)
recommends packaging logic the agent would otherwise reinvent each run.

- `capture`: manifest, pinned MarkItDown conversion, source hash.
- `ingest`: mechanical checklist (frontmatter, `type`, links, index, log)
  before lint.

Query and governance can stay in prose; their value is judgment.

### 5. Trigger evals and quality evals

From the official
[description](https://agentskills.io/skill-creation/optimizing-descriptions)
and [eval](https://agentskills.io/skill-creation/evaluating-skills) guides:

- `eval_queries.json` per skill, including near-misses (`capture` vs `ingest`,
  `query` vs `lint`).
- two or three real cases on `fixtures/synthetic-vault` (capture a source,
  ingest it, ask a question, lint).
- descriptions that state when *not* to use the skill. Today they say what to
  do, not the boundary.

Near-miss example: “add this PDF to the wiki” should trigger **capture**, not
ingest directly.

### 6. Cheap, visible package finish

- Add `license: Apache-2.0` to every skill frontmatter; add `compatibility`
  where the environment matters.
- Align `okf-wiki-setup/agents/openai.yaml` with the other skills.
- Fill `wiki/governance/profiles/synthesis.md` with the fields query needs.
- Put one cited-answer example in `okf-wiki-query/references/`.
- Add root `CLAUDE.md` with the English-language rule, or stop asserting it
  in tests.
- Mark the setup-hardening spec accepted, or record why it remains draft.
- Add a getting-started section that starts with setup.
- Either interpolate `vault_name` into generated files or stop asking for it.

## How to use the skills now

1. `npx skills add jotafurtado/okf-wiki-skills`
2. New folder → `okf-wiki-setup` → approve the plan
3. One PDF or clipping → `capture` → inspect `sources/`
4. `ingest` only after the takeaways
5. `lint` after every ingestion
6. `query` for questions; save a synthesis only when asked

Do not publish this as “ready” until:

1. a real vault has completed that cycle,
2. the lint policy matches the validator,
3. duplicate capture and re-ingestion exist.

## Suggested next work

Pick one of these; they are sequential in value, not equally urgent:

1. Guided pilot in the private vault.
2. Align `lint-policy.md` with `validate_governance.py`.
3. Implement stable source identity in capture.

## Evidence consulted

- `README.md`, `docs/method.md`, `docs/backlog.md`, ADRs 0001–0004
- `docs/specs/001-vault-setup-hardening.md` (still Draft)
- each skill `SKILL.md`, `agents/openai.yaml`, and `references/`
- `skills/okf-wiki-setup/scripts/okf_setup.py`
- `skills/okf-wiki-lint/scripts/validate_governance.py`
- `tests/` and `fixtures/`
- [Agent Skills specification](https://agentskills.io/specification)
- [Best practices](https://agentskills.io/skill-creation/best-practices)
- [Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- [Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills)
- [Using scripts](https://agentskills.io/skill-creation/using-scripts)
