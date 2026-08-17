# Classification: types, profiles, and Attested Computation

Use this reference when the decision order in the root skill is not obvious.
Apply the steps **in order** and stop at the first fit.

## 1. Existing type

Choose a type from `wiki/governance/taxonomy.md` when it already describes the page and no attestation-specific type is required (step 2):

- **Semantics** — what the page represents (fact, rule, event, source mirror, etc.).
- **Lifecycle** — how status, staleness, deprecation, and verification apply.
- **Query behavior** — how ingest and query should retrieve, weigh, and present it.

Common fits (not exhaustive):

| Shape | Type | Not this when |
|-------|------|----------------|
| Durable idea or synthesis | `Concept` | It is a single sourced assertion → `Claim` |
| Sourced assertion | `Claim` | It is a completed, attested run → step 2 |
| Steps to perform | `Procedure` | The run already completed with receipts → step 2 |
| Measurable value | `Metric` | It is only the method to compute it → `Procedure` or `Concept` |
| Immutable capture mirror | `Source` | Content lives only under `sources/` |

If a type fits except for domain-specific fields or sections, go to step 3 (profile),
not a new type.

## 2. Attested Computation

`Attested Computation` is an **existing** taxonomy type (when present in
`allowed_types`). Use it for a page that records a **completed** computational
result claim whose reproducibility depends on declared execution evidence.

### Required evidence (all must be present or explicitly declared unavailable)

| Element | Purpose |
|---------|---------|
| **Executor** | What ran the computation (tool, service, image, or worker id) and **version** |
| **Inputs** | Input data references, or cryptographic **hashes** when raw inputs are not stored |
| **Environment** | Runtime context material to reproduction (OS, container digest, dependency lock, region, etc.) |
| **Output** | Result payload, or **output hash** when the payload is large or off-vault |
| **Receipt / attester** | Who or what attests the run (signature, log id, third-party attestation service, human reviewer id) |
| **Verification status** | Whether and how the claim was checked (`verified`, `failed`, `pending`, etc.) |

Record these in frontmatter and/or structured body sections. Missing optional
OKF families elsewhere do not excuse omitting the attestation contract on this
type — the page must still declare what is known about the run.

### Explicitly not Attested Computation

- **Ordinary concepts** — definitions, models, background, or synthesis without a
  specific executed run and receipt.
- **Algorithm or method descriptions** — how a computation *could* be done, without
  a recorded execution and output for a particular input set.
- **Unexecuted procedures** — playbooks, pipelines, or checklists not yet run, or
  runs without executor, inputs/hashes, environment, output/hash, receipt, and
  verification status.

When execution evidence is absent, prefer `Procedure` (how to run),
`Claim` or `Metric` (asserted result without attestation), or `Concept`
(explanation). Use Attested Computation for sanctioned figures produced by a
specific evidenced run; do not inline SQL or executable computation into a
narrative concept as a substitute for the execution record. Do not use Attested
Computation as a shortcut for "important calculation."

### Runtime boundary

The taxonomy entry and this skill define **concept boundaries only**. Vault setup
and governance do **not** install, configure, or run an attestation runtime.
Operators may verify claims manually or with external tooling; that tooling is
out of scope for the framework repository.

## 3. Lightweight profile

A profile specializes an existing type for a recurring domain shape. It is
**lightweight** when it adds structure without changing how the base type is
treated for lifecycle or query.

### A profile may add

- A `profile` id and governance file under `wiki/governance/profiles/`.
- `applies_to` declaring the base type (unchanged on each page).
- **Extra required or optional frontmatter fields** (domain ids, dates, parties).
- **Required body sections** (for example `# Summary`, `# Relations`, domain blocks).
- **Boundary guidance** — when to use the profile, contrast types, and non-examples.
- **Field format hints** — allowed enums, date formats, link expectations.

### A profile must not change

- The page **`type`** (profiles refine; they do not replace types).
- **Lifecycle semantics** — status transitions, `stale_after` meaning,
  deprecation rules, or verification expectations that differ from the base type.
- **Query semantics** — new retrieval filters, trust tiers, merge rules, or answer
  classes that apply only because of the profile name.
- **Link policy** — relations outside `wiki/governance/link-policy.md`.
- **Framework invariants** — source immutability, provenance, validation, or
  contradiction handling.

If the shape needs its own lifecycle or query treatment, it is a **new type**
(step 4), not a profile.

See `profile-template.md` for the file shape.

## 4. New taxonomy type

Propose a new type only when steps 1–3 fail. Treat it as a major governance
change.

### Required evidence before adding

1. **Distinct semantics** — the knowledge shape is not adequately covered by any
   existing type, including Attested Computation.
2. **Distinct lifecycle** — status, staleness, deprecation, or verification
   expectations differ materially from every candidate type.
3. **Distinct query behavior** — ingest or query must find, weigh, or present this
   shape differently (not merely extra fields on an existing type).
4. **Recurrent examples** — at least two realistic vault pages you expect to
   create repeatedly; one-off shapes stay on an existing type or profile.
5. **Boundary and non-examples** — adjacent types that must *not* be used, with
   at least one concrete counterexample per neighbor.
6. **Taxonomy and log updates** — add to `allowed_types`, increment
   `taxonomy_version`, document the type in `taxonomy.md`, and insert a
   newest-first dated rationale section in `wiki/log.md`.

### Governance write checklist

- [ ] `allowed_types` updated in `wiki/governance/taxonomy.md`
- [ ] `taxonomy_version` incremented
- [ ] New section in `taxonomy.md` with boundary, examples, and non-examples
- [ ] Newest-first dated rationale inserted in `wiki/log.md`
- [ ] Optional starter profile only if step 3 still applies on the new type

## Worked cases

### Legal agreement stored as structured artifact

- **Fit:** `Artifact` + `legal-contract` profile (step 3).
- **Not:** new type `Contract` — lifecycle and query match `Artifact`.

### "Run `scripts/analyze.py` on the Q3 export"

- **Fit:** `Procedure` (step 1).
- **Not:** Attested Computation — procedure not executed; no output receipt.

### "Worker v2.1.0 analyzed export hash `sha256:…` → `sha256:…`; verified by CI job 8842"

- **Fit:** `Attested Computation` (step 2).
- **Not:** `Claim` alone — attestation fields are the point; not `Procedure`.

### "Gradient descent minimizes loss by…"

- **Fit:** `Concept` (step 1).
- **Not:** Attested Computation — algorithm description, no executed run.

### Recurring "Initiative" objects with their own draft→approved→retired workflow and query filters

- **Fit:** new type only if `Decision` / `Concept` lifecycle truly cannot express
  the workflow (step 4).
- **Not:** profile on `Concept` if query must treat initiatives as a first-class
  lifecycle family.
