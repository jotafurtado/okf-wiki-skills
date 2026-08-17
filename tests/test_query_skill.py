from __future__ import annotations

import json
import subprocess
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

QUERY_SKILL = Path("skills/okf-wiki-query")
SAVE_SYNTHESIS = QUERY_SKILL / "scripts/save_synthesis.py"
VALIDATE = QUERY_SKILL / "scripts/validate_governance.py"
CANONICAL_VALIDATE = Path("skills/okf-wiki-lint/scripts/validate_governance.py")
ASSETS = Path("skills/okf-wiki-setup/assets/vault/wiki")
SAVE_SPEC = spec_from_file_location("save_synthesis", SAVE_SYNTHESIS)
assert SAVE_SPEC and SAVE_SPEC.loader
save_synthesis = module_from_spec(SAVE_SPEC)
SAVE_SPEC.loader.exec_module(save_synthesis)
REQUIRED_REFERENCES = (
    "consumer-guidelines.md",
    "evidence-classes.md",
    "trust-and-staleness.md",
    "cited-answer-examples.md",
    "synthesis-persistence.md",
)
EVIDENCE_CLASSES = (
    "Sourced fact",
    "Interpretation",
    "Contradiction",
    "Inference",
)
SYNTHESIS_PROFILE = Path(
    "skills/okf-wiki-setup/assets/vault/wiki/governance/profiles/synthesis.md"
)


def test_query_references_exist_and_are_non_empty():
    refs = QUERY_SKILL / "references"
    assert refs.is_dir(), "okf-wiki-query references/ directory is missing"
    for name in REQUIRED_REFERENCES:
        path = refs / name
        assert path.is_file(), f"missing reference {name}"
        assert path.stat().st_size > 100, f"reference {name} is empty or too short"


def test_query_skill_documents_v0_2_consumer_contract():
    skill = (QUERY_SKILL / "SKILL.md").read_text(encoding="utf-8")
    synthesis = (QUERY_SKILL / "references/synthesis-persistence.md").read_text(encoding="utf-8")
    for phrase in (
        "permissive consumer",
        "unknown types",
        "evidence classes",
        "references/evidence-classes.md",
        "references/trust-and-staleness.md",
        "Do not offer to save proactively",
        "Never write a query result",
    ):
        assert phrase in skill, f"SKILL.md missing contract phrase: {phrase}"
    for phrase in (
        "Do not offer to save proactively",
        "Show the operator the exact path",
        "--approve-synthesis",
        "Run `okf-wiki-lint`",
    ):
        assert phrase in synthesis, f"synthesis-persistence.md missing contract phrase: {phrase}"
    assert "validate_governance.py" not in synthesis


def test_save_synthesis_vendors_validator_for_standalone_use():
    assert VALIDATE.is_file()
    assert VALIDATE.read_bytes() == CANONICAL_VALIDATE.read_bytes()
    assert save_synthesis.VALIDATOR == SAVE_SYNTHESIS.resolve().parent / "validate_governance.py"


def test_evidence_classes_reference_defines_four_classes():
    text = (QUERY_SKILL / "references/evidence-classes.md").read_text(encoding="utf-8")
    for label in EVIDENCE_CLASSES:
        assert label in text, f"evidence-classes.md missing {label}"


def test_cited_answer_examples_cover_contradiction_and_inference():
    text = (QUERY_SKILL / "references/cited-answer-examples.md").read_text(encoding="utf-8")
    assert "Contradiction" in text
    assert "Inference" in text
    assert "Coverage gaps" in text


def test_query_evals_cover_routing_and_synthesis_gate():
    evals = json.loads((QUERY_SKILL / "evals/evals.json").read_text(encoding="utf-8"))
    outputs = " ".join(entry["expected_output"] for entry in evals)
    assert "okf-wiki-query" in outputs
    assert "okf-wiki-lint" in outputs
    assert "okf-wiki-capture" in outputs
    assert "okf-wiki-ingest" in outputs
    assert "synthesis" in outputs.lower()
    assert "approval" in outputs.lower() or "explicit" in outputs.lower()

    with_files = [entry for entry in evals if entry.get("files")]
    assert with_files, "query evals should include at least one fixture-backed case"
    for entry in with_files:
        for relative in entry["files"]:
            assert Path(relative).is_file(), f"missing query eval fixture: {relative}"

    imperfect = next(
        entry
        for entry in evals
        if entry.get("files")
        and "unknown type" in entry["expected_output"].lower()
        and "broken links" in entry["expected_output"].lower()
        and "trust" in entry["expected_output"].lower()
        and "staleness" in entry["expected_output"].lower()
    )
    assert imperfect["files"], "imperfect wiki eval should attach fixture files"
    assert any("broken.md" in path for path in imperfect["files"])
    assert any("v02-invalid.md" in path for path in imperfect["files"])


