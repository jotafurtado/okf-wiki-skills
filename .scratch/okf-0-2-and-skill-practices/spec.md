# OKF 0.2, Agent Skills practices, and supervised-pilot cycle

Status: ready-for-agent
Date: 2026-08-17
Source: validated intent in `docs/intent/pilot-readiness.md`, user direction to follow [agentskills/agentskills](https://github.com/agentskills/agentskills), and the OKF v0.2 spec in [GoogleCloudPlatform/knowledge-catalog](https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf)

## Problem Statement

The skills can bootstrap a vault and check some structure, but they are not yet a trustworthy way to run a personal LLM wiki.

Three things are out of date or unfinished at once:

1. The wiki still writes OKF v0.1 shapes (`timestamp`, a body `# Citations` list, path-only `sources`). Google published OKF v0.2 with first-class provenance, trust, freshness, lifecycle, and attestation. New pages will be legacy the day they are created.
2. Skill packaging is informal. Descriptions do not say when *not* to fire, capture and ingest reinvent fragile work in prose, and there is no repo rule that new skills must follow the Agent Skills specification and creation guides.
3. The knowledge cycle has never been closed on a live vault. Duplicate capture and repeat ingestion are still open. The only live test folder (`~/Obsidian/OKF Sandbox/`) is a v0.1 demo bundle with `contratos/` and `references/`, not a framework vault, and its content may be wiped.

Until these are fixed, a "clean" lint overclaims, an agent can capture or ingest the same source twice, and a saved synthesis has no profile to follow.

## Solution

Treat this as one feature: make the six skills produce and consume an OKF v0.2 bundle under the existing `sources/ → wiki/ → outputs/` method, package those skills to the Agent Skills bar, and prove the cycle on the OKF Sandbox vault.

The operator should be able to:

- install the skills and set up (or re-init) the sandbox vault
- capture a source once, with a stable identity, and be told if it is a duplicate
- ingest it into governed v0.2 concepts after confirming takeaways
- query with citations and trust/freshness caveats
- lint without a clean report hiding judgment-only checks
- re-ingest an already compiled source through an explicit update path

The framework stays a *producer* that is stricter than OKF (controlled taxonomy, valid links, recorded contradictions). Query, as a *consumer*, follows OKF §11: missing optional families, unknown types, and broken links never cause the answer to be refused.

## User Stories

1. As a vault owner, I want a getting-started path that starts with setup, so that I do not try to capture into a folder that is not a framework vault.
2. As a vault owner, I want to wipe `~/Obsidian/OKF Sandbox/` and bootstrap it with setup, so that the live test vault matches the current templates.
3. As a vault owner, I want setup to adopt a non-empty sandbox without overwriting files I choose to keep, so that a useful original PDF can survive a reset.
4. As a vault owner, I want Git initialized without an automatic commit, so that every write remains reviewable.
5. As a vault owner, I want the generated wiki to declare `okf_version: "0.2"`, so that consumers know which spec the bundle targets.
6. As a vault owner, I want reserved `index.md` and `log.md` to follow OKF reserved-file rules, so that the official validator does not treat them as malformed concepts.
7. As a vault owner, I want new concepts to use `generated.by` / `generated.at` instead of `timestamp`, so that authorship and recency are first-class.
8. As a vault owner, I want provenance in `sources` entries with a required `resource` and a stable `id`, so that claims can be footnoted without a body `# Citations` list.
9. As a vault owner, I want ingest to write `status` and optional `stale_after`, so that query can warn on draft, deprecated, or stale pages.
10. As a vault owner, I want `verified` recorded when I confirm takeaways or sign off a page, so that human-reviewed knowledge is distinguishable from unverified agent output.
11. As a vault owner, I want local keys (`origin`, `sensitivity`, `profile`, `confidence`) to remain valid extensions, so that vault policy is not thrown away for OKF purity.
12. As a vault owner, I want `# Human Notes` preserved verbatim on agent edits, so that my comments survive recompilation.
13. As a vault owner, I want `Attested Computation` available in the starting taxonomy, so that a sanctioned figure can live as its own concept when I need one.
14. As a vault owner, I do not want attestation runtime required for ordinary personal notes, so that the wiki stays usable without executors or attesters.
15. As a querying operator, I want answers to cite wiki concepts and distinguish sourced fact, interpretation, contradiction, and inference, so that I can judge the reply.
16. As a querying operator, I want draft, deprecated, past-`stale_after`, and unverified pages called out, so that I do not treat stale or unsigned knowledge as current.
17. As a querying operator, I want a synthesis saved only when I ask, under the synthesis profile, so that a useful answer does not become durable knowledge by accident.
18. As a querying operator, I want the synthesis profile to state required fields and sections, so that a saved synthesis is not an empty stub.
19. As a capturing operator, I want a stable source identity (content hash, and canonical URL when the input is a web page), so that a second capture of the same PDF or URL is reported as a duplicate.
20. As a capturing operator, I want the original preserved and any Markdown conversion stored beside a manifest, so that sources stay immutable.
21. As a capturing operator, I want MarkItDown pinned and invoked through a script, so that conversion is not reinvented with a floating tool version.
22. As a capturing operator, I want conversion coverage reviewed (pages, tables, images, OCR uncertainty) before completeness is claimed, so that a bad extract is flagged `partial` or `failed`.
23. As a capturing operator, I want capture to refuse to write wiki concepts, so that capture cannot skip ingest.
24. As an ingesting operator, I want three to five takeaways and a confirmation gate before any wiki write, so that I control what becomes knowledge.
25. As an ingesting operator, I want a processing record on each compiled source, so that a second ingest is offered as an explicit update instead of a silent duplicate.
26. As an ingesting operator, I want existing concepts preferred over near-duplicates, so that the wiki does not fragment.
27. As an ingesting operator, I want a mechanical checklist (frontmatter, `type`, links, index, log) before lint, so that obvious shape errors are caught without an LLM.
28. As an ingesting operator, I want contradictions recorded with both positions and sources, never resolved silently, so that conflict stays visible.
29. As a lint operator, I want automatic findings to match what the validator actually detects, so that a clean report is honest.
30. As a lint operator, I want unimplemented "automatic" rules moved to judgment unless they become real checks, so that policy and code cannot drift.
31. As a lint operator, I want `stale_after` compared to today as an automatic information or warning finding, so that freshness is mechanical when declared.
32. As a lint operator, I want malformed `generated`, `verified`, or `sources` entries flagged when those families are present, so that v0.2 fields are not cargo-culted.
33. As a lint operator, I want the official OKF checker invoked when it is available, with a documented command and a fallback when it is not, so that "run the official validator" is not an empty sentence.
34. As a lint operator, I want framework policy (taxonomy, relation vocabulary, origin, sensitivity, orphans, index gaps) kept as additional producer rules, so that OKF conformance is not confused with vault governance.
35. As a lint operator, I want query to tolerate broken links while lint still reports them for producers, so that consumer and producer duties stay distinct.
36. As a governance operator, I want to add a profile without creating a type, so that domain shape does not explode the taxonomy.
37. As a governance operator, I want a new type only when lifecycle, template, and query behavior are distinct, with a version bump and a log entry, so that the taxonomy stays small.
38. As a governance operator, I want `Attested Computation` documented with a boundary (use for sanctioned figures; do not inline SQL into a narrative concept), so that agents do not invent a new type for every metric.
39. As a skill author, I want a repo rule that every skill follows the Agent Skills specification and creation guides, so that packaging quality is not optional folklore.
40. As a skill author, I want each `description` to state when to use the skill and when not to, so that capture is not fired for ingest and query is not fired for lint.
41. As a skill author, I want `license: Apache-2.0` on every skill, so that published metadata matches the repository license.
42. As a skill author, I want `compatibility` declared where the environment matters (`python3` for setup and lint, `markitdown` for capture), so that agents know the runtime bar before they run.
43. As a skill author, I want trigger eval queries with near-misses, so that descriptions can be improved against false positives.
44. As a skill author, I want quality evals on a small synthetic fixture cycle, so that ingest and query are graded on output, not only on prose.
45. As a skill author, I want discovery metadata (`agents/openai.yaml`) on one schema across all six skills, so that Codex surfaces are consistent.
46. As a maintainer, I want the English-language rule present where agents actually read it, so that generated commit messages stay in English.
47. As a maintainer, I want `vault_name` either rendered into generated files or dropped from the questionnaire, so that setup does not collect unused answers.
48. As a maintainer, I want the historical setup-hardening spec left as history, with this spec as the current work, so that Draft "other four skills" text is not treated as live.
49. As a CI maintainer, I want packaging invariants (frontmatter, listings, vendored validator identity, setup output still validates) to fail the build when they regress, so that skill practice is enforced.
50. As a CI maintainer, I want fixture expected-findings updated for v0.2 pages, so that the invalid vault still names every automatic rule.
51. As a sandbox tester, I want one captured real source (the Enel contract PDF if kept, otherwise a new original) ingested and queried, so that the cycle is proven on non-synthetic text.
52. As a sandbox tester, I want a second capture of that source to report a duplicate, so that source identity is proven live.
53. As a sandbox tester, I want a second ingest to take the update path, so that re-ingestion is proven live.
54. As a sandbox tester, I want lint after ingest to report only real automatic findings plus clearly labeled judgment prompts, so that I can trust the report.
55. As a reader of the method, I want the method and a new architecture decision to name OKF v0.2 and the Agent Skills rule, so that later work does not re-litigate the version.
56. As a reader of intent, I want the pilot-readiness snapshot left as a snapshot, so that working notes are not silently rewritten into a decision.

## Implementation Decisions

- The OKF bundle remains `wiki/`. `sources/` stays outside the bundle as immutable inputs. `outputs/` stays ephemeral until explicitly captured.
- Target OKF **v0.2**. Write v0.2; read v0.1 fallbacks (`timestamp` → `generated.at`, body `# Citations` → `sources`) only when maintaining legacy pages.
- Bundle-root `index.md` frontmatter may contain only `okf_version: "0.2"`. `log.md` is the ISO-dated operation history, newest first. Neither reserved file is a `Governance` concept.
- Required concept field remains `type`. Framework producer policy still requires `type` ∈ local `allowed_types`.
- Default taxonomy keeps the existing twelve types and adds `Attested Computation`. Profiles remain the extension mechanism. No other new types in this feature.
- v0.2 families are optional in OKF and **recommended on every agent-written concept**: `generated`, `sources` with `resource` (and `id` when the body attributes a claim), `status` when not stable. `verified` is written when the user confirms ingest takeaways or otherwise signs off. `stale_after` is written only when the operator or a profile supplies an absolute date.
- Claim attribution uses markdown footnotes whose labels match `sources[].id`. Do not restore a body `# Citations` list on new pages.
- Local extension keys stay: `origin`, `sensitivity`, `confidence`, `profile`, and `# Human Notes`. They are producer-defined keys, not OKF core.
- Relation vocabulary and `# Relations` stay as framework policy. OKF treats link *kind* as surrounding prose; the vault continues to require the controlled labels for producer lint.
- Query is an OKF consumer: it must not refuse a bundle for missing optional fields, unknown types, or broken links. It should still *mention* those conditions. Lint remains the producer gate.
- Official OKF validation and framework validation are two steps. Framework findings are labeled as framework policy. Official checker errors are labeled as OKF conformance. Absence of the official checker is a recorded skip, not a silent pass.
- Capture records a stable identity: SHA-256 of the preserved original bytes, plus canonical URL for web captures. Duplicate capture reports the existing source and writes nothing. Errata remain a new linked source.
- Ingest records processing state against that identity (captured source path or hash → wiki source concept, last processed time, content digest). A second ingest of the same identity offers update vs abort; it does not create a second source concept by default.
- Bundle scripts for fragile work: setup (already), lint/validator (already), capture conversion + identity, ingest mechanical checklist. Query and governance stay prose.
- Pin MarkItDown to an explicit version in capture instructions and in the conversion manifest.
- Every skill `description` gains negative triggers. Near-miss pairs that must not cross-fire: capture vs ingest, query vs lint, governance vs setup, ingest vs governance.
- Agent Skills practice becomes a repository rule in the agent instruction files: follow the specification and the creation guides (progressive disclosure, descriptions, scripts, evals). New skills in this repo are not merged without that bar.
- Discovery YAML for setup is aligned to the same `interface` / `default_prompt` shape as the sibling skills.
- `vault_name` is interpolated into the generated index title (or equivalent visible generated text). If that proves useless during implementation, drop the question instead of keeping a dead field.
- Fill the synthesis profile with required fields and sections that query already depends on (`type: Concept`, `profile: synthesis`, citations/provenance, relations).
- Do not migrate the old PARA vault. Do not treat sandbox `contratos/` / `references/` layout as the framework layout; after reset, the sandbox is a framework vault.
- Attestation executors, receipts, and attester ABIs are not implemented. The type and a boundary note are enough so a later feature can add runtime without renaming types.
- Historical spec `001-vault-setup-hardening` stays as history. This spec is the live work item. A new architecture decision records OKF v0.2 and the Agent Skills rule after implementation, not before.
- Framework language remains English for repository artifacts. Vault content language remains the answer given at setup.

### v0.2 concept shape (decision, not a demo)

When a family is present, use this shape (from OKF §5, adapted to this wiki):

```yaml
type: Concept                    # required; must be in allowed_types
title: ...
description: ...
status: draft | stable | deprecated
generated: { by: <actor>, at: <ISO-8601> }
verified: [{ by: <actor>, at: <ISO-8601> }]
stale_after: YYYY-MM-DD
sources:
  - id: <stable-key>
    resource: <url | bundle path | sources/ path>
    title: ...
origin: external | human | ai-assisted
sensitivity: public | private | confidential
profile: <optional>
```

Actor convention: `<producer>/<version>` for agents, `human:<id>` for people, `process:<id>` for jobs.

## Testing Decisions

Good tests observe external behavior: files written, findings emitted, identity reported, plans aborted. They do not lock the YAML parser's internals, prompt wording, or private helpers.

Three seams only (confirmed):

1. **Published skill package.** Frontmatter validity (`name` matches directory, `description` includes negative triggers, `license`, `compatibility` where required), listings complete, discovery YAML consistent, scripts exist for the fragile capture/ingest jobs, vendored validator copies stay identical. Prior art: repository invariant tests and the published-install test.
2. **Generated wiki and fixtures.** Setup output validates as a v0.2 bundle. Synthetic and invalid fixtures declare exact automatic findings, including new v0.2 structural checks when those families are present. A generated vault still has zero errors after setup. Prior art: setup-output validation, validator-rules tests, fixture expected-findings.
3. **Live cycle on `~/Obsidian/OKF Sandbox/`.** This is the only live vault. Its current content may be deleted. After setup: capture → ingest → query → lint, then a duplicate-capture attempt and a repeat-ingest attempt. Success is observable vault state and operator-visible reports, not a screenshot of the chat. Do not commit sandbox content into the framework repository.

Do not add a fourth seam around the YAML parser, MarkItDown's internals, or the official OKF checker's source. Call the official checker as a black box when present.

Eval queries and quality evals live beside the skills and are run as documentation plus optional automation; they do not replace seams 1–3.

## Out of Scope

- Bulk migration of the old PARA vault or of Real Second Brain.
- Implementing Attested Computation runtime (executor, receipt, attester).
- Automatic Git commits, or making Git optional.
- Changing the six-skill split or adding a seventh skill.
- Publishing to skills.sh as a "stable" product or writing a marketing site.
- Full 20-query description-optimization loops as a merge gate (ship the query files and the descriptions; iterating scores can follow).
- Requiring the official OKF checker as a hard CI dependency if it cannot be invoked reproducibly; document skip vs run.
- Redesigning Obsidian plugin behavior, wiki-link syntax, or graphify integration.
- Rewriting historical ADRs 0001–0004; they stand. A follow-on decision covers v0.2 and skill practice only.

## Further Notes

- Intent snapshot of 2026-08-16 remains the diagnosis. This spec is the work order that intent asked for once the operator validated it.
- The sandbox today is an OKF v0.1 *demo bundle*, not an OKF Wiki vault: skills are installed without setup, and knowledge lives under `contratos/` and `references/`. Resetting it is expected, not a surprise data-loss event. If the Enel PDF is kept, capture it as an original after setup rather than treating the old compiled pages as wiki concepts.
- OKF consumers must tolerate broken links; this wiki's lint must not. Implementers should keep that distinction in the lint skill body so agents do not "fix" query to fail closed.
- Backlog completion criteria are in scope here: stable source identity with duplicate reporting, and ingest processing state with an explicit update path. After this feature those rows should be marked done.
- Next implementation step after this spec is tickets, not more diagnosis.
