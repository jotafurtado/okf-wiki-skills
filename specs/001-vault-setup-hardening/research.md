# Phase 0 Research: Vault Setup and Framework Hardening

All unknowns from the Technical Context are resolved below. Each entry states what was chosen,
why, and what was rejected. Entries marked **refines the design review** adjust a detail that the
preceding design review left as an example rather than a firm decision.

---

## R1. Where the setup logic lives: script or agent instructions

**Decision**: A deterministic Python script, `skills/okf-wiki-setup/scripts/okf_setup.py`, does
all detection, hashing, planning, and writing. `SKILL.md` owns only the conversation: asking the
five questions, presenting the script's plan for approval, and relaying results.

**Rationale**: FR-028 requires an automated test that runs setup into a temporary location and
checks its output — impossible if setup is a sequence of model-issued file writes. Hashing,
five-state file comparison, and rollback are exactly the work that must be reproducible byte for
byte; an agent improvising them would produce a different vault each run. The existing lint skill
already establishes the pattern of instructions delegating to a script.

**Alternatives considered**: Pure instructions, as the other four skills use — rejected because
untestable and non-deterministic. A hybrid where the agent writes files and the script only
verifies — rejected because the agent would still be the one that can leave a half-written vault.

---

## R2. Post-approval write safety (the open question the spec flagged)

**Decision**: Staging plus a journal, with rollback. `apply` renders every managed file into a
staging directory inside the vault (`.okf-setup-staging/`), then moves each approved file into
place and appends each completed move to a journal. It initializes Git, when required, **before**
writing the manifest; the journal records whether setup created `.git`. The final successful
managed write is `.okf-framework.yml`. On failure, rollback deletes additions, restores
replacements, and removes only the `.git` directory this invocation created. If rollback itself
fails, the journal remains and the report names the residual state.

**Rationale**: FR-010a asks for a truthful report of state, not for POSIX transactions across
many files — which do not exist. Staging on the same filesystem makes each individual move
atomic, and the journal makes the completed set knowable after a crash. Initializing Git before
the manifest preserves the required manifest-last ordering without making repository creation
unrecoverable.

**Alternatives considered**: Write directly and accept partial state — rejected, it is what
FR-010a exists to prevent. Copy the whole vault, mutate the copy, swap directories — rejected
because it would move user content the tool must never touch, and breaks when the vault is a Git
repository or a mount point. A database-style write-ahead log — rejected as far beyond the scale
of at most a few dozen files.

---

## R3. Install manifest: location and format

**Decision**: `.okf-framework.yml` at the **vault root**, not inside `wiki/`. It records the
framework version, the timestamp, the questionnaire answers, and one entry per managed file with
its path relative to the vault root and its SHA-256.

**Rationale — refines the design review**: The review named
`wiki/governance/.okf-framework.yml` as an example. Two facts moved it to the root. First, the
manifest tracks files outside the bundle — `AGENTS.md`, `CLAUDE.md`, `.gitignore` — so a path
inside `wiki/` would make every entry relative to somewhere the manifest does not live. Second,
`wiki/` is defined as a portable OKF bundle; installer bookkeeping is not part of the knowledge
bundle and should not travel with it. A leading dot keeps it out of Obsidian's file browser.

**Storing the answers is load-bearing.** Several managed files are rendered from the
questionnaire (a pruned taxonomy, a policy naming the chosen providers). Without the original
answers, an update could not re-render the current template to compare against, and would have to
either overwrite the user's configuration or refuse to update anything rendered. See R4.

**Alternatives considered**: A version stamp in each generated file's frontmatter — rejected in
the design review because it cannot distinguish an untouched file from an edited one. A manifest
under `.git/` — rejected, it would not survive a fresh clone and would tie the framework to Git
internals.

---

## R4. Detecting customization: the five-state model

**Decision**: For each managed file, compare three hashes — `recorded` (written at install or
last update), `current` (the file on disk now), and `expected` (a fresh render of the current
template using the stored answers). Five states result, and each has exactly one behavior:

