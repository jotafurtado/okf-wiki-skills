# Contract: `okf_setup.py`

`skills/okf-wiki-setup/scripts/okf_setup.py`. Standard library only, Python 3.9+. Never reaches
the network. Never commits.

The skill's instructions ask the questions, then call this script. The script is the only thing
that touches disk.

## `status`

```bash
python3 okf_setup.py status --vault <path> [--format json|text]
```

Read-only. Reports the detected mode, the installed framework version, and the per-file state
without computing a plan.

Exit: `0` always, unless the vault path does not exist (`2`).

## `plan`

```bash
python3 okf_setup.py plan --vault <path> [--answers <file.json>] [--format json|text]
```

Computes what would happen. **Writes nothing.** `--answers` is required for mode `init` and
`adopt`; for mode `update` the answers are read from the manifest.

Emits a `SetupPlan` (see [data-model.md](../data-model.md)). In text form it is the approval
prompt the user sees: what will be created, what will be updated, what conflicts, and what will
not be touched.

Exit codes:

| Code | Meaning |
|---|---|
| `0` | A plan was produced; mode is `init`, `adopt`, `update`, or `noop` |
| `1` | Mode is `abort`; `abort_reason` explains why and nothing may be applied |
| `2` | Usage error — bad path, unreadable answers file, unwritable target |

## `apply`

```bash
python3 okf_setup.py apply --vault <path> --plan <plan.json> \
    [--accept-updates all|<path,...>] [--conflict <path>=keep|apply|alongside] ... \
    [--initialize-git] [--format json|text]
```

Executes an approved plan. Refuses any plan whose `state_fingerprint` no longer matches the
vault, and any plan whose mode is `abort`.

Neither offered updates nor conflicts have a default; both must be answered explicitly, and an
unanswered plan is refused rather than guessed at.

- `--accept-updates` takes either `all` or a comma-separated list of paths drawn from the plan's
  `updates`. Paths absent from the list are left as they are. If `updates` is non-empty and the
  flag is absent, `apply` exits `2` without writing.
- `--conflict` is repeatable and takes `<path>=keep|apply|alongside`. Each path must be present
  exactly once in the plan's `conflicts`; unknown, duplicated, or omitted paths cause exit `2`
  without writing. `alongside` writes the new version as `<name>.new.md` and leaves the original
  untouched. No conflict action is inherited by another path.
- `--initialize-git` is required when `requires_git_initialization` is true. The skill asks for
  this consent before requesting final approval; if the user declines, it does not call `apply`.
  An omitted flag is exit `2` with zero writes. Existing repositories never receive this command.

Write protocol (R2):

1. Render every file into a private `<vault>/.okf-setup-staging-*/` directory.
2. Move each file into place, appending to its `journal.jsonl`.
3. When required, initialize version control and journal that this invocation created `.git`.
4. Write or refresh `.okf-framework.yml` as the final successful managed write.
5. Remove the staging directory.

On failure at any step, roll back every completed move using the journal — deleting additions,
restoring replacements from staging, and removing `.git` only when this invocation created it —
then report. If rollback itself fails, preserve the journal as
`<vault>/.okf-setup-recovery.jsonl` and name it in the report; never delete evidence of a partial
state. The manifest is absent after a failed first install and unchanged after a failed update.

Exit codes:

| Code | Meaning |
|---|---|
| `0` | Applied; the report lists every file written |
| `1` | Failed and rolled back; the vault is as it was found |
| `3` | Failed and rollback failed; the report names exactly what is on disk and where the journal is |
| `2` | Usage error, stale plan, or unresolved conflicts |

## Guarantees

- No subcommand writes anything outside `<vault>`.
- No subcommand writes anything under `<vault>/sources/` beyond creating empty directories.
- `plan` and `status` are pure reads.
- `plan` validates manifest-free adoption candidates before presenting an approval plan.
- Running `apply` twice with the same plan is refused by the fingerprint check, not by luck.
- A vault at the current version with no customizations yields mode `noop` and zero writes.