def test_governance_evals_cover_classification_and_routing():
    evals = json.loads(
        (Path("skills/okf-wiki-governance/evals/evals.json")).read_text(encoding="utf-8")
    )
    outputs = " ".join(entry["expected_output"] for entry in evals)
    assert "okf-wiki-governance" in outputs
    assert "okf-wiki-setup" in outputs
    assert "okf-wiki-ingest" in outputs
    assert "lightweight profile" in outputs.lower()
    assert "attested computation" in outputs.lower()

    with_files = [entry for entry in evals if entry.get("files")]
    assert with_files, "governance evals should include at least one fixture-backed case"
    for entry in with_files:
        for relative in entry["files"]:
            assert Path(relative).is_file(), f"missing governance eval fixture: {relative}"

    classification = next(
        entry
        for entry in evals
        if entry.get("files")
        and "classification.md" in " ".join(entry["files"])
    )
    assert "okf-wiki-governance" in classification["expected_output"]


def test_synthesis_profile_requires_persistence_guards():
    text = SYNTHESIS_PROFILE.read_text(encoding="utf-8")
    for phrase in (
        "Human Notes",
        "preserve verbatim",
        "explicit operator approval",
        "newest-first dated section",
    ):
        assert phrase in text, f"synthesis profile missing {phrase}"


def test_trust_contract_distinguishes_unknown_signals_from_undetermined_tier():
    skill = (QUERY_SKILL / "SKILL.md").read_text(encoding="utf-8")
    trust = (QUERY_SKILL / "references/trust-and-staleness.md").read_text(
        encoding="utf-8"
    )
    assert "remaining evidence cannot support a tier" in skill
    assert "A missing signal is unknown, not negative" in trust
    for tier in ("Tier A", "Tier B", "Tier C", "Tier D", "Undetermined"):
        assert tier in trust


def test_governance_classification_contract_and_profile_are_v0_2():
    governance = Path("skills/okf-wiki-governance/SKILL.md").read_text(
        encoding="utf-8"
    )
    classification = Path(
        "skills/okf-wiki-governance/references/classification.md"
    ).read_text(encoding="utf-8")
    profile = Path(
        "skills/okf-wiki-governance/references/profile-template.md"
    ).read_text(encoding="utf-8")
    for phrase in (
        "Existing type",
        "Attested Computation",
        "Lightweight profile",
        "New taxonomy type",
    ):
        assert phrase in governance
    for evidence in (
        "Executor",
        "Inputs",
        "Environment",
        "Output",
        "Receipt / attester",
        "Verification status",
        "Recurrent examples",
        "Boundary and non-examples",
        "sanctioned figures",
        "inline SQL",
    ):
        assert evidence in classification
    assert "generated:" in profile
    assert "`sources` entries with stable `id` and `resource`" in profile
    assert "timestamp:" not in profile
    assert "\n- Citations\n" not in profile


def make_vault(root: Path) -> Path:
    vault = root / "vault"
    (vault / "wiki/governance/profiles").mkdir(parents=True)
    for name in ("taxonomy.md", "policy.md", "link-policy.md"):
        (vault / "wiki/governance" / name).write_bytes((ASSETS / "governance" / name).read_bytes())
    (vault / "wiki/governance/profiles/synthesis.md").write_bytes(SYNTHESIS_PROFILE.read_bytes())
    (vault / "wiki/index.md").write_text(
        '---\nokf_version: "0.2"\n---\n\n# Test wiki\n\n'
        "- [Traceability](concepts/traceability.md)\n"
        "- [Report](sources/report.md)\n"
    )
    (vault / "wiki/log.md").write_text("# Log\n")
    report = vault / "wiki/sources/report.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        """---
type: Source
title: Report
description: Supporting report for traceability.
generated: { by: test/1, at: 2026-08-16T00:00:00Z }
sources:
  - id: raw-report
    resource: ../../sources/originals/report.md
origin: external
sensitivity: private
---

# Summary

The report describes traceability.[^raw-report]

[^raw-report]: [Original](../../sources/originals/report.md)
"""
    )
    (vault / "sources/originals").mkdir(parents=True)
    (vault / "sources/originals/report.md").write_text("# Report\n")
    concept = vault / "wiki/concepts/traceability.md"
    concept.parent.mkdir(parents=True, exist_ok=True)
    concept.write_text(
        """---
type: Concept
title: Traceability
description: Connection from a claim to supporting evidence.
status: stable
generated: { by: test/1, at: 2026-08-16T00:00:00Z }
sources:
  - id: report
    resource: ../sources/report.md
origin: external
sensitivity: private
---

# Definition

Traceability connects claims to evidence.[^report]

# Relations

`supports` [Report](../sources/report.md).