| current vs recorded | expected vs recorded | State | Behavior |
|---|---|---|---|
| equal | equal | `unchanged` | Nothing to do |
| equal | differs | `updatable` | Offer the update (FR-018) |
| differs | equal | `customized` | Report, never touch |
| differs | differs | `conflict` | Show the difference; a distinct choice is required for this path (FR-019) |
| file absent | — | `missing` | Offer re-addition, never restore silently |

**Rationale**: Re-rendering is what makes the model work for generated files rather than only for
static ones. Without `expected`, a customized file and an outdated file are indistinguishable,
which is precisely the failure mode that made the version-stamp alternative unacceptable.

**Alternatives considered**: Two-way comparison of current against the raw template — rejected
because a rendered file never equals its template, so every generated file would look
permanently customized.

---

## R5. Making governance machine-readable

**Decision**: The new validation rules read their vocabulary from governance frontmatter rather
than from prose. `link-policy.md` gains `allowed_relations`; the new `policy.md` carries
`content_language`, `default_sensitivity`, `sensitivity_levels`, `allowed_origins`, and
`authorized_providers`. `taxonomy.md` keeps `allowed_types` unchanged.

**Degradation is explicit**: if a vault predates these keys, the dependent rule is skipped and an
informational finding says so by name. A skipped rule is never silently reported as a pass.

**Rationale**: Today the relationship vocabulary exists only as a bullet list in prose, which is
why FR-022's relation check has nothing to check against. Moving it into frontmatter is the
smallest change that makes the rule enforceable, and it matches the pattern `allowed_types`
already set. Explicit degradation matters because a silently skipped rule would make a clean
report a lie — the same defect this release exists to remove.

**Alternatives considered**: Parsing the bullet list under the `# Relations` heading — rejected as
brittle prose-scraping. Hardcoding the six relation labels in the validator — rejected because it
would put vocabulary in the framework that the constitution assigns to local governance.

---

## R6. Orphan and index-gap semantics

**Decision**:

- **Orphan** — a wiki page with no inbound reference from any other wiki page, where an inbound
  reference is either a local Markdown link in the body *or* an entry in another page's `sources:`
  frontmatter. Links from `index.md` do not count. Pages under `governance/`, plus `index.md` and
  `log.md`, are exempt.
- **Index gap** — a page not linked from `index.md`. Governance pages, `index.md`, and `log.md`
  are exempt.

**Rationale**: Counting `sources:` entries as inbound references is what stops every source page
from being reported as an orphan, since concepts cite sources through frontmatter rather than
body links. Excluding `index.md` from orphan counting keeps the two rules independent — otherwise
a complete index would mask every orphan and the rule would never fire.

**Consequence found while checking this against the existing fixture**: with this rule,
`fixtures/synthetic-vault/wiki/synthesis/traceability-comparison.md` is an orphan — it links out
to the concept and the source, and nothing links back to it except the index. That is a correct
finding, not a fixture defect: a synthesis leaf genuinely has no inbound reference. Rather than
adding an artificial link to keep the linter quiet, each reference vault declares its expected
findings and the test asserts that declared set (FR-027).

**Alternatives considered**: Counting only body links — rejected, it produces a false orphan for
every source page. Counting index links — rejected, it makes the orphan rule dead code. Adding an
inbound link to the synthesis page — rejected, it would make the fixture unrepresentative of real
vaults to protect a promise of a clean report.

---

## R7. Frontmatter parser: the supported subset

**Decision**: Support exactly the shapes the framework itself prescribes — scalars, quoted
scalars, block lists, inline lists, two levels of nested mapping, full-line and trailing comments,
ISO timestamps, and empty values. Everything outside that subset — anchors, aliases, multi-line
block scalars, multiple documents — is **reported as a specific finding**, never parsed
approximately.

**Rationale**: The current defect is not that the parser is limited but that it fails silently:
the nested `conversion:` block prescribed by the capture skill is flattened without a word. A
parser that refuses what it does not understand is safe at any size; one that guesses is not.
Keeping to a subset preserves the zero-dependency property that matters for a private, possibly
offline vault.

