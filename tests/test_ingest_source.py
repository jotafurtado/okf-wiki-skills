from __future__ import annotations

import json
import subprocess
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

INGEST = Path("skills/okf-wiki-ingest/scripts/ingest_source.py")
VALIDATE = Path("skills/okf-wiki-lint/scripts/validate_governance.py")
ASSETS = Path("skills/okf-wiki-setup/assets/vault/wiki")
INGEST_SPEC = spec_from_file_location("ingest_source", INGEST)
assert INGEST_SPEC and INGEST_SPEC.loader
ingest_source = module_from_spec(INGEST_SPEC)
INGEST_SPEC.loader.exec_module(ingest_source)


def make_vault(root: Path) -> tuple[Path, str]:
    vault = root / "vault"
    (vault / "wiki/governance").mkdir(parents=True)
    for name in ("taxonomy.md", "policy.md", "link-policy.md"):
        (vault / "wiki/governance" / name).write_bytes((ASSETS / "governance" / name).read_bytes())
    (vault / "wiki/index.md").write_text('---\nokf_version: "0.2"\n---\n\n# Test wiki\n')
    (vault / "wiki/log.md").write_text("# Log\n")
    (vault / "sources/originals").mkdir(parents=True)
    original = vault / "sources/originals/report.md"
    original.write_text("# Report\n\nTraceable claims matter.\n")
    source_id = "sha256:test-source"
    (vault / "sources/manifest.json").write_text(json.dumps({
        "version": 1,
        "sources": [{"id": source_id, "sha256": "test-source", "original_path": "sources/originals/report.md"}],
    }))
    return vault, source_id


def proposal(source_id: str, summary: str = "Traceability connects claims to evidence.", notes: str = "Keep **exactly** this text.\n") -> dict[str, object]:
    source_page = f"""---
type: Source
title: Captured report
description: Source page for the captured report.
tags: [source]
generated: {{ by: okf-wiki-ingest/1, at: 2026-08-16T00:00:00Z }}
captured_source_id: {source_id}
sources:
  - id: raw-report
    resource: ../../sources/originals/report.md
origin: external
sensitivity: private
---

# Summary

The report describes traceability.[^raw-report]

[^raw-report]: [Captured report](../../sources/originals/report.md)
"""
    concept_page = f"""---
type: Concept
title: Traceability
description: Connection from a claim to supporting evidence.
tags: [provenance]
generated: {{ by: okf-wiki-ingest/1, at: 2026-08-16T00:00:00Z }}
sources:
  - id: report
    resource: ../sources/captured-report.md
origin: external
sensitivity: private
---

# Definition

{summary}[^report]

[^report]: [Captured report](../sources/captured-report.md)

# Human Notes

{notes}
"""
    return {
        "source_id": source_id,
        "takeaways": ["Claims need stable attribution.", "Concepts should be updated rather than duplicated.", "Human notes remain operator-owned."],
        "pages": [
            {"path": "sources/captured-report.md", "title": "Captured report", "content": source_page},
            {"path": "concepts/traceability.md", "title": "Traceability", "content": concept_page},
        ],
    }


def run_ingest(vault: Path, proposal_path: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["python3", str(INGEST), "apply", "--vault", str(vault), "--proposal", str(proposal_path), *arguments],
        capture_output=True,
        text=True,
    )



def run_status(vault: Path, source_id: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["python3", str(INGEST), "status", "--vault", str(vault), "--source-id", source_id],
        capture_output=True,
        text=True,
    )

def test_ingest_requires_takeaway_approval_and_records_processing_state(tmp_path):
    vault, source_id = make_vault(tmp_path)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))

    refused = run_ingest(vault, proposal_path)
    assert json.loads(run_status(vault, source_id).stdout)["mode"] == "new"
    assert refused.returncode == 2
    assert not (vault / "wiki/concepts/traceability.md").exists()

    applied = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert applied.returncode == 0, applied.stderr
    assert "concepts/traceability.md" in (vault / "wiki/index.md").read_text()
    state = json.loads((vault / "wiki/ingest-state.json").read_text())
    source_page = vault / "wiki/sources/captured-report.md"
    assert source_page.exists()
    assert "The report describes traceability." in source_page.read_text()
    log = (vault / "wiki/log.md").read_text()
    assert f"Ingested `{source_id}`" in log
    assert any(line.startswith("## ") for line in log.splitlines())
    assert state["sources"][source_id]["pages"] == ["sources/captured-report.md", "concepts/traceability.md"]
    validation = subprocess.run(["python3", str(VALIDATE), str(vault / "wiki"), "--format", "json"], capture_output=True, text=True)
    assert validation.returncode == 0, validation.stdout