[^report]: [Report](../sources/report.md)
"""
    )
    return vault


def synthesis_proposal(
    slug: str = "traceability-comparison",
    summary: str = "Traceability connects claims to evidence across sources.",
    notes: str = "Keep **exactly** this text.\n",
) -> dict[str, object]:
    content = f"""---
type: Concept
profile: synthesis
title: Traceability comparison
description: A synthetic durable conclusion about traceability.
status: draft
generated: {{ by: okf-wiki-query/1, at: 2026-08-16T00:00:00Z }}
sources:
  - id: traceability-note
    resource: ../concepts/traceability.md
origin: ai-assisted
sensitivity: private
---

# Summary

{summary}[^traceability-note]

# Sources compared or synthesized

- [Traceability](../concepts/traceability.md)

# Relations

`supports` [Traceability](../concepts/traceability.md).

# Human Notes

{notes}
[^traceability-note]: [Traceability](../concepts/traceability.md)
"""
    return {"slug": slug, "title": "Traceability comparison", "content": content}


def run_save(vault: Path, proposal_path: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "python3",
            str(SAVE_SYNTHESIS),
            "apply",
            "--vault",
            str(vault),
            "--proposal",
            str(proposal_path),
            *arguments,
        ],
        capture_output=True,
        text=True,
    )


def run_status(vault: Path, slug: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["python3", str(SAVE_SYNTHESIS), "status", "--vault", str(vault), "--slug", slug],
        capture_output=True,
        text=True,
    )


def test_synthesis_requires_approval_and_records_state(tmp_path):
    vault = make_vault(tmp_path)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(synthesis_proposal()))

    refused = run_save(vault, proposal_path)
    assert json.loads(run_status(vault, "traceability-comparison").stdout)["mode"] == "new"
    assert refused.returncode == 2
    assert not (vault / "wiki/synthesis/traceability-comparison.md").exists()

    applied = run_save(vault, proposal_path, "--approve-synthesis")
    assert applied.returncode == 0, applied.stderr
    page = vault / "wiki/synthesis/traceability-comparison.md"
    assert page.exists()
    assert "synthesis/traceability-comparison.md" in (vault / "wiki/index.md").read_text()
    state = json.loads((vault / "wiki/synthesis-state.json").read_text())
    assert state["syntheses"]["traceability-comparison"]["path"] == "synthesis/traceability-comparison.md"
    log = (vault / "wiki/log.md").read_text()
    assert "Saved synthesis `traceability-comparison`" in log
    assert any(line.startswith("## ") for line in log.splitlines())
    validation = subprocess.run(
        ["python3", str(VALIDATE), str(vault / "wiki"), "--format", "json"],
        capture_output=True,
        text=True,
    )
    assert validation.returncode == 0, validation.stdout


def test_resynthesis_requires_explicit_update_and_preserves_human_notes(tmp_path):
    vault = make_vault(tmp_path)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(synthesis_proposal()))
    assert run_save(vault, proposal_path, "--approve-synthesis").returncode == 0
    status = json.loads(run_status(vault, "traceability-comparison").stdout)
    assert status["mode"] == "update"
    assert status["path"] == "synthesis/traceability-comparison.md"
    page = vault / "wiki/synthesis/traceability-comparison.md"
    before = page.read_text()

    proposal_path.write_text(json.dumps(synthesis_proposal(summary="Updated synthesis conclusion.")))
    assert run_save(vault, proposal_path, "--approve-synthesis").returncode == 2

    proposal_path.write_text(
        json.dumps(
            synthesis_proposal(
                summary="Updated synthesis conclusion.",
                notes="Changed by agent.\n",
            )
        )
    )
    rejected = run_save(vault, proposal_path, "--approve-synthesis", "--update")
    assert rejected.returncode == 2
    assert page.read_text() == before

    proposal_path.write_text(json.dumps(synthesis_proposal(summary="Updated synthesis conclusion.")))
    applied = run_save(vault, proposal_path, "--approve-synthesis", "--update")
    assert applied.returncode == 0, applied.stderr
    assert "Updated synthesis conclusion." in page.read_text()
    assert "Keep **exactly** this text.\n" in page.read_text()


def test_prelint_rejects_invalid_v0_2_shape_without_writes(tmp_path):
    vault = make_vault(tmp_path)
    payload = synthesis_proposal()
    payload["content"] = payload["content"].replace(
        "generated:",
        "timestamp: 2026-01-01\nprofile: synthesis\ngenerated:",
    )
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(payload))

    result = run_save(vault, proposal_path, "--approve-synthesis")
    assert result.returncode == 2
    assert "v0.1" in result.stderr
    assert not (vault / "wiki/synthesis/traceability-comparison.md").exists()
    assert not (vault / "wiki/synthesis-state.json").exists()


def test_initial_synthesis_does_not_overwrite_unmanaged_page(tmp_path):
    vault = make_vault(tmp_path)
    existing = vault / "wiki/synthesis/traceability-comparison.md"
    existing.parent.mkdir(parents=True)
    existing.write_text("operator page\n")
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(synthesis_proposal()))

    result = run_save(vault, proposal_path, "--approve-synthesis")
    assert result.returncode == 2
    assert existing.read_text() == "operator page\n"


def test_synthesis_rejects_wiki_parent_symlink_escape(tmp_path):
    vault = make_vault(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (vault / "wiki/synthesis").symlink_to(outside, target_is_directory=True)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(synthesis_proposal()))

    result = run_save(vault, proposal_path, "--approve-synthesis")
    assert result.returncode == 2
    assert not (outside / "traceability-comparison.md").exists()


def test_commit_failure_restores_files_and_directories(tmp_path, monkeypatch):
    vault = make_vault(tmp_path)
    original_index = (vault / "wiki/index.md").read_bytes()
    real_replace = save_synthesis.os.replace
    calls = 0

    def fail_second_replace(source, target):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("disk failure")
        return real_replace(source, target)

    monkeypatch.setattr(save_synthesis.os, "replace", fail_second_replace)
    try:
        save_synthesis.commit_files(vault, {"synthesis/new.md": b"new\n", "index.md": b"changed\n"})
    except OSError:
        pass
    else:
        raise AssertionError("commit ignored a filesystem failure")

    assert (vault / "wiki/index.md").read_bytes() == original_index
    assert not (vault / "wiki/synthesis").exists()
    assert not (vault / save_synthesis.RECOVERY_DIR).exists()


def test_status_recovers_an_interrupted_commit(tmp_path):
    vault = make_vault(tmp_path)
    original_index = (vault / "wiki/index.md").read_bytes()
    recovery = vault / save_synthesis.RECOVERY_DIR
    (recovery / "backups").mkdir(parents=True)
    (recovery / "backups/0.bin").write_bytes(original_index)
    (recovery / "journal.json").write_text(
        json.dumps(
            {
                "entries": [{"path": "index.md", "backup": "backups/0.bin"}],
                "created_dirs": [],
            }
        )
    )
    (vault / "wiki/index.md").write_text("partial commit\n")

    result = run_status(vault, "traceability-comparison")
    assert result.returncode == 0
    assert (vault / "wiki/index.md").read_bytes() == original_index
    assert not recovery.exists()


def test_synthesis_rejects_unrelated_wiki_symlink_before_staging(tmp_path):
    vault = make_vault(tmp_path)
    outside = tmp_path / "outside-attachment"
    outside.write_text("untouched\n")
    (vault / "wiki/attachment.md").symlink_to(outside)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(synthesis_proposal()))

    result = run_save(vault, proposal_path, "--approve-synthesis")
    assert result.returncode == 2
    assert outside.read_text() == "untouched\n"
    assert not (vault / "wiki/synthesis/traceability-comparison.md").exists()


def test_render_log_inserts_newest_first_dated_sections():
    older = save_synthesis.render_log("# Log\n", "2026-08-15", "- oldest")
    newer = save_synthesis.render_log(older, "2026-08-17", "- newest-day")
    assert newer.index("## 2026-08-17") < newer.index("## 2026-08-15")
    middle = save_synthesis.render_log(newer, "2026-08-16", "- middle-day")
    assert middle.index("## 2026-08-17") < middle.index("## 2026-08-16") < middle.index("## 2026-08-15")
    same_day = save_synthesis.render_log(middle, "2026-08-16", "- newest-entry")
    first = same_day.index("- newest-entry")
    second = same_day.index("- middle-day")
    assert first < second


def test_synthesis_log_is_newest_first(tmp_path):
    vault = make_vault(tmp_path)
    (vault / "wiki/log.md").write_text("# Log\n\n## 2026-08-15\n\n- prior entry\n")
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(synthesis_proposal()))
    assert run_save(vault, proposal_path, "--approve-synthesis").returncode == 0
    log = (vault / "wiki/log.md").read_text()
    dates = [line[3:].strip() for line in log.splitlines() if line.startswith("## ")]
    assert dates == sorted(dates, reverse=True)


def test_commit_rejects_symlinked_ancestor_before_creating_recovery(tmp_path):
    vault = make_vault(tmp_path)
    outside = tmp_path / "outside-commit"
    outside.mkdir()
    (vault / "wiki/synthesis").symlink_to(outside, target_is_directory=True)

    try:
        save_synthesis.commit_files(vault, {"synthesis/new.md": b"new\n"})
    except save_synthesis.SynthesisError:
        pass
    else:
        raise AssertionError("commit accepted a symlinked target ancestor")

    assert not (outside / "new.md").exists()
    assert not (vault / save_synthesis.RECOVERY_DIR).exists()