**Alternatives considered**: PyYAML, with or without fallback — rejected in the design review;
a fallback path would need its own equivalence tests, and a hard dependency breaks a stock
interpreter. Accepting unknown constructs as opaque strings — rejected, that is the current bug
with a nicer name.

---

## R8. Enforcing the vendored copy

**Decision**: A test reads both copies of `validate_governance.py` as bytes and asserts equality,
naming both paths in the failure message. CI runs the test suite, so divergence fails the build.

**Rationale**: The cheapest possible mechanism for the guarantee FR-004 asks for, with no build
step, no code generation, and no import-time coupling between two skills that must be installable
apart.

**Alternatives considered**: Generating the vendored copy from the canonical one during a build —
rejected, it adds a build step to a repository that has none and would let a stale artifact be
committed. A symbolic link — rejected, it does not survive the packaging that installs a skill.

---

## R9. Agent-surface parity: what is actually checkable

**Decision**: Check structure, and be explicit that structure is all that is checked. Every
directory under `skills/` must contain `SKILL.md` and `agents/openai.yaml`; the `name` in
`SKILL.md` frontmatter must equal the directory name; `openai.yaml` must carry a non-empty
`display_name` and `short_description`; README and `skills.sh.json` must list the same published
skills. CI is named for metadata and listing structure. Behavior-bearing skill and vault-agent
instructions are covered by a recorded synthetic-fixture exercise and human behavior review.

**Rationale**: The constitution says a behavior change must reach every agent surface in the same
change set. No mechanical check can determine whether two prose surfaces express the same
behavior. Claiming otherwise would produce a green check that means less than it appears to —
the exact defect this release is fixing elsewhere. Structural parity catches the realistic
failure (a new skill shipped without its companion surface) and the gate should say so plainly.

**Alternatives considered**: Requiring `agents/openai.yaml` to change whenever `SKILL.md` changes
in the same commit — rejected, it would force meaningless edits to an interface-metadata file for
every wording fix. Semantic comparison by a model in CI — rejected as nondeterministic and
unaffordable as a merge gate.

---

## R10. What the vault's gitignore excludes

**Decision**: Exclude only machine noise and editor session state: `.DS_Store`, `Thumbs.db`,
`*.tmp`, `.trash/`, `.obsidian/workspace*`, and the setup tool's own `.okf-setup-staging/`.
Never exclude `sources/`, `wiki/`, or `outputs/`.

**Rationale**: Version history is the only evidence that a source has not been altered since
capture. A gitignore that excluded `sources/` would silently void the framework's first
invariant. Obsidian's `workspace.json` records pane layout per machine and produces noise in every
diff, while the rest of `.obsidian/` holds shared vault configuration worth versioning.

**Alternatives considered**: Excluding `outputs/` as ephemeral — rejected, an output may be the
original of a future source and losing it breaks the loop the architecture describes. Shipping no
gitignore — rejected, the first commit would then carry editor noise.

---

## R11. Initializing version control

**Decision**: Require Git initialization when the target is not already inside a repository. The
skill obtains this consent before the approval prompt; a refusal is a terminal pre-approval abort
and invokes no write-capable command. `apply --initialize-git` then attempts `git init -b main`,
with a fallback to `git init` followed by setting `HEAD` to `refs/heads/main` for Git older than
2.28. It runs after approved files are moved but before the final manifest write. Never stage,
commit, or write user identity configuration.

**Rationale**: Git is a constitutional requirement, not an optional preference. The explicit flag
makes consent auditable and prevents an accidental write after a refusal. The journal makes
rollback of a newly-created `.git` directory exact; existing repositories are never altered.
Writing `user.name` or `user.email` into a user's repository is beyond what a setup tool should
assume.

**Alternatives considered**: Treating Git as opt-out — rejected by the constitution. Initializing
first — rejected because a later failure would expand rollback scope. Initializing after the
manifest — rejected because the manifest must be the final successful managed write.

---

## R12. Severity and labelling for the new rules

