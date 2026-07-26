from __future__ import annotations
import json, subprocess
from pathlib import Path
import pytest
from importlib.machinery import SourceFileLoader
from .conftest import answers

SCRIPT = Path("skills/okf-wiki-setup/scripts/okf_setup.py")
setup = SourceFileLoader("okf_setup", str(SCRIPT)).load_module()
def test_plan_is_read_only(tmp_path):
    answer_path = answers(tmp_path.parent)
    data = subprocess.check_output(["python3", str(SCRIPT), "plan", "--vault", str(tmp_path), "--answers", str(answer_path), "--format", "json"], text=True)
    assert json.loads(data)["mode"] == "init"
    assert not (tmp_path / ".okf-framework.yml").exists()
    assert not (tmp_path / ".git").exists()

def test_adoption_preserves_existing_source(tmp_path):
    source = tmp_path / "sources/notes.md"; source.parent.mkdir(); source.write_text("existing")
    data = subprocess.check_output(["python3", str(SCRIPT), "plan", "--vault", str(tmp_path), "--answers", str(answers(tmp_path)), "--format", "json"], text=True)
    plan = json.loads(data)
    assert plan["mode"] == "adopt" and "sources/notes.md" in plan["untouched"]

def test_manifest_rejects_duplicate_and_escaping_paths(tmp_path):
    (tmp_path / ".okf-framework.yml").write_text("files:\n  - path: ../escape\n  - path: ../escape\n")
    with pytest.raises(ValueError):
        setup.read_manifest(tmp_path)

def test_pruned_taxonomy_is_rendered(tmp_path):
    values = json.loads(Path("tests/data/answers-pruned.json").read_text())
    rendered = setup.render_assets(values)
    assert "Entity" not in rendered["wiki/governance/taxonomy.md"].decode()

def test_missing_managed_file_is_reported(tmp_path):
    manifest = {"answers": {}, "files": [{"path": "AGENTS.md", "sha256": "abc"}]}
    (tmp_path / ".okf-framework.yml").write_text("framework_version: 0.2.0\nanswers:\nfiles:\n  - path: AGENTS.md\n    sha256: abc\n")
    assert setup.build_plan(tmp_path, None)["mode"] == "update"

def test_manifest_vault_with_broken_governance_aborts_before_repair(tmp_path):
    (tmp_path / "wiki/governance").mkdir(parents=True)
    (tmp_path / "wiki/governance/taxonomy.md").write_text("---\ntype: Governance\n---\n")
    (tmp_path / ".okf-framework.yml").write_text("framework_version: 0.2.0\nanswers:\nfiles:\n")
    plan = setup.build_plan(tmp_path, None)
    assert plan["mode"] == "abort" and "validation" in plan["abort_reason"]

def test_plan_reports_unchanged_customized_missing_and_update_states(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    rendered = setup.render_assets(values)
    for path, data in rendered.items():
        target = tmp_path / path; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(data)
    setup.write_manifest(tmp_path, values, rendered)
    (tmp_path / "CLAUDE.md").write_text("custom\n")
    (tmp_path / "wiki/governance/link-policy.md").unlink()
    changed = dict(rendered); changed["AGENTS.md"] = b"new template\n"
    monkeypatch.setattr(setup, "render_assets", lambda _answers: changed)
    plan = setup.build_plan(tmp_path, None)
    assert "AGENTS.md" in plan["updates"]
    assert "CLAUDE.md" in plan["customized"]
    assert "wiki/governance/link-policy.md" in plan["missing"]
    assert "wiki/governance/taxonomy.md" in plan["unchanged"]
