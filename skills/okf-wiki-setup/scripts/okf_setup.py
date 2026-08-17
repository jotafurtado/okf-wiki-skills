#!/usr/bin/env python3
"""Deterministic setup for an OKF Wiki vault; standard library only."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import re
from datetime import datetime, timezone
from pathlib import Path

FRAMEWORK_VERSION = "0.2.0"
ASSETS = Path(__file__).resolve().parents[1] / "assets" / "vault"
MANIFEST = ".okf-framework.yml"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def yaml_scalar(value: object) -> str:
    if isinstance(value, list):
        return "[" + ", ".join(str(v) for v in value) + "]"
    return str(value)


def parse_scalar(value: str) -> object:
    value = value.strip().strip('"\'')
    if value.startswith("[") and value.endswith("]"):
        return [v.strip().strip('"\'') for v in value[1:-1].split(",") if v.strip()]
    return value


def read_manifest(vault: Path) -> dict[str, object] | None:
    path = vault / MANIFEST
    if not path.exists():
        return None
    values: dict[str, object] = {"files": [], "answers": {}}
    section = ""
    current: dict[str, object] | None = None
    try:
        for raw in path.read_text(encoding="utf-8").splitlines():
            if not raw or raw.lstrip().startswith("#"):
                continue
            if raw == "files:": section = "files"; current = None; continue
            if raw == "answers:": section = "answers"; current = None; continue
            file_record = raw.startswith("  - ")
            if file_record:
                if section != "files": raise ValueError("manifest has an invalid list")
                current = {}; values["files"].append(current); raw = raw[4:]
            if ":" not in raw: raise ValueError("manifest is malformed")
            if raw.startswith("    ") and not (section == "files" and current is not None):
                raise ValueError("manifest is malformed")
            if raw.startswith("  ") and not raw.startswith("    ") and section != "answers":
                raise ValueError("manifest is malformed")
            if not file_record and not raw.startswith(" ") and section and raw.split(":", 1)[0] not in {"framework_version", "generated"}:
                raise ValueError("manifest is malformed")
            key, value = (x.strip() for x in raw.split(":", 1))
            target = current if section == "files" and current is not None else values["answers"] if section == "answers" else values
            target[key] = parse_scalar(value)
    except (OSError, UnicodeError):
        raise ValueError("manifest is unreadable")
    files = values["files"]
    version = str(values.get("framework_version", ""))
    if version and not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("manifest has an invalid framework version")
    if not isinstance(files, list) or len({str(x.get("path")) for x in files if isinstance(x, dict)}) != len(files):
        raise ValueError("manifest has duplicate paths")
    for item in files:
        if not isinstance(item, dict) or not item.get("path") or Path(str(item["path"])).is_absolute() or ".." in Path(str(item["path"])).parts:
            raise ValueError("manifest has an escaping path")
    return values


def render_assets(answers: dict[str, object]) -> dict[str, bytes]:
    rendered: dict[str, bytes] = {}
    retained = set(answers.get("retained_types", []))
    if retained:
        retained.update({"Source", "Concept", "Governance", "Attested Computation"})
    for source in sorted(ASSETS.rglob("*")):
        if not source.is_file(): continue
        rel = source.relative_to(ASSETS)
        target = ".gitignore" if rel.name == "gitignore.template" else str(rel)
        text = source.read_text(encoding="utf-8")
        text = text.replace("{{vault_name}}", str(answers.get("vault_name", "OKF Wiki")))
        text = text.replace("{{content_language}}", str(answers.get("content_language", "en")))
        text = text.replace("{{default_sensitivity}}", str(answers.get("default_sensitivity", "private")))
        text = text.replace("{{authorized_providers}}", yaml_scalar(answers.get("authorized_providers", [])))
        if rel.as_posix().endswith("taxonomy.md") and retained:
            lines = text.splitlines()
            for index, line in enumerate(lines):
                if line.startswith("allowed_types:"):
                    template_types = parse_scalar(line.split(":", 1)[1])
                    selected = [item for item in template_types if item in retained]
                    lines[index] = "allowed_types: [" + ", ".join(selected) + "]"
                    break
            text = "\n".join(lines) + "\n"
        rendered[target] = text.encode()
    return rendered


def git_required(vault: Path) -> bool:
    return not (vault / ".git").exists()

def state_fingerprint(vault: Path, ignored: Path | None = None, empty: Path | None = None) -> str:
    """Fingerprint every existing file except transient setup state."""
    parts = []
    for path in sorted(vault.rglob("*")):
        if path.is_file() and path != ignored and ".git" not in path.parts and ".okf-setup-staging" not in path.parts:
            data = b"" if path == empty else path.read_bytes()
            parts.append(f"{path.relative_to(vault)}:{digest(data)}")
    return digest("\n".join(parts).encode())


def validate_adoption(vault: Path) -> str | None:
    """Validate a pre-existing framework-shaped folder before proposing writes."""
    wiki = vault / "wiki"
    if not wiki.exists():
        return None
    validator = Path(__file__).with_name("validate_governance.py")
    result = subprocess.run([sys.executable, str(validator), str(wiki), "--format", "json"], capture_output=True, text=True)
    if result.returncode:
        return "existing framework folders failed validation: " + result.stdout.strip()[:500]
    return None


def build_plan(vault: Path, answers: dict[str, object] | None) -> dict[str, object]:
    try: manifest = read_manifest(vault)
    except ValueError as exc: return {"mode": "abort", "vault": str(vault), "abort_reason": str(exc)}
    if manifest is None:
        if answers is None: return {"mode": "abort", "vault": str(vault), "abort_reason": "answers are required"}
        invalid = validate_adoption(vault)
        if invalid: return {"mode": "abort", "vault": str(vault), "abort_reason": invalid}
        rendered = render_assets(answers)
        exists = vault.exists() and any(vault.iterdir())
        creates = [p for p in rendered if not (vault / p).exists()]
        return {"mode": "adopt" if exists else "init", "vault": str(vault), "framework_version": FRAMEWORK_VERSION,
                "answers": answers, "creates": creates, "untouched": [str(p.relative_to(vault)) for p in vault.rglob("*") if p.is_file()],
                "updates": [], "conflicts": [], "requires_git_initialization": git_required(vault), "state_fingerprint": state_fingerprint(vault)}
    invalid = validate_adoption(vault)
    if invalid:
        return {"mode": "abort", "vault": str(vault), "abort_reason": invalid}
    answers = manifest.get("answers", {}) if isinstance(manifest.get("answers"), dict) else {}
    rendered = render_assets(answers)
    files = {str(x["path"]): x for x in manifest.get("files", []) if isinstance(x, dict) and "path" in x}
    updates: list[str] = []; conflicts: list[dict[str, str]] = []; missing: list[str] = []
    unchanged: list[str] = []; customized: list[str] = []
    for path, expected in rendered.items():
        current = vault / path; recorded = str(files.get(path, {}).get("sha256", ""))
        if path not in files:
            if not current.exists():
                missing.append(path)
            else:
                customized.append(path)
            continue
        if not current.exists(): missing.append(path); continue
        now, wanted = digest(current.read_bytes()), digest(expected)
        if now == wanted: unchanged.append(path)
        elif now == recorded and wanted != recorded: updates.append(path)
        elif now != recorded and wanted == recorded: customized.append(path)
        elif now != recorded and wanted != recorded:
            before = current.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            after = expected.decode("utf-8", errors="replace").splitlines(keepends=True)
            conflicts.append({"path": path, "diff": "".join(difflib.unified_diff(before, after, fromfile=path, tofile=f"template/{path}"))})
    mode = "noop" if not updates and not conflicts and not missing else "update"
    return {"mode": mode, "vault": str(vault), "framework_version": FRAMEWORK_VERSION, "installed_version": manifest.get("framework_version"), "answers": answers, "creates": [p for p in rendered if p not in files and not (vault / p).exists()], "updates": updates, "conflicts": conflicts, "missing": missing, "unchanged": unchanged, "customized": customized, "requires_git_initialization": git_required(vault), "state_fingerprint": state_fingerprint(vault)}


def write_manifest(vault: Path, answers: dict[str, object], files: dict[str, bytes]) -> None:
    lines = [f"framework_version: {FRAMEWORK_VERSION}", f"generated: {datetime.now(timezone.utc).isoformat()}", "answers:"]
    for key, value in answers.items(): lines.append(f"  {key}: {yaml_scalar(value)}")
    lines.append("files:")
    for path, data in sorted(files.items()):
        lines += [f"  - path: {path}", f"    sha256: {digest(data)}", f"    template: assets/vault/{path}", "    rendered: true"]
    (vault / MANIFEST).write_text("\n".join(lines) + "\n", encoding="utf-8")


def manifest_bytes(answers: dict[str, object], files: dict[str, bytes | str]) -> bytes:
    lines = [f"framework_version: {FRAMEWORK_VERSION}", f"generated: {datetime.now(timezone.utc).isoformat()}", "answers:"]
    for key, value in answers.items():
        lines.append(f"  {key}: {yaml_scalar(value)}")
    lines.append("files:")
    for path, data in sorted(files.items()):
        sha256 = data if isinstance(data, str) else digest(data)
        lines += [f"  - path: {path}", f"    sha256: {sha256}", f"    template: assets/vault/{path}", "    rendered: true"]
    return ("\n".join(lines) + "\n").encode()


def apply(vault: Path, plan: dict[str, object], initialize_git: bool, choices: list[str], accepted_updates: str | None = None, plan_path: Path | None = None) -> int:
    if plan.get("mode") == "abort": return 2
    if plan.get("requires_git_initialization") and not initialize_git:
        print("Git initialization consent is required", file=sys.stderr); return 2
    if plan.get("mode") in {"init", "adopt", "update"} and not plan.get("state_fingerprint"):
        print("Plan has no state fingerprint; recompute it before applying", file=sys.stderr); return 2
    plan_file = plan_path.resolve() if plan_path else None
    current_fingerprints = {state_fingerprint(vault, ignored=plan_file)}
    if plan_file:
        current_fingerprints.add(state_fingerprint(vault, empty=plan_file))
    if plan.get("state_fingerprint") and plan["state_fingerprint"] not in current_fingerprints:
        print("Plan is stale; recompute it before applying", file=sys.stderr); return 2
    expected_choices = {str(x["path"]) for x in plan.get("conflicts", [])}
    chosen = {x.split("=", 1)[0]: x.split("=", 1)[1] for x in choices if "=" in x}
    if set(chosen) != expected_choices or any(v not in {"keep", "apply", "alongside"} for v in chosen.values()):
        print("Every conflict requires one valid per-path decision", file=sys.stderr); return 2
    updates = {str(path) for path in plan.get("updates", [])}
    accepted = updates if accepted_updates == "all" else set(filter(None, (accepted_updates or "").split(",")))
    if updates and (accepted_updates is None or not accepted <= updates):
        print("Every offered update requires an explicit accepted update list", file=sys.stderr); return 2
    answers = plan.get("answers", {}); rendered = render_assets(answers if isinstance(answers, dict) else {})
    created_vault = not vault.exists()
    if created_vault:
        vault.mkdir(parents=True)
    try:
        stage = Path(tempfile.mkdtemp(prefix=".okf-setup-staging-", dir=vault))
    except Exception as exc:
        if created_vault:
            shutil.rmtree(vault, ignore_errors=True)
        print(f"apply failed before staging: {exc}", file=sys.stderr)
        return 1
    changes: list[tuple[Path, Path | None]] = []; created_git = False; journal = stage / "journal.jsonl"
    created_dirs: list[Path] = []
    completed = False
    recovery_saved = False

    def require_safe_target(path: Path) -> None:
        lexical_vault = vault.absolute()
        lexical_path = path.absolute()
        try:
            relative = lexical_path.relative_to(lexical_vault)
        except ValueError as error:
            raise OSError(f"target escapes vault: {path}") from error
        current = lexical_vault
        if current.is_symlink():
            raise OSError(f"vault must not be a symlink: {vault}")
        for part in relative.parts:
            current /= part
            if current.is_symlink():
                raise OSError(f"target contains a symlink: {path}")
        if not lexical_path.resolve(strict=False).is_relative_to(lexical_vault.resolve()):
            raise OSError(f"target escapes vault: {path}")

    def ensure_parent(path: Path) -> None:
        require_safe_target(path)
        missing = []
        parent = path.parent
        while parent != vault and not parent.exists():
            missing.append(parent); parent = parent.parent
        path.parent.mkdir(parents=True, exist_ok=True)
        created_dirs.extend(reversed(missing))

    def commit(path: Path, data: bytes, label: str) -> None:
        staged = stage / "files" / label
        staged.parent.mkdir(parents=True, exist_ok=True); staged.write_bytes(data)
        ensure_parent(path); existed = path.exists(); backup = path.read_bytes() if existed else None
        backup_path = stage / "backups" / label if existed else None
        if backup_path:
            backup_path.parent.mkdir(parents=True, exist_ok=True); backup_path.write_bytes(backup)
        changes.append((path, backup_path))
        with journal.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"path": str(path.relative_to(vault)), "replaced": existed, "backup_sha256": digest(backup) if backup else None}) + "\n")
        os.replace(staged, path)

    try:
        if plan.get("mode") in {"init", "adopt"}:
            to_write = {path for path in rendered if not (plan.get("mode") == "adopt" and (vault / path).exists())}
        else:
            to_write = set(plan.get("creates", [])) | accepted | {path for path, choice in chosen.items() if choice in {"apply", "alongside"}}
        for path, data in rendered.items():
            if path not in to_write: continue
            target = vault / (path + ".new.md" if path in chosen and chosen[path] == "alongside" else path)
            commit(target, data, path + (".alongside" if target.name.endswith(".new.md") else ""))
        for folder in ("sources/originals", "sources/captures", "sources/sessions", "outputs", "wiki/concepts", "wiki/sources", "wiki/synthesis"):
            folder_path = vault / folder
            if not folder_path.exists(): ensure_parent(folder_path / ".keep")
        if initialize_git and git_required(vault):
            created_git = True
            git_environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
            subprocess.run(["git", "init", "-b", "main", str(vault)], check=True, stdout=subprocess.DEVNULL, env=git_environment)
        managed: dict[str, bytes | str] = {p: d for p, d in rendered.items() if p in to_write}
        if plan.get("mode") == "update":
            existing = read_manifest(vault) or {}
            for item in existing.get("files", []):
                if isinstance(item, dict) and isinstance(item.get("path"), str) and item["path"] not in managed:
                    current = vault / item["path"]
                    if current.exists():
                        managed[item["path"]] = str(item.get("sha256", ""))
        commit(vault / MANIFEST, manifest_bytes(answers if isinstance(answers, dict) else {}, managed), MANIFEST)
        completed = True
    except Exception as exc:
        attempted = [str(path.relative_to(vault)) for path, _ in changes]
        skipped = sorted(set(rendered) - set(to_write))
        rollback_failures = []
        for path, backup_path in reversed(changes):
            try:
                require_safe_target(path)
                if backup_path:
                    restore = backup_path.with_name(backup_path.name + ".restore")
                    restore.write_bytes(backup_path.read_bytes())
                    os.replace(restore, path)
                else:
                    path.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_failures.append(f"{path}: {rollback_error}")
        if created_git: shutil.rmtree(vault / ".git", ignore_errors=True)
        for folder in reversed(created_dirs):
            try: folder.rmdir()
            except OSError: pass
        if rollback_failures:
            recovery_saved = True
            shutil.copy2(journal, vault / ".okf-setup-recovery.jsonl")
            print(f"apply failed; attempted={attempted}; not_written={skipped}; recovery journal saved: {exc}; {'; '.join(rollback_failures)}", file=sys.stderr)
            return 3
        else:
            print(f"apply failed and rolled back: attempted={attempted}; not_written={skipped}; cause={exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        if created_vault and not completed and not recovery_saved:
            shutil.rmtree(vault, ignore_errors=True)
    print("applied")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "plan"):
        p = sub.add_parser(name); p.add_argument("--vault", required=True); p.add_argument("--answers"); p.add_argument("--format", choices=("json", "text"), default="text")
    p = sub.add_parser("apply"); p.add_argument("--vault", required=True); p.add_argument("--plan", required=True); p.add_argument("--initialize-git", action="store_true"); p.add_argument("--accept-updates"); p.add_argument("--conflict", action="append", default=[]); p.add_argument("--format", default="text")
    args = parser.parse_args(); vault = Path(args.vault).resolve()
    if args.command in {"status", "plan"}:
        answers = json.loads(Path(args.answers).read_text()) if getattr(args, "answers", None) else None
        if args.command == "status" and answers is None and not (vault / MANIFEST).exists():
            invalid = validate_adoption(vault)
            plan = {"mode": "abort", "vault": str(vault), "abort_reason": invalid} if invalid else {
                "mode": "adopt" if vault.exists() and any(vault.iterdir()) else "init", "vault": str(vault),
                "framework_version": FRAMEWORK_VERSION, "requires_git_initialization": git_required(vault),
            }
            print(json.dumps(plan, indent=2) if args.format == "json" else plan)
            return 1 if plan.get("mode") == "abort" else 0
        plan = build_plan(vault, answers); print(json.dumps(plan, indent=2) if args.format == "json" else plan)
        return 1 if plan.get("mode") == "abort" else 0
    plan_path = Path(args.plan)
    return apply(vault, json.loads(plan_path.read_text()), args.initialize_git, args.conflict, args.accept_updates, plan_path)


if __name__ == "__main__": raise SystemExit(main())
