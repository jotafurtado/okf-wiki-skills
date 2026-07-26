from __future__ import annotations
import json
import re
import subprocess
import time
from pathlib import Path

VALIDATE = Path("skills/okf-wiki-lint/scripts/validate_governance.py")
def test_validator_emits_structured_findings():
    result = subprocess.run(["python3", str(VALIDATE), "fixtures/synthetic-vault/wiki", "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert all(set(finding) == {"rule", "severity", "detection", "file", "message", "suggestion"} for finding in payload["findings"])
    assert payload["summary"] == {"error": 0, "warning": 1, "information": 0}

def test_invalid_fixture_exercises_governance_errors():
    result = subprocess.run(["python3", str(VALIDATE), "fixtures/invalid-vault/wiki", "--format", "json"], capture_output=True, text=True)
    assert result.returncode == 1
    actual = {f"{finding['severity']} {finding['rule']} {finding['file']}" for finding in json.loads(result.stdout)["findings"]}
    declared = set(re.findall(r"- `([^`]+)`", Path("fixtures/invalid-vault/expected-findings.md").read_text(encoding="utf-8")))
    assert actual == declared

def test_validator_reports_skipped_rules_when_governance_keys_are_absent(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    (wiki / "page.md").write_text("---\ntype: Concept\norigin: human\nsensitivity: private\n---\n# Citations\n")
    result = subprocess.run(["python3", str(VALIDATE), str(wiki), "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert sum(finding["rule"] == "rule-skipped" for finding in payload["findings"]) == 6

def test_skipped_rule_fixture_declares_its_exact_information_findings():
    result = subprocess.run(["python3", str(VALIDATE), "fixtures/invalid-vault/rule-skipped-wiki", "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    findings = payload["findings"]
    assert len(findings) == 8
    assert sum(finding["rule"] == "rule-skipped" and finding["severity"] == "information" for finding in findings) == 6
    assert {(finding["rule"], finding["severity"], finding["file"]) for finding in findings if finding["rule"] != "rule-skipped"} == {("orphan-concept", "warning", "page.md"), ("index-gap", "warning", "page.md")}

def test_validator_handles_a_thousand_pages_within_budget(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    for index in range(1000):
        (wiki / f"page-{index}.md").write_text("---\ntype: Concept\n---\n# Citations\n")
    start = time.monotonic(); subprocess.run(["python3", str(VALIDATE), str(wiki)], capture_output=True); assert time.monotonic() - start < 5
