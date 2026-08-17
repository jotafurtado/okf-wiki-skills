from __future__ import annotations
import datetime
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

def test_validator_v02_generated_validation(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    
    # Valid generated
    (wiki / "valid_gen.md").write_text("---\ntype: Concept\ngenerated: { by: agent/1.0, at: '2026-08-17T00:00:00Z' }\n---\n# Citations\n")
    # Invalid generated (missing at)
    (wiki / "invalid_gen1.md").write_text("---\ntype: Concept\ngenerated: { by: agent/1.0 }\n---\n# Citations\n")
    # Invalid generated (not a dict)
    (wiki / "invalid_gen2.md").write_text("---\ntype: Concept\ngenerated: 2026-08-17\n---\n# Citations\n")
    # Invalid generated timestamp
    (wiki / "invalid_gen3.md").write_text("---\ntype: Concept\ngenerated: { by: agent/1.0, at: '2026-99-99T00:00:00Z' }\n---\n")
    
    result = subprocess.run(["python3", str(VALIDATE), str(wiki), "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    gen_errors = [f for f in payload["findings"] if f["rule"] == "generated-invalid"]
    assert len(gen_errors) == 3
    assert {e["file"] for e in gen_errors} == {"invalid_gen1.md", "invalid_gen2.md", "invalid_gen3.md"}

def test_validator_v02_verified_validation(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    
    # Valid verified list
    (wiki / "valid_ver.md").write_text("---\ntype: Concept\nverified:\n  - by: human:jota\n    at: '2026-08-17T00:00:00Z'\n---\n")
    # Invalid verified event (missing by)
    (wiki / "invalid_ver1.md").write_text("---\ntype: Concept\nverified:\n  - at: '2026-08-17T00:00:00Z'\n---\n")
    # Invalid verified timestamp
    (wiki / "invalid_ver2.md").write_text("---\ntype: Concept\nverified:\n  - by: human:jota\n    at: '2026-08-17'\n---\n")
    
    result = subprocess.run(["python3", str(VALIDATE), str(wiki), "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    ver_errors = [f for f in payload["findings"] if f["rule"] == "verified-invalid"]
    assert len(ver_errors) == 2
    assert {error["file"] for error in ver_errors} == {"invalid_ver1.md", "invalid_ver2.md"}

def test_validator_v02_status_validation(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    
    (wiki / "draft.md").write_text("---\ntype: Concept\nstatus: draft\n---\n# Citations\n")
    (wiki / "stable.md").write_text("---\ntype: Concept\nstatus: stable\n---\n# Citations\n")
    (wiki / "deprecated.md").write_text("---\ntype: Concept\nstatus: deprecated\n---\n# Citations\n")
    (wiki / "invalid_status.md").write_text("---\ntype: Concept\nstatus: unknown_state\n---\n# Citations\n")
    
    result = subprocess.run(["python3", str(VALIDATE), str(wiki), "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    status_errors = [f for f in payload["findings"] if f["rule"] == "status-invalid"]
    assert len(status_errors) == 1
    assert status_errors[0]["file"] == "invalid_status.md"

def test_validator_v02_stale_after_freshness(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    future = (datetime.date.today() + datetime.timedelta(days=30)).isoformat()
    
    (wiki / "fresh.md").write_text(f"---\ntype: Concept\nstale_after: {future}\n---\n# Citations\n")
    (wiki / "stale.md").write_text(f"---\ntype: Concept\nstale_after: {yesterday}\n---\n# Citations\n")
    (wiki / "bad_date.md").write_text("---\ntype: Concept\nstale_after: not-a-date\n---\n# Citations\n")
    
    result = subprocess.run(["python3", str(VALIDATE), str(wiki), "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    
    stale_warnings = [f for f in payload["findings"] if f["rule"] == "stale-knowledge"]
    assert len(stale_warnings) == 1
    assert stale_warnings[0]["file"] == "stale.md"
    
    bad_date_errors = [f for f in payload["findings"] if f["rule"] == "stale-after-invalid"]
    assert len(bad_date_errors) == 1
    assert bad_date_errors[0]["file"] == "bad_date.md"

def test_validator_v02_structured_sources_validation(tmp_path):
    wiki = tmp_path / "wiki"; governance = wiki / "governance"; governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text("---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n")
    (wiki / "existing_source.md").write_text("---\ntype: Governance\n---\n")
    
    # Valid structured source with resource
    (wiki / "valid_src.md").write_text("---\ntype: Concept\nsources:\n  - id: sec-1\n    resource: existing_source.md\n    title: Section 1\n---\n# Citations\n")
    # Invalid structured source (missing resource)
    (wiki / "missing_res.md").write_text("---\ntype: Concept\nsources:\n  - id: sec-1\n    title: Section 1\n---\n# Citations\n")
    # Broken structured source
    (wiki / "broken_src.md").write_text("---\ntype: Concept\nsources:\n  - id: sec-1\n    resource: nonexistent.md\n---\n# Citations\n")
    
    result = subprocess.run(["python3", str(VALIDATE), str(wiki), "--format", "json"], capture_output=True, text=True)
    payload = json.loads(result.stdout)
    
    src_invalid = [f for f in payload["findings"] if f["rule"] == "sources-invalid"]
    assert len(src_invalid) == 1
    assert src_invalid[0]["file"] == "missing_res.md"
    
    src_broken = [f for f in payload["findings"] if f["rule"] == "source-ref-broken"]
    assert any(f["file"] == "broken_src.md" for f in src_broken)


def test_validator_requires_v02_root_index_version(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "index.md").write_text(
        '---\nokf_version: "0.1"\n---\n\n# Index\n'
    )

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    findings = json.loads(result.stdout)["findings"]

    assert any(finding["rule"] == "okf-version-invalid" for finding in findings)


def test_validator_enforces_reserved_file_shapes(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    nested = wiki / "concepts"
    governance.mkdir(parents=True)
    nested.mkdir()
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "index.md").write_text(
        '---\nokf_version: "0.2"\n---\n\n# Index\n'
    )
    (nested / "index.md").write_text(
        '---\nokf_version: "0.2"\n---\n\n# Concepts\n'
    )
    (wiki / "log.md").write_text("# Log\n\n## August 16\n\n- Updated.\n")

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    rules = {
        finding["rule"]
        for finding in json.loads(result.stdout)["findings"]
    }

    assert "reserved-frontmatter-invalid" in rules
    assert "log-date-invalid" in rules


def test_validator_reports_missing_version_and_unordered_log(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "index.md").write_text("# Index\n")
    (wiki / "log.md").write_text(
        "# Log\n\n## 2026-08-16\n\n- First.\n\n## 2026-08-17\n\n- Second.\n"
    )

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    reserved_findings = {
        (finding["rule"], finding["severity"], finding["detection"], finding["file"])
        for finding in json.loads(result.stdout)["findings"]
        if finding["file"] in {"index.md", "log.md"}
    }

    assert reserved_findings == {
        ("okf-version-missing", "error", "automatic", "index.md"),
        ("log-order-invalid", "error", "automatic", "log.md"),
    }


def test_validator_requires_id_on_structured_sources(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "page.md").write_text(
        "---\n"
        "type: Concept\n"
        "sources:\n"
        "  - resource: https://example.com/source\n"
        "---\n"
    )

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    findings = json.loads(result.stdout)["findings"]

    assert any(finding["rule"] == "sources-invalid" for finding in findings)


def test_stale_after_is_stale_on_the_declared_date(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "page.md").write_text(
        "---\n"
        "type: Concept\n"
        f"stale_after: {datetime.date.today().isoformat()}\n"
        "---\n"
    )

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    findings = json.loads(result.stdout)["findings"]

    assert any(finding["rule"] == "stale-knowledge" for finding in findings)


def test_validator_flags_legacy_v01_shapes(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "page.md").write_text(
        "---\n"
        "type: Concept\n"
        "timestamp: 2026-08-16T00:00:00Z\n"
        "sources: [https://example.com/source]\n"
        "---\n\n"
        "# Citations\n"
    )

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    rules = {
        finding["rule"]
        for finding in json.loads(result.stdout)["findings"]
    }

    assert {"legacy-timestamp", "legacy-citations", "sources-invalid"} <= rules


def test_legacy_citations_requires_an_exact_heading(tmp_path):
    wiki = tmp_path / "wiki"
    governance = wiki / "governance"
    governance.mkdir(parents=True)
    (governance / "taxonomy.md").write_text(
        "---\ntype: Governance\nallowed_types: [Concept, Governance]\n---\n"
    )
    (wiki / "page.md").write_text(
        "---\ntype: Concept\n---\n\n"
        "This prose mentions the # Citations heading without declaring it.\n"
    )

    result = subprocess.run(
        ["python3", str(VALIDATE), str(wiki), "--format", "json"],
        capture_output=True,
        text=True,
    )
    rules = {
        finding["rule"]
        for finding in json.loads(result.stdout)["findings"]
    }

    assert "legacy-citations" not in rules
