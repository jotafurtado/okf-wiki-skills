import os
import json
import shutil
import subprocess
from pathlib import Path
import pytest

def test_installs_the_staged_single_skill(tmp_path):
    if os.environ.get("RUN_SKILLS_INSTALL_TEST") != "1":
        pytest.skip("set RUN_SKILLS_INSTALL_TEST=1 to run the installer integration")
    if not shutil.which("npx"):
        pytest.fail("npx is required for the published-install test")
    project = tmp_path / "project"; project.mkdir()
    source = Path.cwd()
    subprocess.run(["npx", "skills", "add", str(source), "--skill", "okf-wiki-setup", "--copy", "--yes"], cwd=project, check=True)
    installed = project / ".agents/skills/okf-wiki-setup"
    assert (installed / "assets/vault/wiki/governance/policy.md").exists()
    assert (installed / "scripts/validate_governance.py").exists()
    vault = tmp_path / "vault"; vault.mkdir()
    answer_file = tmp_path / "answers.json"
    answer_file.write_text(json.dumps({"vault_name":"Installed","content_language":"en","default_sensitivity":"private","authorized_providers":[],"retained_types":["Source","Concept","Governance"]}))
    result = subprocess.run(["python3", str(installed / "scripts/okf_setup.py"), "plan", "--vault", str(vault), "--answers", str(answer_file), "--format", "json"], capture_output=True, text=True, check=True)
    assert '"mode": "init"' in result.stdout
