# Contract: install manifest

`<vault>/.okf-framework.yml`. Written only by `okf_setup.py apply`. Read by `plan` and `status`.

## Shape

```yaml
framework_version: 0.2.0
generated: 2026-07-25T14:03:22Z
answers:
  vault_name: Real Second Brain
  content_language: pt-BR
  default_sensitivity: private
  authorized_providers:
    - anthropic
  retained_types:
    - Source
    - Entity
    - Concept
    - Claim
    - Decision
    - Governance
files:
  - path: wiki/governance/taxonomy.md
    sha256: 3b1f...c9
    template: assets/vault/wiki/governance/taxonomy.md
    rendered: true
  - path: CLAUDE.md
    sha256: 8ad2...41
    template: assets/vault/CLAUDE.md
    rendered: true
```

## Rules

- Paths are vault-root-relative with forward slashes, and must not escape the vault.
- `sha256` is the digest of the exact bytes written, after rendering.
- `rendered: true` means the file is produced from `answers`; an update must re-render it to
  compute the `expected` hash (R4).
- The file list is complete: every file setup wrote appears exactly once.
- The manifest is written last among file writes and refreshed after every approved update.

## Failure handling

A manifest that cannot be parsed, names a path outside the vault, or lists a duplicate path is
**inconsistent**, not absent. Setup aborts, names the manifest as the cause, and writes nothing.
Treating an unreadable manifest as a fresh install would overwrite a real vault, which is the one
outcome the manifest exists to prevent.

## Compatibility

The manifest is not part of the OKF bundle and carries no `type`; it is installer bookkeeping and
deliberately sits outside `wiki/` (R3). The validator never reads it, and a vault remains valid
without one — that is exactly the `adopt` case.
