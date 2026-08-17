from pathlib import Path

def test_fixture_declarations_exist():
    assert Path("fixtures/synthetic-vault/expected-findings.md").exists()
    assert Path("fixtures/invalid-vault/expected-findings.md").exists()

def test_expected_findings_name_rules_and_paths():
    declared = Path("fixtures/invalid-vault/expected-findings.md").read_text(encoding="utf-8")
    rules = (
        "frontmatter-missing", "frontmatter-unsupported", "type-missing",
        "type-not-allowed", "profile-missing", "source-ref-broken",
        "sources-invalid", "sources-missing", "generated-invalid",
        "verified-invalid", "status-invalid", "stale-after-invalid",
        "origin-not-allowed", "sensitivity-not-allowed",
        "relation-not-allowed", "link-broken", "orphan-concept", "index-gap",
    )
    for rule in rules:
        assert rule in declared

def test_failure_reports_name_attempted_and_unwritten_paths():
    source = Path("skills/okf-wiki-setup/scripts/okf_setup.py").read_text(encoding="utf-8")
    assert "attempted=" in source and "not_written=" in source and ".okf-setup-recovery.jsonl" in source
