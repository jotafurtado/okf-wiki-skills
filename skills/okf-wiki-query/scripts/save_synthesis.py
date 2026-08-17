#!/usr/bin/env python3
"""Apply approved OKF v0.2 synthesis proposals with mechanical preflight checks."""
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

STATE_FILE = "synthesis-state.json"
RECOVERY_DIR = ".okf-synthesis-recovery"
VALIDATOR = Path(__file__).resolve().parent / "validate_governance.py"
REQUIRED_SECTIONS = (
    "Summary",
    "Sources compared or synthesized",
    "Relations",
    "Human Notes",
)
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class SynthesisError(Exception):
    pass


def read_json(path: Path) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SynthesisError(f"{path.name} must contain a JSON object")
    return data


def load_state(vault: Path) -> dict[str, object]:
    path = vault / "wiki" / STATE_FILE
    if not path.exists():
        return {"version": 1, "syntheses": {}}
    state = read_json(path)
    if state.get("version") != 1 or not isinstance(state.get("syntheses"), dict):
        raise SynthesisError("synthesis state has an unsupported shape")
    return state


def render_log(content: str, day: str, entry: str) -> str:
    heading = f"## {day}"
    if re.search(rf"(?m)^{re.escape(heading)}$", content):
        return re.sub(
            rf"(?m)^{re.escape(heading)}\n",
            heading + "\n\n" + entry + "\n",
            content,
            count=1,
        )
    lines = content.rstrip().splitlines()
    title_end = next((index + 1 for index, line in enumerate(lines) if line.startswith("# ")), 0)
    insert_at = len(lines)
    for index, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        section_date = line[3:].strip()
        if day > section_date:
            insert_at = index
            break
    else:
        if not any(line.startswith("## ") for line in lines):
            insert_at = title_end
    lines[insert_at:insert_at] = ["", heading, "", entry]
    return "\n".join(lines) + "\n"


def human_notes(content: str) -> str | None:
    match = re.search(r"(?ms)^# Human Notes[^\n]*\n.*?(?=^# |\Z)", content)
    return match.group(0) if match else None


def require_confined(root: Path, path: Path) -> None:
    lexical_root = root.absolute()
    lexical_path = path.absolute()
    try:
        lexical_path.relative_to(lexical_root)
    except ValueError as error:
        raise SynthesisError(f"path escapes the wiki: {path}") from error
    current = lexical_root
    if current.is_symlink():
        raise SynthesisError(f"wiki root must not be a symlink: {root}")
    relative = lexical_path.relative_to(lexical_root)
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            raise SynthesisError(f"path contains a symlink: {path}")
    if not lexical_path.resolve(strict=False).is_relative_to(lexical_root.resolve()):
        raise SynthesisError(f"path escapes the wiki: {path}")


def synthesis_path(slug: str) -> str:
    if not SLUG_PATTERN.fullmatch(slug):
        raise SynthesisError("slug must use lowercase letters, digits, and hyphens")
    return f"synthesis/{slug}.md"


def validate_content(path: str, title: str, content: str) -> None:
    if not all(isinstance(value, str) and value.strip() for value in (path, title, content)):
        raise SynthesisError("proposal requires slug, title, and content")
    relative = Path(path)
    if relative.is_absolute() or ".." in relative.parts or relative.suffix != ".md" or relative.parts[0] != "synthesis":
        raise SynthesisError(f"page path must stay under wiki/synthesis: {path}")
    if not content.startswith("---\n") or "\n---\n" not in content[4:]:
        raise SynthesisError(f"page has no YAML frontmatter: {path}")
    frontmatter, body = content[4:].split("\n---\n", 1)
    if re.search(r"(?m)^timestamp:", frontmatter) or re.search(r"(?m)^# Citations\s*$", body):
        raise SynthesisError(f"page uses a superseded OKF v0.1 shape: {path}")
    if not re.search(r"(?m)^type:\s*Concept\s*$", frontmatter):
        raise SynthesisError(f"page requires type: Concept: {path}")
    if not re.search(r"(?m)^profile:\s*synthesis\s*$", frontmatter):
        raise SynthesisError(f"page requires profile: synthesis: {path}")
    if not re.search(r"(?m)^generated:\s*", frontmatter):
        raise SynthesisError(f"page requires OKF v0.2 generated metadata: {path}")
    source_ids = re.findall(r"(?m)^\s+- id:\s*([^\s]+)\s*$", frontmatter)
    if not source_ids:
        raise SynthesisError(f"page requires structured provenance sources: {path}")
    for source_id in source_ids:
        marker = f"[^{source_id}]"
        definition = re.search(rf"(?m)^\[\^{re.escape(source_id)}\]:\s+", body)
        if body.count(marker) < 2 or not definition:
            raise SynthesisError(f"missing per-claim attribution for {source_id} in {path}")
    for section in REQUIRED_SECTIONS:
        if not re.search(rf"(?m)^# {re.escape(section)}\s*$", body):
            raise SynthesisError(f"missing required section: {section}")


