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


def test_init_rejects_a_stale_plan_without_overwriting(tmp_path):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    vault = tmp_path / "new-vault"
    plan = {
        "mode": "init",
        "requires_git_initialization": False,
        "state_fingerprint": setup.state_fingerprint(vault),
        "answers": values,
        "conflicts": [],
        "updates": [],
    }
    vault.mkdir()
    existing = vault / "AGENTS.md"
    existing.write_text("arrived after planning\n")

    assert setup.apply(vault, plan, False, []) == 2
    assert existing.read_text() == "arrived after planning\n"

def test_failed_apply_rolls_back_all_written_files(tmp_path, monkeypatch, capsys):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    plan = {"mode": "init", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(tmp_path), "answers": values, "conflicts": [], "updates": []}
    monkeypatch.setattr(setup, "manifest_bytes", lambda *_args: (_ for _ in ()).throw(OSError("manifest write failed")))
    assert setup.apply(tmp_path, plan, False, []) == 1
    assert not (tmp_path / "AGENTS.md").exists()
    assert not (tmp_path / ".okf-framework.yml").exists()
    assert not (tmp_path / "sources").exists()
    assert not (tmp_path / "outputs").exists()
    assert not (tmp_path / "wiki").exists()
    report = capsys.readouterr().err
    assert "rolled back" in report and "attempted=" in report and "not_written=" in report


