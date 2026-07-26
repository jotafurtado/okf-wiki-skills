from __future__ import annotations
import subprocess
from pathlib import Path
from .conftest import answers

SETUP = Path("skills/okf-wiki-setup/scripts/okf_setup.py")
VALIDATE = Path("skills/okf-wiki-lint/scripts/validate_governance.py")
def test_generated_vault_validates(tmp_path):
    plan = tmp_path / "plan.json"; subprocess.run(["python3", str(SETUP), "plan", "--vault", str(tmp_path), "--answers", str(answers(tmp_path)), "--format", "json"], check=True, stdout=plan.open("w"))
    subprocess.run(["python3", str(SETUP), "apply", "--vault", str(tmp_path), "--plan", str(plan), "--initialize-git"], check=True)
    assert subprocess.run(["python3", str(VALIDATE), str(tmp_path / "wiki")]).returncode == 0
