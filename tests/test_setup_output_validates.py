from __future__ import annotations
import json
import subprocess
from pathlib import Path
from .conftest import answers

SETUP = Path("skills/okf-wiki-setup/scripts/okf_setup.py")
VALIDATE = Path("skills/okf-wiki-lint/scripts/validate_governance.py")


def test_generated_vault_validates(tmp_path):
    vault = tmp_path / "new-vault"
    plan = tmp_path / "plan.json"
    subprocess.run(
        ["python3", str(SETUP), "plan", "--vault", str(vault), "--answers", str(answers(tmp_path)), "--format", "json"],
        check=True,
        stdout=plan.open("w"),
    )
    subprocess.run(
        ["python3", str(SETUP), "apply", "--vault", str(vault), "--plan", str(plan), "--initialize-git"],
        check=True,
    )
    result = subprocess.run(
        ["python3", str(VALIDATE), str(vault / "wiki"), "--format", "json"],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert (vault / "wiki/index.md").read_text().endswith("# Test\n")
    assert "Attested Computation" in (vault / "wiki/governance/taxonomy.md").read_text()
    synthesis_profile = (vault / "wiki/governance/profiles/synthesis.md").read_text()
    assert "# Required fields" in synthesis_profile
    assert "# Required sections" in synthesis_profile
    assert json.loads(result.stdout)["summary"]["error"] == 0
    for directory in (
        "sources/originals",
        "sources/captures",
        "sources/sessions",
        "outputs",
        "wiki/concepts",
        "wiki/sources",
        "wiki/synthesis",
    ):
        assert (vault / directory).is_dir()
