#!/usr/bin/env python3
"""Apply approved OKF v0.2 ingest proposals with mechanical preflight checks."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STATE_FILE = "ingest-state.json"
RECOVERY_DIR = ".okf-ingest-recovery"
VALIDATOR = Path(__file__).resolve().parent / "validate_governance.py"


class IngestError(Exception):
    pass


def read_json(path: Path) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise IngestError(f"{path.name} must contain a JSON object")
    return data


def load_state(vault: Path) -> dict[str, object]:
    path = vault / "wiki" / STATE_FILE
    if not path.exists():
        return {"version": 1, "sources": {}}
    state = read_json(path)
    if state.get("version") != 1 or not isinstance(state.get("sources"), dict):
        raise IngestError("ingest state has an unsupported shape")
    return state


def captured_source(vault: Path, source_id: str) -> dict[str, object]:
    manifest = read_json(vault / "sources/manifest.json")
    for source in manifest.get("sources", []):
        if isinstance(source, dict) and source.get("id") == source_id:
            return source
    raise IngestError(f"captured source is not in the manifest: {source_id}")


def render_log(content: str, day: str, entry: str) -> str:
    heading = f"## {day}"
    if re.search(rf"(?m)^{re.escape(heading)}$", content):
        return content.replace(heading + "\n", heading + "\n\n" + entry + "\n", 1)
    lines = content.rstrip().splitlines()
    insert_at = next((index + 1 for index, line in enumerate(lines) if line.startswith("# ")), len(lines))
    lines[insert_at:insert_at] = ["", heading, "", entry]
    return "\n".join(lines) + "\n"


def human_notes(content: str) -> str | None:
    match = re.search(r"(?ms)^# Human Notes[^\n]*\n.*?(?=^# |\Z)", content)
    return match.group(0) if match else None


def require_confined(root: Path, path: Path) -> None:
    lexical_root = root.absolute()
    lexical_path = path.absolute()
    try:
        relative = lexical_path.relative_to(lexical_root)
    except ValueError as error:
        raise IngestError(f"path escapes the wiki: {path}") from error
    current = lexical_root
    if current.is_symlink():
        raise IngestError(f"wiki root must not be a symlink: {root}")
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            raise IngestError(f"path contains a symlink: {path}")
    if not lexical_path.resolve(strict=False).is_relative_to(lexical_root.resolve()):
        raise IngestError(f"path escapes the wiki: {path}")

def validate_page(page: object) -> tuple[str, str, str]:
    if not isinstance(page, dict):
        raise IngestError("every proposal page must be an object")
    path = page.get("path")
    title = page.get("title")
    content = page.get("content")
    if not all(isinstance(value, str) and value.strip() for value in (path, title, content)):
        raise IngestError("every proposal page requires path, title, and content")
    relative = Path(path)
    if relative.is_absolute() or ".." in relative.parts or relative.suffix != ".md" or relative.parts[0] not in {"concepts", "sources"}:
        raise IngestError(f"page path must stay under wiki/concepts or wiki/sources: {path}")
    if not content.startswith("---\n") or "\n---\n" not in content[4:]:
        raise IngestError(f"page has no YAML frontmatter: {path}")
    frontmatter, body = content[4:].split("\n---\n", 1)
    if re.search(r"(?m)^timestamp:", frontmatter) or re.search(r"(?m)^# Citations\s*$", body):
        raise IngestError(f"page uses a superseded OKF v0.1 shape: {path}")
    if not re.search(r"(?m)^generated:\s*", frontmatter):
        raise IngestError(f"page requires OKF v0.2 generated metadata: {path}")
    source_ids = re.findall(r"(?m)^\s+- id:\s*([^\s]+)\s*$", frontmatter)
    if not source_ids:
        raise IngestError(f"page requires structured provenance sources: {path}")
    for source_id in source_ids:
        marker = f"[^{source_id}]"
        definition = re.search(rf"(?m)^\[\^{re.escape(source_id)}\]:\s+", body)
        if body.count(marker) < 2 or not definition:
            raise IngestError(f"missing per-claim attribution for {source_id} in {path}")
    return path, title, content

def validate_proposal(vault: Path, proposal: dict[str, object], update: bool) -> tuple[str, list[tuple[str, str, str]], dict[str, object]]:
    source_id = proposal.get("source_id")
    takeaways = proposal.get("takeaways")
    pages = proposal.get("pages")
    if not isinstance(source_id, str) or not source_id:
        raise IngestError("proposal requires source_id")
    if not isinstance(takeaways, list) or not 3 <= len(takeaways) <= 5 or not all(isinstance(item, str) and item.strip() for item in takeaways):
        raise IngestError("proposal requires three to five non-empty takeaways")
    if not isinstance(pages, list) or not pages:
        raise IngestError("proposal requires at least one page")
    captured_source(vault, source_id)
    normalized = [validate_page(page) for page in pages]
    paths = [path for path, _title, _content in normalized]
    if len(paths) != len(set(paths)):
        raise IngestError("proposal contains duplicate page paths")
    update_paths = proposal.get("update_paths", [])
    if not isinstance(update_paths, list) or not all(isinstance(path, str) for path in update_paths):
        raise IngestError("update_paths must be a list of existing page paths")
    declared_updates = set(update_paths)
    if not declared_updates.issubset(paths):
        raise IngestError("every update_paths entry must also appear in pages")
    source_pages = [(path, content) for path, _title, content in normalized if path.startswith("sources/")]
    if not any(
        re.search(rf"(?m)^captured_source_id:\s*{re.escape(source_id)}\s*$", content)
        for _path, content in source_pages
    ):
        raise IngestError("proposal requires a Source page bound to source_id with captured_source_id")

    state = load_state(vault)
    records = state["sources"]
    wiki = vault / "wiki"
    for protected in (vault / "wiki/index.md", vault / "wiki/log.md", vault / "wiki" / STATE_FILE):
        require_confined(wiki, protected)
    for relative in paths:
        require_confined(wiki, vault / "wiki" / relative)
    prior_paths: set[str] = set()
    existing_record = records.get(source_id) if isinstance(records, dict) else None
    if existing_record and not update:
        raise IngestError("source was already ingested; rerun with --update to update its existing pages")
    if update and not existing_record:
        raise IngestError("source has not been ingested; remove --update for the initial ingest")
    if existing_record and declared_updates:
        raise IngestError("update_paths is only for a new source; re-ingestion may update only state-associated pages")
    if existing_record:
        prior_paths = set(existing_record.get("pages", [])) if isinstance(existing_record, dict) else set()
        if not prior_paths.issubset(paths):
            raise IngestError("update must retain and update the source's existing pages instead of fragmenting them")

    for relative, _title, content in normalized:
        target = vault / "wiki" / relative
        if target.exists():
            if relative not in prior_paths and relative not in declared_updates:
                raise IngestError(f"existing page requires an explicit update_paths entry: {relative}")
            old_notes = human_notes(target.read_text(encoding="utf-8"))
            if old_notes is not None and human_notes(content) != old_notes:
                raise IngestError(f"Human Notes must be preserved verbatim: {relative}")
        elif relative in declared_updates:
            raise IngestError(f"update_paths entry does not exist: {relative}")
    return source_id, normalized, state


def render_candidate(vault: Path, source_id: str, pages: list[tuple[str, str, str]], state: dict[str, object], update: bool) -> tuple[Path, dict[str, bytes]]:
    wiki = vault / "wiki"
    for path in wiki.rglob("*"):
        if path.is_symlink():
            raise IngestError(f"wiki contains a symlink that cannot be staged safely: {path}")
    stage = Path(tempfile.mkdtemp(prefix=".okf-ingest-", dir=vault))
    try:
        shutil.copytree(wiki, stage, dirs_exist_ok=True, symlinks=True)
        index_path = stage / "index.md"
        index = index_path.read_text(encoding="utf-8")
        for relative, title, content in pages:
            target = stage / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            link = f"- [{title}]({relative})"
            if link not in index:
                index = index.rstrip() + "\n\n" + link + "\n"
        index_path.write_text(index, encoding="utf-8")

        now = datetime.now(timezone.utc).isoformat()
        log_path = stage / "log.md"
        action = "Updated" if update else "Ingested"
        log_entry = f"- {now} — {action} `{source_id}`: " + ", ".join(f"[{title}]({path})" for path, title, _content in pages)
        log_path.write_text(render_log(log_path.read_text(encoding="utf-8"), now[:10], log_entry), encoding="utf-8")
        state["sources"][source_id] = {"pages": [path for path, _title, _content in pages], "processed_at": now}
        state_path = stage / STATE_FILE
        state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        if not VALIDATOR.is_file():
            raise IngestError("vendored governance validator is missing")
        checked = subprocess.run([sys.executable, str(VALIDATOR), str(stage), "--format", "json"], capture_output=True, text=True)
        payload = json.loads(checked.stdout)
        findings = payload.get("findings", [])
        blocking = [
            item for item in findings
            if item.get("severity") == "error" or item.get("rule") == "index-gap"
        ]
        if checked.returncode or blocking:
            errors = [f"{item['file']}: {item['rule']}" for item in blocking]
            raise IngestError("pre-lint failed: " + ", ".join(errors))

        paths = [path for path, _title, _content in pages] + ["index.md", "log.md", STATE_FILE]
        return stage, {path: (stage / path).read_bytes() for path in paths}
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise


def recover_pending(vault: Path) -> None:
    wiki = vault / "wiki"
    recovery = vault / RECOVERY_DIR
    if not recovery.exists():
        return
    if recovery.is_symlink():
        raise IngestError("ingest recovery path must not be a symlink")
    journal_path = recovery / "journal.json"
    if not journal_path.exists():
        shutil.rmtree(recovery)
        return
    journal = read_json(journal_path)
    entries = journal.get("entries", [])
    if not isinstance(entries, list):
        raise IngestError("ingest recovery journal is malformed")
    for entry in reversed(entries):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise IngestError("ingest recovery journal is malformed")
        target = wiki / entry["path"]
        require_confined(wiki, target)
        target.with_name(f".{target.name}.ingest.tmp").unlink(missing_ok=True)
        backup = entry.get("backup")
        if backup:
            backup_path = recovery / str(backup)
            if not backup_path.resolve(strict=False).is_relative_to(recovery.resolve()):
                raise IngestError("ingest recovery backup escapes the recovery directory")
            staged = target.with_name(f".{target.name}.restore.tmp")
            staged.write_bytes(backup_path.read_bytes())
            os.replace(staged, target)
        else:
            target.unlink(missing_ok=True)
    for relative in reversed(journal.get("created_dirs", [])):
        directory = wiki / str(relative)
        require_confined(wiki, directory)
        try:
            directory.rmdir()
        except OSError:
            pass
    shutil.rmtree(recovery)


def commit_files(vault: Path, files: dict[str, bytes]) -> None:
    wiki = vault / "wiki"
    recover_pending(vault)
    recovery = vault / RECOVERY_DIR
    recovery.mkdir()
    entries = []
    created_dirs: list[Path] = []
    for index, relative in enumerate(files):
        target = wiki / relative
        missing = []
        parent = target.parent
        while parent != wiki and not parent.exists():
            missing.append(parent)
            parent = parent.parent
        created_dirs.extend(path for path in reversed(missing) if path not in created_dirs)
        backup_name = f"backups/{index}.bin" if target.exists() else None
        if backup_name:
            backup_path = recovery / backup_name
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            backup_path.write_bytes(target.read_bytes())
        entries.append({"path": relative, "backup": backup_name})
    journal = {
        "entries": entries,
        "created_dirs": [str(path.relative_to(wiki)) for path in created_dirs],
    }
    (recovery / "journal.json").write_text(json.dumps(journal, indent=2) + "\n", encoding="utf-8")

    try:
        for relative, data in files.items():
            target = wiki / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            staged = target.with_name(f".{target.name}.ingest.tmp")
            staged.write_bytes(data)
            os.replace(staged, target)
    except BaseException as error:
        try:
            recover_pending(vault)
        except Exception as recovery_error:
            raise IngestError(f"ingest failed and recovery is retained at {recovery}: {recovery_error}") from error
        raise
    shutil.rmtree(recovery)


def status(vault: Path, source_id: str) -> dict[str, object]:
    recover_pending(vault)
    captured_source(vault, source_id)
    record = load_state(vault)["sources"].get(source_id)
    return {"source_id": source_id, "mode": "update" if record else "new", "existing_pages": record.get("pages", []) if isinstance(record, dict) else []}


def apply(vault: Path, proposal_path: Path, approved: bool, update: bool) -> dict[str, object]:
    recover_pending(vault)
    if not approved:
        raise IngestError("operator approval of the presented takeaways is required")
    proposal = read_json(proposal_path)
    source_id, pages, state = validate_proposal(vault, proposal, update)
    stage, files = render_candidate(vault, source_id, pages, state, update)
    try:
        commit_files(vault, files)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    return {"status": "updated" if update else "ingested", "source_id": source_id, "pages": [path for path, _title, _content in pages]}


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("--vault", required=True)
    status_parser.add_argument("--source-id", required=True)
    apply_parser = subparsers.add_parser("apply")
    apply_parser.add_argument("--vault", required=True)
    apply_parser.add_argument("--proposal", required=True)
    apply_parser.add_argument("--approve-takeaways", action="store_true")
    apply_parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    try:
        result = status(Path(args.vault).resolve(), args.source_id) if args.command == "status" else apply(
            Path(args.vault).resolve(), Path(args.proposal).resolve(), args.approve_takeaways, args.update
        )
    except IngestError as error:
        print(str(error), file=sys.stderr)
        return 2
    except Exception as error:
        print(f"ingest failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
