# Agent Guidelines & Repository Rules

## Agent Skills Specification
All skills in this repository MUST strictly follow the [Agent Skills specification](https://agentskills.io/specification) and the official [authoring best practices](https://agentskills.io/skill-creation/best-practices), including the guides for [descriptions](https://agentskills.io/skill-creation/optimizing-descriptions), [scripts](https://agentskills.io/skill-creation/using-scripts), and [evaluations](https://agentskills.io/skill-creation/evaluating-skills):
- The skill directory name must match the `name` field in YAML frontmatter.
- Frontmatter must declare `name`, `description` (with clear trigger criteria and negative triggers), `license: Apache-2.0`, and `compatibility` where runtime dependencies exist.
- Apply progressive disclosure: keep root `SKILL.md` concise and delegate deep reference material to `references/`, helper tools to `scripts/`, and template files to `assets/`.
- Provide deterministic executable helper scripts for fragile or stateful operations.
- Discovery metadata in `agents/openai.yaml` must share a unified schema across all skills.

## Language Policy
All generated tooling artifacts, code, tests, identifiers, documentation, and commit messages MUST stay in English. Vault content language remains configurable via setup.

## Testing & Validation
Run repository tests using `uv run --with pytest python -m pytest -q` or standard pytest. Ensure packaging invariants and metadata integrity pass.
