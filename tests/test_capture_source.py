from __future__ import annotations

import hashlib
import json
import subprocess
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

SCRIPT = Path("skills/okf-wiki-capture/scripts/capture_source.py")
SPEC = spec_from_file_location("capture_source", SCRIPT)
assert SPEC and SPEC.loader
capture_source = module_from_spec(SPEC)
SPEC.loader.exec_module(capture_source)

def source_snapshot(root: Path) -> dict[str, tuple[bytes, int]]:
    return {
        str(path.relative_to(root)): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in root.rglob("*")
        if path.is_file()
    }


def test_capture_records_stable_identity_and_duplicate_writes_nothing(tmp_path):
    vault = tmp_path / "vault"
    (vault / "wiki").mkdir(parents=True)
    wiki_marker = vault / "wiki/index.md"
    wiki_marker.write_text("wiki remains untouched\n")
    source = tmp_path / "report.txt"
    source.write_bytes(b"stable source bytes\n")

    first = subprocess.run(
        ["python3", str(SCRIPT), str(source), "--vault", str(vault), "--canonical-url", "HTTPS://Example.COM:443/report#section"],
        capture_output=True,
        text=True,
    )
    assert first.returncode == 0
    payload = json.loads(first.stdout)
    expected_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    assert payload["sha256"] == expected_hash
    assert payload["canonical_url"] == "https://example.com/report"
    assert Path(vault / payload["original_path"]).read_bytes() == source.read_bytes()
    assert wiki_marker.read_text() == "wiki remains untouched\n"

    before = source_snapshot(vault / "sources")
    duplicate = subprocess.run(
        ["python3", str(SCRIPT), str(source), "--vault", str(vault)],
        capture_output=True,
        text=True,
    )
    assert duplicate.returncode == 2
    assert json.loads(duplicate.stdout)["status"] == "duplicate"
    assert source_snapshot(vault / "sources") == before


def test_conversion_is_pinned_and_records_verification(tmp_path, monkeypatch):
    vault = tmp_path / "vault"
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"not a real pdf")
    monkeypatch.setattr(capture_source, "installed_markitdown_version", lambda: "0.1.6")

    def fake_converter(command, check):
        assert check is True
        assert command[:3] == [capture_source.sys.executable, "-m", "markitdown"]
        Path(command[-1]).write_text("# Extracted\n", encoding="utf-8")

    monkeypatch.setattr(capture_source.subprocess, "run", fake_converter)
    code, payload = capture_source.capture(
        vault,
        str(source),
        convert=True,
        verification="reviewed",
    )

    assert code == 0
    assert (vault / payload["capture_path"]).read_text() == "# Extracted\n"
    assert payload["conversion"] == {
        "tool": "markitdown",
        "version": "0.1.6",
        "command": f"python -m markitdown {payload['original_path']} -o {payload['capture_path']}",
        "verification": "reviewed",
    }


def test_conversion_rejects_unpinned_markitdown_before_writing(tmp_path, monkeypatch):
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"not a real pdf")
    vault = tmp_path / "vault"
    monkeypatch.setattr(capture_source, "installed_markitdown_version", lambda: "0.1.5")

    try:
        capture_source.capture(vault, str(source), convert=True)
    except RuntimeError as error:
        assert "0.1.6 is required" in str(error)
    else:
        raise AssertionError("capture accepted an unpinned converter")

    assert not (vault / "sources").exists()


def test_conversion_failure_leaves_no_captured_files(tmp_path, monkeypatch):
    source = tmp_path / "paper.pdf"
    source.write_bytes(b"not a real pdf")
    vault = tmp_path / "vault"
    monkeypatch.setattr(capture_source, "installed_markitdown_version", lambda: "0.1.6")
    monkeypatch.setattr(
        capture_source.subprocess,
        "run",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(subprocess.CalledProcessError(1, "markitdown")),
    )

    try:
        capture_source.capture(vault, str(source), convert=True)
    except subprocess.CalledProcessError:
        pass
    else:
        raise AssertionError("capture ignored a converter failure")

    assert source_snapshot(vault / "sources") == {}


def test_web_capture_accepts_case_insensitive_scheme_and_bounds_reads(monkeypatch):
    class Response:
        headers = {}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self, size):
            assert size == capture_source.MAX_SOURCE_BYTES + 1
            return b"web snapshot"

    monkeypatch.setattr(capture_source.urllib.request, "urlopen", lambda request, timeout: Response())
    data, name, canonical_url = capture_source.source_bytes("HTTPS://Example.COM:443/page.html#section")

    assert data == b"web snapshot"
    assert name == "page.html"
    assert canonical_url == "https://example.com/page.html"


def test_local_capture_rejects_non_regular_and_oversized_inputs(tmp_path):
    oversized = tmp_path / "oversized.bin"
    with oversized.open("wb") as handle:
        handle.truncate(capture_source.MAX_SOURCE_BYTES + 1)

    for source, message in ((tmp_path, "regular file"), (oversized, "byte limit")):
        try:
            capture_source.source_bytes(str(source))
        except ValueError as error:
            assert message in str(error)
        else:
            raise AssertionError(f"capture accepted unsafe local input: {source}")


def test_capture_and_ingest_evals_are_paired():
    capture_evals = json.loads(Path("skills/okf-wiki-capture/evals/evals.json").read_text())
    ingest_evals = json.loads(Path("skills/okf-wiki-ingest/evals/evals.json").read_text())

    assert [case["prompt"] for case in capture_evals] == [case["prompt"] for case in ingest_evals]
    assert "Invokes okf-wiki-capture" in capture_evals[0]["expected_output"]
    assert "Does not invoke okf-wiki-ingest" in ingest_evals[0]["expected_output"]
    assert "Does not invoke okf-wiki-capture" in capture_evals[3]["expected_output"]
    assert "Invokes okf-wiki-ingest" in ingest_evals[3]["expected_output"]