**Decision**: Relationship labels outside the governed vocabulary, `sources:` entries pointing at
files that do not exist, and values outside the allowed sets for origin and sensitivity are
**errors** — they are governance violations of the same kind as a type outside the taxonomy.
Orphans and index gaps are **warnings** — they are knowledge-health signals. Every rule in
`lint-policy.md` is labelled `automatic` or `judgment`, and rules skipped for missing governance
keys are reported as `information`.

**Rationale**: The existing policy already splits structural violations from health signals; the
new rules slot into that split without inventing a third axis. Labelling is what FR-025 requires
and is the difference between a clean report that means something and one that merely looks
clean.

**Alternatives considered**: Making every new rule a warning to avoid breaking existing vaults —
rejected; a governed vocabulary that never fails validation is decoration. Migration pressure is
handled instead by R5's explicit degradation for vaults that predate the keys.

---

## R13. The framework version

**Decision**: A single `FRAMEWORK_VERSION` constant at the top of `okf_setup.py` is canonical.
The manifest records it; the update path compares the recorded value against it. A test asserts
it parses as semantic versioning.

**Rationale**: The version must ship inside the installed skill, which rules out a root `VERSION`
file — that file lives outside `skills/` and would never reach a user who installed via the
published command. This is the same packaging trap that stranded the vault templates, and it is
worth naming so it is not walked into twice.

**Alternatives considered**: A root `VERSION` file — rejected for the reason above. Per-template
version stamps — rejected in R4; the five-state hash model makes them unnecessary.

---

## R14. Scope and mechanics of the English migration

**Decision**: The completed amendment translates `docs/method.md`, ADRs `0001`–`0003`, and the
constitution; it also adds ADR `0004`, root `CLAUDE.md` and `AGENTS.md`, and synchronizes the
Spec Kit templates. The constitution is version 1.1.0. Framework-owned documents, specifications,
templates, and root agent instructions are English. Vault templates and reference vaults keep
following the selected vault language.

**Rationale**: Translating the constitution and amending it as two separate steps would mean
writing the same clauses twice and reviewing a Portuguese diff that is about to be discarded. The
root instruction files are the operative part: they are what tooling consults when deciding the
language of a generated commit message, which is the concrete failure the design review
identified.

**Alternatives considered**: Machine translation followed by review — no different in practice at
this size, and the documents carry normative language where a mistranslated modal verb changes a
rule. Leaving the three existing ADRs in Portuguese as historical records — rejected; they are
normative references cited by the constitution, not archived minutes.

---

## R15. Testing the published single-skill path without a release dependency

**Decision**: In CI, create a staged package root containing the repository's distributable
layout, then run `npx skills add <staged-package> --skill okf-wiki-setup --copy --yes` in a clean
temporary project. Execute setup from the installed copy and assert its assets and vendored
validator are present. The test also rejects references from that installed copy to sibling skills
or repository-root templates.

**Rationale**: The Skills CLI supports local sources, single-skill selection, non-interactive
operation, and copy mode. This exercises discovery and installation rather than merely copying a
directory in Python, while remaining deterministic and not requiring a pre-existing remote tag.

**Alternatives considered**: Installing from the public repository — rejected because CI would
test an old published revision, not the change under review. Calling setup directly from the
working tree — rejected because it bypasses the package boundary that caused the original defect.

---

## R16. Automated gates and required human evidence

**Decision**: CI has deterministic tests for every automated constitutional gate: unit and
end-to-end tests, declared fixture findings, setup-output validation, vendored byte identity,
metadata/listing structure, failure-report fields, and installed-package isolation. Each change
to a behavior-bearing skill or vault-agent instruction also records (a) a synthetic-fixture
exercise with command, input, and result, and (b) a reviewer sign-off naming the behavior
examined. The record lives with the feature evidence and is referenced by the change review.

**Rationale**: Automated checks can prove files, outputs, and packaging. They cannot honestly
prove that an instruction produces equivalent agent behavior. Separating the two forms of
evidence fulfills the constitution without presenting structural metadata as semantic parity.

**Alternatives considered**: An LLM semantic-diff CI gate — rejected as nondeterministic. A
manual review with no durable evidence — rejected because later reviewers could not determine
which scenario was exercised or what conclusion was reached.
