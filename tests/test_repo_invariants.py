from __future__ import annotations
from pathlib import Path
import re


def parse_frontmatter(content: str) -> dict[str, str]:
    assert content.startswith("---\n")
    block = content.split("---\n", 2)[1]
    return {
        key.strip(): raw.strip().strip("\"'")
        for line in block.splitlines()
        if ":" in line
        for key, raw in [line.split(":", 1)]
    }

def test_vendored_validator_is_identical():
    canonical = Path("skills/okf-wiki-lint/scripts/validate_governance.py").read_bytes()
    assert canonical == Path("skills/okf-wiki-setup/scripts/validate_governance.py").read_bytes()
    assert canonical == Path("skills/okf-wiki-ingest/scripts/validate_governance.py").read_bytes()
    assert canonical == Path("skills/okf-wiki-query/scripts/validate_governance.py").read_bytes()

def test_skill_metadata_and_listings():
    names = []
    skills_dir = Path("skills")
    runtime_dependencies = {
        "okf-wiki-capture": ("MarkItDown",),
        "okf-wiki-ingest": ("Python",),
        "okf-wiki-query": ("Python",),
        "okf-wiki-lint": ("Python",),
        "okf-wiki-setup": ("Python", "Git"),
    }
    for skill in sorted(skills_dir.iterdir()):
        if skill.is_dir():
            skill_md = skill / "SKILL.md"
            discovery_yaml = skill / "agents/openai.yaml"
            assert skill_md.exists(), f"Missing SKILL.md in {skill.name}"
            assert discovery_yaml.exists(), f"Missing openai.yaml in {skill.name}"
            
            content = skill_md.read_text(encoding="utf-8")
            frontmatter = parse_frontmatter(content)
            assert frontmatter.get("name") == skill.name, (
                f"{skill.name} name mismatch in frontmatter: {frontmatter.get('name')}"
            )
            assert frontmatter.get("license") == "Apache-2.0", (
                f"{skill.name} license is not Apache-2.0"
            )
            compatibility = frontmatter.get("compatibility", "")
            for dependency in runtime_dependencies.get(skill.name, ()):
                assert dependency in compatibility, (
                    f"{skill.name} compatibility missing {dependency}"
                )
            if skill.name not in runtime_dependencies:
                assert "compatibility" not in frontmatter, (
                    f"{skill.name} declares compatibility without a runtime dependency"
                )
            description = frontmatter.get("description", "")
            assert len(description) > 20, f"{skill.name} description too short"
            assert "Do NOT use" in description or "never" in description.lower(), (
                f"{skill.name} description missing negative trigger"
            )
            
            discovery = discovery_yaml.read_text(encoding="utf-8")
            assert re.search(r"^interface:\s*$", discovery, re.MULTILINE), (
                f"{skill.name} discovery missing interface"
            )
            for field in ("display_name", "short_description", "default_prompt"):
                assert re.search(
                    rf"^\s+{field}:\s+\S",
                    discovery,
                    re.MULTILINE,
                ), f"{skill.name} discovery missing {field}"
            
            names.append(skill.name)

    readme = Path("README.md").read_text(encoding="utf-8")
    grouping = Path("skills.sh.json").read_text(encoding="utf-8")
    for name in names:
        assert name in readme, f"{name} not in README.md"
        assert name in grouping, f"{name} not in skills.sh.json"

def test_framework_rules_declared():
    for path in (Path("AGENTS.md"), Path("CLAUDE.md")):
        text = path.read_text(encoding="utf-8")
        if text.startswith("@"):
            referenced = path.parent / text[1:].strip()
            text += referenced.read_text(encoding="utf-8")
        assert "English" in text
        assert "agentskills" in text.lower() or "agent skills" in text.lower()

def test_setup_version_is_semantic():
    source = Path("skills/okf-wiki-setup/scripts/okf_setup.py").read_text(encoding="utf-8")
    assert re.search(r'FRAMEWORK_VERSION = "\d+\.\d+\.\d+"', source)
