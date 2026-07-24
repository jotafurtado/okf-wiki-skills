#!/usr/bin/env python3
"""Validate the OKF Wiki framework rules that the base OKF validator does not cover."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def frontmatter(path: Path) -> tuple[dict[str, object], bool]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        return {}, False
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, False

    values: dict[str, object] = {}
    active_list: str | None = None
    for line in lines[1:end]:
        if line.startswith("  - ") and active_list:
            values.setdefault(active_list, []).append(line[4:].strip())
            continue
        active_list = None
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        key, raw_value = key.strip(), raw_value.strip()
        if not raw_value:
            values[key] = []
            active_list = key
        elif raw_value.startswith("[") and raw_value.endswith("]"):
            values[key] = [item.strip() for item in raw_value[1:-1].split(",") if item.strip()]
        else:
            values[key] = raw_value.strip('"')
    return values, True


def local_targets(path: Path, vault_root: Path) -> list[Path]:
    body = path.read_text(encoding="utf-8")
    targets: list[Path] = []
    for target in re.findall(r"(?<!!)\[[^\]]+\]\(([^)]+)\)", body):
        target = target.split("#", 1)[0].strip()
        if not target or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        targets.append((vault_root / target.lstrip("/") if target.startswith("/") else path.parent / target).resolve())
    return targets


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_governance.py <vault>/wiki")
        return 2

    wiki = Path(sys.argv[1]).resolve()
    taxonomy = wiki / "governance" / "taxonomy.md"
    if not taxonomy.exists():
        print(f"ERROR governance taxonomy missing: {taxonomy}")
        return 1

    taxonomy_data, valid = frontmatter(taxonomy)
    allowed = set(taxonomy_data.get("allowed_types", [])) if valid else set()
    if not allowed:
        print("ERROR taxonomy has no allowed_types list")
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    for path in sorted(wiki.rglob("*.md")):
        if path.name in {"index.md", "log.md"}:
            continue
        data, valid = frontmatter(path)
        display = path.relative_to(wiki)
        if not valid:
            errors.append(f"{display}: missing or malformed YAML frontmatter")
            continue
        type_name = data.get("type")
        if not isinstance(type_name, str) or not type_name:
            errors.append(f"{display}: missing type")
        elif type_name not in allowed:
            errors.append(f"{display}: type '{type_name}' is not allowed")
        profile = data.get("profile")
        if isinstance(profile, str) and profile and not (wiki / "governance" / "profiles" / f"{profile}.md").exists():
            errors.append(f"{display}: profile '{profile}' does not exist")
        for target in local_targets(path, wiki.parent):
            if not target.exists():
                errors.append(f"{display}: broken local link to {target}")
        if type_name not in {"Governance", "Source"} and "# Citations" not in path.read_text(encoding="utf-8"):
            warnings.append(f"{display}: no Citations section")

    for item in errors:
        print(f"ERROR {item}")
    for item in warnings:
        print(f"WARN {item}")
    print(f"Checked {len(list(wiki.rglob('*.md')))} Markdown files: {len(errors)} errors, {len(warnings)} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
