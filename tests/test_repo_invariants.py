from __future__ import annotations
from pathlib import Path

def test_vendored_validator_is_identical():
    assert Path("skills/okf-wiki-lint/scripts/validate_governance.py").read_bytes() == Path("skills/okf-wiki-setup/scripts/validate_governance.py").read_bytes()
def test_skill_metadata_and_listings():
    names=[]
    for skill in Path("skills").iterdir():
        if skill.is_dir():
            assert (skill / "SKILL.md").exists(); assert (skill / "agents/openai.yaml").exists(); names.append(skill.name)
    readme=Path("README.md").read_text(); grouping=Path("skills.sh.json").read_text()
    for name in names: assert name in readme and name in grouping

def test_framework_language_rule_is_declared():
    for path in (Path("AGENTS.md"), Path("CLAUDE.md")):
        assert "English" in path.read_text(encoding="utf-8")

def test_setup_version_is_semantic():
    import re
    source = Path("skills/okf-wiki-setup/scripts/okf_setup.py").read_text()
    assert re.search(r'FRAMEWORK_VERSION = "\d+\.\d+\.\d+"', source)