def test_reingest_requires_explicit_update_and_preserves_human_notes(tmp_path):
    vault, source_id = make_vault(tmp_path)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))
    assert run_ingest(vault, proposal_path, "--approve-takeaways").returncode == 0
    status = json.loads(run_status(vault, source_id).stdout)
    assert status["mode"] == "update"
    assert status["existing_pages"] == ["sources/captured-report.md", "concepts/traceability.md"]
    concept = vault / "wiki/concepts/traceability.md"
    before = concept.read_text()
    fragmented = proposal(source_id)
    fragmented["pages"] = fragmented["pages"][1:]
    proposal_path.write_text(json.dumps(fragmented))
    assert run_ingest(vault, proposal_path, "--approve-takeaways", "--update").returncode == 2

    proposal_path.write_text(json.dumps(proposal(source_id, summary="Updated traceability definition.", notes="Changed by agent.\n")))
    assert run_ingest(vault, proposal_path, "--approve-takeaways").returncode == 2
    rejected_update = run_ingest(vault, proposal_path, "--approve-takeaways", "--update")
    assert rejected_update.returncode == 2
    assert concept.read_text() == before

    proposal_path.write_text(json.dumps(proposal(source_id, summary="Updated traceability definition.")))
    applied_update = run_ingest(vault, proposal_path, "--approve-takeaways", "--update")
    assert applied_update.returncode == 0, applied_update.stderr
    assert "Updated traceability definition." in concept.read_text()
    assert "Keep **exactly** this text.\n" in concept.read_text()


def test_prelint_rejects_missing_claim_attribution_without_writes(tmp_path):
    vault, source_id = make_vault(tmp_path)
    payload = proposal(source_id)
    payload["pages"][1]["content"] = payload["pages"][1]["content"].replace("[^report]", "")
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(payload))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 2
    assert "attribution" in result.stderr.lower()
    assert not (vault / "wiki/concepts/traceability.md").exists()
    assert not (vault / "wiki/ingest-state.json").exists()


def test_prelint_rejects_taxonomy_and_link_errors(tmp_path):
    vault, source_id = make_vault(tmp_path)
    proposal_path = tmp_path / "proposal.json"

    invalid_type = proposal(source_id)
    invalid_type["pages"][1]["content"] = invalid_type["pages"][1]["content"].replace("type: Concept", "type: Unknown")
    proposal_path.write_text(json.dumps(invalid_type))
    type_result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert type_result.returncode == 2
    assert "type-not-allowed" in type_result.stderr

    broken_link = proposal(source_id)
    broken_link["pages"][1]["content"] = broken_link["pages"][1]["content"].replace(
        "# Human Notes", "# Relations\n\n`supports` [Missing](missing.md).\n\n# Human Notes"
    )
    proposal_path.write_text(json.dumps(broken_link))
    link_result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert link_result.returncode == 2
    assert "link-broken" in link_result.stderr
    assert not (vault / "wiki/ingest-state.json").exists()


def test_initial_ingest_does_not_overwrite_an_unmanaged_page(tmp_path):
    vault, source_id = make_vault(tmp_path)
    existing = vault / "wiki/concepts/traceability.md"
    existing.parent.mkdir(parents=True)
    existing.write_text("operator page\n")
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 2
    assert existing.read_text() == "operator page\n"


