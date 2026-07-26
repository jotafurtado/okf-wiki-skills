from pathlib import Path
from importlib.machinery import SourceFileLoader

validator = SourceFileLoader("validator", "skills/okf-wiki-lint/scripts/validate_governance.py").load_module()
def test_frontmatter_accepts_lists_and_rejects_blocks(tmp_path):
    good = tmp_path / "good.md"; good.write_text("---\ntype: Concept\ntags: [one, two]\n---\n")
    assert validator.frontmatter(good)[1]
    bad = tmp_path / "bad.md"; bad.write_text("---\ntype: |\n  multiline\n---\n")
    assert validator.frontmatter(bad)[2]

def test_frontmatter_reads_two_level_mapping(tmp_path):
    nested = tmp_path / "nested.md"
    nested.write_text("---\nconversion:\n  tool: markitdown\n  version: 1\n---\n")
    data, valid, unsupported = validator.frontmatter(nested)
    assert valid and not unsupported
    assert data["conversion"] == {"tool": "markitdown", "version": "1"}