def validate_proposal(vault: Path, proposal: dict[str, object], update: bool) -> tuple[str, str, str, str, dict[str, object]]:
    slug = proposal.get("slug")
    title = proposal.get("title")
    content = proposal.get("content")
    if not isinstance(slug, str) or not slug:
        raise SynthesisError("proposal requires slug")
    if not isinstance(title, str) or not title.strip():
        raise SynthesisError("proposal requires title")
    if not isinstance(content, str) or not content.strip():
        raise SynthesisError("proposal requires content")

    path = synthesis_path(slug)
    validate_content(path, title, content)

    profile_path = vault / "wiki/governance/profiles/synthesis.md"
    if not profile_path.is_file():
        raise SynthesisError("synthesis profile is missing; use okf-wiki-governance")

    state = load_state(vault)
    records = state["syntheses"]
    wiki = vault / "wiki"
    target = wiki / path
    for protected in (wiki / "index.md", wiki / "log.md", wiki / STATE_FILE, target):
        require_confined(wiki, protected)

    record = records.get(slug) if isinstance(records, dict) else None
    if record and not update:
        raise SynthesisError("synthesis was already saved; rerun with --update to update it")
    if update and not record:
        raise SynthesisError("synthesis has not been saved; remove --update for the initial save")
    if record:
        stored_path = record.get("path") if isinstance(record, dict) else None
        if stored_path != path:
            raise SynthesisError("update must keep the same synthesis path")

    if target.exists():
        if not record:
            raise SynthesisError(f"existing page cannot be overwritten without state: {path}")
        old_notes = human_notes(target.read_text(encoding="utf-8"))
        if old_notes is not None and human_notes(content) != old_notes:
            raise SynthesisError("Human Notes must be preserved verbatim")
    elif record:
        raise SynthesisError(f"saved synthesis page is missing: {path}")

    return slug, path, title, content, state


def render_candidate(
    vault: Path,
    slug: str,
    path: str,
    title: str,
    content: str,
    state: dict[str, object],
    update: bool,
) -> tuple[Path, dict[str, bytes]]:
    wiki = vault / "wiki"
    for candidate in wiki.rglob("*"):
        if candidate.is_symlink():
            raise SynthesisError(f"wiki contains a symlink that cannot be staged safely: {candidate}")
    stage = Path(tempfile.mkdtemp(prefix=".okf-synthesis-", dir=vault))
    try:
        shutil.copytree(wiki, stage, dirs_exist_ok=True, symlinks=True)
        target = stage / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

        index_path = stage / "index.md"
        index = index_path.read_text(encoding="utf-8")
        link = f"- [{title}]({path})"
        if link not in index:
            index = index.rstrip() + "\n\n" + link + "\n"
        index_path.write_text(index, encoding="utf-8")

        now = datetime.now(timezone.utc).isoformat()
        log_path = stage / "log.md"
        action = "Updated" if update else "Saved"
        log_entry = f"- {now} — {action} synthesis `{slug}`: [{title}]({path})"
        log_path.write_text(render_log(log_path.read_text(encoding="utf-8"), now[:10], log_entry), encoding="utf-8")

        state["syntheses"][slug] = {"path": path, "saved_at": now}
        state_path = stage / STATE_FILE
        state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        if not VALIDATOR.is_file():
            raise SynthesisError("governance validator is missing")
        checked = subprocess.run(
            [sys.executable, str(VALIDATOR), str(stage), "--format", "json"],
            capture_output=True,
            text=True,
        )
        payload = json.loads(checked.stdout)
        findings = payload.get("findings", [])
        blocking = [
            item for item in findings
            if item.get("severity") == "error" or item.get("rule") == "index-gap"
        ]
        if checked.returncode or blocking:
            errors = [f"{item['file']}: {item['rule']}" for item in blocking]
            raise SynthesisError("pre-lint failed: " + ", ".join(errors))

        paths = [path, "index.md", "log.md", STATE_FILE]
        return stage, {relative: (stage / relative).read_bytes() for relative in paths}
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise


