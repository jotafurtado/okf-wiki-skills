from __future__ import annotations
import json, subprocess
from pathlib import Path
from importlib.machinery import SourceFileLoader
from .conftest import answers

SCRIPT = Path("skills/okf-wiki-setup/scripts/okf_setup.py")
setup = SourceFileLoader("okf_setup_apply", str(SCRIPT)).load_module()
def test_apply_creates_git_without_commit(tmp_path):
    plan = tmp_path / "plan.json"
    subprocess.run(["python3", str(SCRIPT), "plan", "--vault", str(tmp_path), "--answers", str(answers(tmp_path)), "--format", "json"], check=True, stdout=plan.open("w"))
    subprocess.run(["python3", str(SCRIPT), "apply", "--vault", str(tmp_path), "--plan", str(plan), "--initialize-git"], check=True)
    assert (tmp_path / ".git").exists() and (tmp_path / ".okf-framework.yml").exists()
    assert not subprocess.run(["git", "-C", str(tmp_path), "rev-parse", "--verify", "HEAD"], capture_output=True).returncode == 0

def test_adoption_does_not_overwrite_existing_file(tmp_path):
    existing = tmp_path / "AGENTS.md"; existing.write_text("mine")
    plan = tmp_path / "plan.json"
    subprocess.run(["python3", str(SCRIPT), "plan", "--vault", str(tmp_path), "--answers", str(answers(tmp_path)), "--format", "json"], check=True, stdout=plan.open("w"))
    subprocess.run(["python3", str(SCRIPT), "apply", "--vault", str(tmp_path), "--plan", str(plan), "--initialize-git"], check=True)
    assert existing.read_text() == "mine"

def test_apply_rejects_stale_update_plan(tmp_path):
    plan = {"mode": "update", "requires_git_initialization": False, "state_fingerprint": "stale", "conflicts": [], "updates": [], "answers": {}}
    assert setup.apply(tmp_path, plan, False, []) == 2

def test_malformed_manifest_aborts_without_writes(tmp_path):
    (tmp_path / ".okf-framework.yml").write_text("files:\n  - path: AGENTS.md\n    this is not yaml\n")
    plan = setup.build_plan(tmp_path, None)
    assert plan["mode"] == "abort" and "malformed" in plan["abort_reason"]
    assert setup.apply(tmp_path, plan, False, []) == 2

def test_declining_git_or_update_acceptance_writes_nothing(tmp_path):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    init_plan = {"mode": "init", "requires_git_initialization": True, "answers": values, "conflicts": [], "updates": []}
    assert setup.apply(tmp_path, init_plan, False, []) == 2
    assert list(tmp_path.iterdir()) == []
    (tmp_path / "AGENTS.md").write_text("old\n")
    plan = {"mode": "update", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(tmp_path), "answers": values, "conflicts": [], "updates": ["AGENTS.md"], "creates": []}
    assert setup.apply(tmp_path, plan, False, []) == 2
    assert (tmp_path / "AGENTS.md").read_text() == "old\n"

def test_failed_apply_rolls_back_all_written_files(tmp_path, monkeypatch, capsys):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    plan = {"mode": "init", "requires_git_initialization": False, "answers": values, "conflicts": [], "updates": []}
    monkeypatch.setattr(setup, "manifest_bytes", lambda *_args: (_ for _ in ()).throw(OSError("manifest write failed")))
    assert setup.apply(tmp_path, plan, False, []) == 1
    assert not (tmp_path / "AGENTS.md").exists()
    assert not (tmp_path / ".okf-framework.yml").exists()
    report = capsys.readouterr().err
    assert "rolled back" in report and "attempted=" in report and "not_written=" in report

def test_failed_update_restores_the_customized_file(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    (tmp_path / "AGENTS.md").write_text("before\n")
    plan = {"mode": "update", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(tmp_path), "answers": values, "conflicts": [], "updates": ["AGENTS.md"], "creates": []}
    monkeypatch.setattr(setup, "manifest_bytes", lambda *_args: (_ for _ in ()).throw(OSError("manifest write failed")))
    assert setup.apply(tmp_path, plan, False, [], "all") == 1
    assert (tmp_path / "AGENTS.md").read_text() == "before\n"

def test_conflicts_require_independent_choices(tmp_path):
    (tmp_path / "AGENTS.md").write_text("custom agent\n")
    (tmp_path / "CLAUDE.md").write_text("custom claude\n")
    plan = {"mode": "update", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(tmp_path), "conflicts": [{"path": "AGENTS.md"}, {"path": "CLAUDE.md"}], "updates": [], "answers": {}}
    assert setup.apply(tmp_path, plan, False, ["AGENTS.md=keep"]) == 2
    assert setup.apply(tmp_path, plan, False, ["AGENTS.md=keep", "CLAUDE.md=alongside"]) == 0
    assert (tmp_path / "CLAUDE.md.new.md").exists()
    assert (tmp_path / "AGENTS.md").read_text() == "custom agent\n"