def test_ingest_rejects_wiki_parent_symlink_escape(tmp_path):
    vault, source_id = make_vault(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (vault / "wiki/concepts").symlink_to(outside, target_is_directory=True)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 2
    assert not (outside / "traceability.md").exists()


def test_commit_failure_restores_files_and_directories(tmp_path, monkeypatch):
    vault, _source_id = make_vault(tmp_path)
    original_index = (vault / "wiki/index.md").read_bytes()
    real_replace = ingest_source.os.replace
    calls = 0

    def fail_second_replace(source, target):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("disk failure")
        return real_replace(source, target)

    monkeypatch.setattr(ingest_source.os, "replace", fail_second_replace)
    try:
        ingest_source.commit_files(vault, {"concepts/new.md": b"new\n", "index.md": b"changed\n"})
    except OSError:
        pass
    else:
        raise AssertionError("commit ignored a filesystem failure")

    assert (vault / "wiki/index.md").read_bytes() == original_index
    assert not (vault / "wiki/concepts").exists()
    assert not (vault / ingest_source.RECOVERY_DIR).exists()


def test_status_recovers_an_interrupted_commit(tmp_path):
    vault, source_id = make_vault(tmp_path)
    original_index = (vault / "wiki/index.md").read_bytes()
    recovery = vault / ingest_source.RECOVERY_DIR
    (recovery / "backups").mkdir(parents=True)
    (recovery / "backups/0.bin").write_bytes(original_index)
    (recovery / "journal.json").write_text(json.dumps({
        "entries": [{"path": "index.md", "backup": "backups/0.bin"}],
        "created_dirs": [],
    }))
    (vault / "wiki/index.md").write_text("partial commit\n")

    result = run_status(vault, source_id)
    assert result.returncode == 0
    assert (vault / "wiki/index.md").read_bytes() == original_index
    assert not recovery.exists()


def test_new_source_can_explicitly_update_an_existing_concept(tmp_path):
    vault, source_id = make_vault(tmp_path)
    existing = vault / "wiki/concepts/traceability.md"
    existing.parent.mkdir(parents=True)
    existing.write_text(proposal(source_id)["pages"][1]["content"])
    payload = proposal(source_id, summary="Definition extended by the new source.")
    payload["update_paths"] = ["concepts/traceability.md"]
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(payload))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 0, result.stderr
    assert "Definition extended by the new source." in existing.read_text()
    assert "Keep **exactly** this text.\n" in existing.read_text()


def test_ingest_rejects_symlink_to_another_wiki_directory(tmp_path):
    vault, source_id = make_vault(tmp_path)
    actual = vault / "wiki/actual-concepts"
    actual.mkdir()
    (vault / "wiki/concepts").symlink_to(actual, target_is_directory=True)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 2
    assert not (actual / "traceability.md").exists()


def test_reingest_cannot_overwrite_an_unassociated_existing_page(tmp_path):
    vault, source_id = make_vault(tmp_path)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))
    assert run_ingest(vault, proposal_path, "--approve-takeaways").returncode == 0
    operator_page = vault / "wiki/concepts/operator-owned.md"
    operator_page.write_text("operator-owned\n")

    payload = proposal(source_id, summary="Updated definition.")
    extra = dict(payload["pages"][1])
    extra["path"] = "concepts/operator-owned.md"
    extra["title"] = "Operator owned"
    payload["pages"].append(extra)
    payload["update_paths"] = ["concepts/operator-owned.md"]
    proposal_path.write_text(json.dumps(payload))

    result = run_ingest(vault, proposal_path, "--approve-takeaways", "--update")
    assert result.returncode == 2
    assert operator_page.read_text() == "operator-owned\n"


def test_ingest_rejects_source_page_without_capture_identity(tmp_path):
    vault, source_id = make_vault(tmp_path)
    payload = proposal(source_id)
    payload["pages"][0]["content"] = payload["pages"][0]["content"].replace(
        f"captured_source_id: {source_id}\n", ""
    )
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(payload))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 2
    assert "captured_source_id" in result.stderr


def test_ingest_rejects_unrelated_wiki_symlink_before_staging(tmp_path):
    vault, source_id = make_vault(tmp_path)
    outside = tmp_path / "outside-attachment"
    outside.write_text("untouched\n")
    (vault / "wiki/attachment.md").symlink_to(outside)
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(proposal(source_id)))

    result = run_ingest(vault, proposal_path, "--approve-takeaways")
    assert result.returncode == 2
    assert outside.read_text() == "untouched\n"
    assert not (vault / "wiki/concepts/traceability.md").exists()
