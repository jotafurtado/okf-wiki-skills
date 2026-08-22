## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

## Agent skills

### Specification compliance
All skills in this repository MUST strictly follow the [Agent Skills specification](https://agentskills.io/specification) and the official [authoring best practices](https://agentskills.io/skill-creation/best-practices), including the guides for [descriptions](https://agentskills.io/skill-creation/optimizing-descriptions), [scripts](https://agentskills.io/skill-creation/using-scripts), and [evaluations](https://agentskills.io/skill-creation/evaluating-skills):
- Skill directory name must match `name` in frontmatter.
- YAML frontmatter must declare `name`, `description` with explicit positive triggers and negative triggers (when NOT to use), `license: Apache-2.0`, and `compatibility` where runtime dependencies exist.
- Apply progressive disclosure: keep root `SKILL.md` under ~500 lines / concise instructions, delegating deep reference material to `references/`, deterministic helpers to `scripts/`, and templates to `assets/`.
- Provide deterministic executable helper scripts for fragile or stateful operations.
- Maintain unified discovery metadata (`agents/openai.yaml`).

### Language policy
All generated tooling artifacts, code, tests, identifiers, documentation, and commit messages MUST stay in English. Vault content language remains configurable via setup.


### Issue tracker

Issues and specs live as markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Use the default canonical labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, and `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context repository with a root `CONTEXT.md` and architecture decisions under `docs/adr/`; existing historical decisions remain under `docs/decisions/`. See `docs/agents/domain.md`.