def test_failed_apply_removes_new_vault(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    vault = tmp_path / "new-vault"
    plan = {"mode": "init", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(vault), "answers": values, "conflicts": [], "updates": []}
    monkeypatch.setattr(setup, "manifest_bytes", lambda *_args: (_ for _ in ()).throw(OSError("manifest write failed")))

    assert setup.apply(vault, plan, False, []) == 1
    assert not vault.exists()


def test_staging_failure_removes_new_vault(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    vault = tmp_path / "new-vault"
    plan = {"mode": "init", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(vault), "answers": values, "conflicts": [], "updates": []}
    monkeypatch.setattr(setup.tempfile, "mkdtemp", lambda **_kwargs: (_ for _ in ()).throw(OSError("staging failed")))

    assert setup.apply(vault, plan, False, []) == 1
    assert not vault.exists()


def test_failed_git_initialization_removes_partial_repository(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    existing = tmp_path / "notes.md"
    existing.write_text("keep\n")
    plan = {
        "mode": "adopt",
        "requires_git_initialization": True,
        "state_fingerprint": setup.state_fingerprint(tmp_path),
        "answers": values,
        "conflicts": [],
        "updates": [],
    }

    def fail_git_init(*_args, **_kwargs):
        (tmp_path / ".git").mkdir()
        raise subprocess.CalledProcessError(1, "git init")

    monkeypatch.setattr(setup.subprocess, "run", fail_git_init)

    assert setup.apply(tmp_path, plan, True, []) == 1
    assert existing.read_text() == "keep\n"
    assert not (tmp_path / ".git").exists()

def test_failed_update_restores_the_customized_file(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    (tmp_path / "AGENTS.md").write_text("before\n")
    plan = {"mode": "update", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(tmp_path), "answers": values, "conflicts": [], "updates": ["AGENTS.md"], "creates": []}
    monkeypatch.setattr(setup, "manifest_bytes", lambda *_args: (_ for _ in ()).throw(OSError("manifest write failed")))
    assert setup.apply(tmp_path, plan, False, [], "all") == 1
    assert (tmp_path / "AGENTS.md").read_text() == "before\n"


def test_kept_customization_remains_a_conflict_on_later_updates(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    (tmp_path / ".git").mkdir()
    rendered = setup.render_assets(values)
    for path, data in rendered.items():
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    setup.write_manifest(tmp_path, values, rendered)
    (tmp_path / "AGENTS.md").write_text("custom instructions\n")

    updated = dict(rendered)
    updated["AGENTS.md"] = b"new framework instructions\n"
    monkeypatch.setattr(setup, "render_assets", lambda _answers: updated)
    plan = setup.build_plan(tmp_path, None)
    assert {conflict["path"] for conflict in plan["conflicts"]} == {"AGENTS.md"}
    assert setup.apply(tmp_path, plan, False, ["AGENTS.md=keep"]) == 0

    later = setup.build_plan(tmp_path, None)
    assert "AGENTS.md" not in later["updates"]
    assert {conflict["path"] for conflict in later["conflicts"]} == {"AGENTS.md"}

def test_conflicts_require_independent_choices(tmp_path):
    (tmp_path / "AGENTS.md").write_text("custom agent\n")
    (tmp_path / "CLAUDE.md").write_text("custom claude\n")
    plan = {"mode": "update", "requires_git_initialization": False, "state_fingerprint": setup.state_fingerprint(tmp_path), "conflicts": [{"path": "AGENTS.md"}, {"path": "CLAUDE.md"}], "updates": [], "answers": {}}
    assert setup.apply(tmp_path, plan, False, ["AGENTS.md=keep"]) == 2
    assert setup.apply(tmp_path, plan, False, ["AGENTS.md=keep", "CLAUDE.md=alongside"]) == 0
    assert (tmp_path / "CLAUDE.md.new.md").exists()
    assert (tmp_path / "AGENTS.md").read_text() == "custom agent\n"


def test_apply_rejects_symlinked_managed_target(tmp_path):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    outside = tmp_path.parent / f"{tmp_path.name}-outside.md"
    outside.write_text("operator data\n")
    (tmp_path / "AGENTS.md").symlink_to(outside)
    plan = {
        "mode": "update",
        "requires_git_initialization": False,
        "state_fingerprint": setup.state_fingerprint(tmp_path),
        "answers": values,
        "conflicts": [],
        "updates": ["AGENTS.md"],
        "creates": [],
    }

    assert setup.apply(tmp_path, plan, False, [], "all") == 1
    assert outside.read_text() == "operator data\n"
    assert (tmp_path / "AGENTS.md").is_symlink()


def test_apply_rejects_symlinked_managed_ancestor(tmp_path):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    outside = tmp_path.parent / f"{tmp_path.name}-outside-wiki"
    outside.mkdir()
    (outside / "index.md").write_text("operator index\n")
    (tmp_path / "wiki").symlink_to(outside, target_is_directory=True)
    plan = {
        "mode": "update",
        "requires_git_initialization": False,
        "state_fingerprint": setup.state_fingerprint(tmp_path),
        "answers": values,
        "conflicts": [],
        "updates": ["wiki/index.md"],
        "creates": [],
    }

    assert setup.apply(tmp_path, plan, False, [], "all") == 1
    assert (outside / "index.md").read_text() == "operator index\n"
    assert (tmp_path / "wiki").is_symlink()




def test_atomic_replace_failure_preserves_customized_file(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    managed = tmp_path / "AGENTS.md"
    managed.write_text("operator data\n")
    plan = {
        "mode": "update",
        "requires_git_initialization": False,
        "state_fingerprint": setup.state_fingerprint(tmp_path),
        "answers": values,
        "conflicts": [],
        "updates": ["AGENTS.md"],
        "creates": [],
    }
    real_replace = setup.os.replace
    failed = False

    def fail_first_live_replace(source, target):
        nonlocal failed
        if Path(target) == managed and not failed:
            failed = True
            raise OSError("replace failed")
        return real_replace(source, target)

    monkeypatch.setattr(setup.os, "replace", fail_first_live_replace)
    assert setup.apply(tmp_path, plan, False, [], "all") == 1
    assert managed.read_text() == "operator data\n"


def test_git_init_ignores_external_git_environment(tmp_path, monkeypatch):
    values = json.loads(Path("tests/data/answers-default.json").read_text())
    vault = tmp_path / "vault"
    external_git = tmp_path / "external.git"
    plan = {
        "mode": "init",
        "requires_git_initialization": True,
        "state_fingerprint": setup.state_fingerprint(vault),
        "answers": values,
        "conflicts": [],
        "updates": [],
    }
    monkeypatch.setenv("GIT_DIR", str(external_git))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path))

    assert setup.apply(vault, plan, True, []) == 0
    assert (vault / ".git").is_dir()
    assert not external_git.exists()
