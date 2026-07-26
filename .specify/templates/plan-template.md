# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]

**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: [e.g., Python 3.11, Swift 5.9, Rust 1.75 or NEEDS CLARIFICATION]

**Primary Dependencies**: [e.g., FastAPI, UIKit, LLVM or NEEDS CLARIFICATION]

**Storage**: [if applicable, e.g., PostgreSQL, CoreData, files or N/A]

**Testing**: [e.g., pytest, XCTest, cargo test or NEEDS CLARIFICATION]

**Target Platform**: [e.g., Linux server, iOS 15+, WASM or NEEDS CLARIFICATION]

**Project Type**: [e.g., library/cli/web-service/mobile-app/compiler/desktop-app or NEEDS CLARIFICATION]

**Performance Goals**: [domain-specific, e.g., 1000 req/s, 10k lines/sec, 60 fps or NEEDS CLARIFICATION]

**Constraints**: [domain-specific, e.g., <200ms p95, <100MB memory, offline-capable or NEEDS CLARIFICATION]

**Scale/Scope**: [domain-specific, e.g., 10k users, 1M LOC, 50 screens or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Derived from `.specify/memory/constitution.md` v1.1.0. Mark each gate PASS, FAIL,
or N/A with a one-line justification.

- [ ] **I. Immutable sources**: no skill writes to or rewrites `sources/`;
      corrections land as new source, erratum, or revised conversion. Durable
      knowledge is written only to `wiki/`, preserving `# Human Notes`.
- [ ] **II. Controlled taxonomy**: every written concept has valid frontmatter
      with a non-empty `type` from the local taxonomy; new profiles preferred
      over new types; type additions bump `taxonomy_version` and append to
      `wiki/log.md`.
- [ ] **III. Provenance before synthesis**: claims cite source and locator;
      `origin` is set (`human` / `ai-assisted`); conversions record tool,
      version, command, and coverage check.
- [ ] **IV. Explicit relations**: standard Markdown links only, no second link
      syntax; relations declared in `# Relations` with the controlled vocabulary.
- [ ] **V. No silent conflict resolution**: contradictions surfaced with
      provenance; ingest confirms before writing; lint reports without fixing;
      query does not persist by default.
- [ ] **VI. Framework invariants over local governance**: local governance is
      read before writing and may extend but never weaken Principles I–V.
- [ ] **VII. Agent-neutral core**: behavior changes land on every
      behavior-bearing surface in the same change set —
      `skills/<name>/SKILL.md`, its `references/`, and
      `skills/okf-wiki-setup/assets/vault/AGENTS.md` / `CLAUDE.md` when vault
      instructions change. Every skill has structurally valid
      `agents/openai.yaml` metadata. Vendored per-agent installs
      (`.claude/skills/`, `.agents/skills/`, `.specify/`) are out of scope.
- [ ] **Repository boundary**: no vault content, real sources, or credentials;
      examples are synthetic; framework artifacts and commit messages are in
      English; vault prose follows the vault's declared content language; Git
      remains mandatory and commits remain human-approved.
- [ ] **Automated quality gates**: tests pass; reference vaults match declared
      findings; generated setup output validates; vendored logic is identical;
      skill metadata is structurally valid; `README.md` and `skills.sh.json`
      list every published skill.
- [ ] **Review and governance gates**: affected skills are exercised against a
      synthetic fixture; behavior-bearing surfaces are reviewed for consistency;
      structural or invariant changes carry an ADR with compatibility and
      migration impact; constitution amendments precede conflicting behavior.

Principles I–VII admit no recorded exception: a violating plan must be changed,
not justified in Complexity Tracking.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY for unresolved non-principle governance complexity. A record here
> never waives a constitutional MUST.**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