def recover_pending(vault: Path) -> None:
    wiki = vault / "wiki"
    recovery = vault / RECOVERY_DIR
    if not recovery.exists():
        return
    if recovery.is_symlink():
        raise SynthesisError("synthesis recovery path must not be a symlink")
    journal_path = recovery / "journal.json"
    if not journal_path.exists():
        shutil.rmtree(recovery)
        return
    journal = read_json(journal_path)
    entries = journal.get("entries", [])
    if not isinstance(entries, list):
        raise SynthesisError("synthesis recovery journal is malformed")
    for entry in reversed(entries):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise SynthesisError("synthesis recovery journal is malformed")
        target = wiki / entry["path"]
        require_confined(wiki, target)
        target.with_name(f".{target.name}.synthesis.tmp").unlink(missing_ok=True)
        backup = entry.get("backup")
        if backup:
            backup_path = recovery / str(backup)
            if not backup_path.resolve(strict=False).is_relative_to(recovery.resolve()):
                raise SynthesisError("synthesis recovery backup escapes the recovery directory")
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
    for relative in files:
        require_confined(wiki, wiki / relative)
    recovery = vault / RECOVERY_DIR
    recovery.mkdir()
    entries = []
    created_dirs: list[Path] = []
    for index, relative in enumerate(files):
        target = wiki / relative
        require_confined(wiki, target)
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
            require_confined(wiki, target)
            target.parent.mkdir(parents=True, exist_ok=True)
            staged = target.with_name(f".{target.name}.synthesis.tmp")
            staged.write_bytes(data)
            os.replace(staged, target)
    except BaseException as error:
        try:
            recover_pending(vault)
        except Exception as recovery_error:
            raise SynthesisError(f"synthesis failed and recovery is retained at {recovery}: {recovery_error}") from error
        raise
    shutil.rmtree(recovery)


def status(vault: Path, slug: str) -> dict[str, object]:
    recover_pending(vault)
    synthesis_path(slug)
    record = load_state(vault)["syntheses"].get(slug)
    return {
        "slug": slug,
        "mode": "update" if record else "new",
        "path": record.get("path") if isinstance(record, dict) else None,
    }


def apply(vault: Path, proposal_path: Path, approved: bool, update: bool) -> dict[str, object]:
    recover_pending(vault)
    if not approved:
        raise SynthesisError("operator approval is required before saving a synthesis")
    proposal = read_json(proposal_path)
    slug, path, title, content, state = validate_proposal(vault, proposal, update)
    stage, files = render_candidate(vault, slug, path, title, content, state, update)
    try:
        commit_files(vault, files)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    return {"status": "updated" if update else "saved", "slug": slug, "path": path}


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("--vault", required=True)
    status_parser.add_argument("--slug", required=True)
    apply_parser = subparsers.add_parser("apply")
    apply_parser.add_argument("--vault", required=True)
    apply_parser.add_argument("--proposal", required=True)
    apply_parser.add_argument("--approve-synthesis", action="store_true")
    apply_parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    try:
        result = status(Path(args.vault).resolve(), args.slug) if args.command == "status" else apply(
            Path(args.vault).resolve(), Path(args.proposal).resolve(), args.approve_synthesis, args.update
        )
    except SynthesisError as error:
        print(str(error), file=sys.stderr)
        return 2
    except Exception as error:
        print(f"synthesis failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
