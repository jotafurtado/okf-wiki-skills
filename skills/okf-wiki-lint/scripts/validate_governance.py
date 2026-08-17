#!/usr/bin/env python3
"""Read-only OKF governance and v0.2 bundle validator; standard library only."""
from __future__ import annotations
import argparse, datetime, json, re, sys
from pathlib import Path

def split_flow(s: str) -> list[str]:
    parts = []
    current = []
    in_single = False
    in_double = False
    depth = 0
    for char in s:
        if char == "'" and not in_double:
            in_single = not in_single
            current.append(char)
        elif char == '"' and not in_single:
            in_double = not in_double
            current.append(char)
        elif char in "[{" and not in_single and not in_double:
            depth += 1
            current.append(char)
        elif char in "]}" and not in_single and not in_double:
            depth -= 1
            current.append(char)
        elif char == "," and depth == 0 and not in_single and not in_double:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    if current:
        parts.append("".join(current).strip())
    return parts

def value(raw: str):
    raw = raw.split(" #", 1)[0].strip()
    if (raw.startswith('"') and raw.endswith('"')) or (raw.startswith("'") and raw.endswith("'")):
        return raw[1:-1]
    if raw.startswith("[") and raw.endswith("]"):
        return [value(x) for x in split_flow(raw[1:-1]) if x.strip()]
    if raw.startswith("{") and raw.endswith("}"):
        d = {}
        for x in split_flow(raw[1:-1]):
            if ":" in x:
                k, v = x.split(":", 1)
                d[k.strip().strip('"\'')] = value(v)
        return d
    return raw

def frontmatter(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---": return {}, False, False
    try: end = lines.index("---", 1)
    except ValueError: return {}, False, False
    data, active, unsupported = {}, None, False
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"): continue
        if line.startswith("  - ") and active:
            if not isinstance(data.get(active), list): data[active] = []
            rest = line[4:].strip()
            if rest.startswith("{") and rest.endswith("}"):
                data[active].append(value(rest))
            elif (": " in rest or rest.endswith(":")) and not (rest.startswith("[") or rest.startswith('"') or rest.startswith("'")):
                k, v = (x.strip() for x in rest.split(":", 1))
                data[active].append({k.strip('"\'') : value(v)})
            else:
                data[active].append(value(rest))
            continue
        if line.startswith("    ") and active and isinstance(data.get(active), list) and data[active] and isinstance(data[active][-1], dict) and (": " in line or line.strip().endswith(":")):
            k, v = (x.strip() for x in line.split(":", 1))
            data[active][-1][k.strip('"\'')] = value(v)
            continue
        if line.startswith("  ") and active and (": " in line or line.strip().endswith(":")):
            key, raw = (x.strip() for x in line.split(":", 1))
            if not isinstance(data.get(active), dict): data[active] = {}
            data[active][key] = value(raw); continue
        if line.startswith((" ", "\t")): unsupported = True; continue
        if ":" not in line: unsupported = True; continue
        key, raw = (x.strip() for x in line.split(":", 1))
        data[key] = {} if not raw else value(raw)
        active = key if not raw else None
        if raw.startswith(("|", ">", "&", "*")): unsupported = True
    return data, True, unsupported

def finding(rule, severity, file, message, suggestion):
    return {"rule": rule, "severity": severity, "detection": "automatic", "file": file, "message": message, "suggestion": suggestion}

def is_iso_datetime(raw):
    text = str(raw)
    if "T" not in text:
        return False
    try:
        datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False

def links(path, root):
    result = []
    for target in re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
        target = target.split("#", 1)[0].strip()
        if target and not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            result.append((root / target.lstrip("/") if target.startswith("/") else path.parent / target).resolve())
    return result

def reserved_findings(path: Path, root: Path, data, valid: bool, unsupported: bool):
    rel = str(path.relative_to(root))
    found = []
    if path.name == "index.md":
        if path == root / "index.md":
            if not valid:
                found.append(finding("okf-version-missing", "error", rel, "Bundle root index has no OKF version", 'Add frontmatter containing only okf_version: "0.2".'))
            else:
                if unsupported or set(data) != {"okf_version"}:
                    found.append(finding("reserved-frontmatter-invalid", "error", rel, "Bundle root index has invalid frontmatter", "Keep only the okf_version key."))
                if data.get("okf_version") != "0.2":
                    found.append(finding("okf-version-invalid", "error", rel, "Bundle root index does not target OKF v0.2", 'Set okf_version: "0.2".'))
        elif valid:
            found.append(finding("reserved-frontmatter-invalid", "error", rel, "Nested index must not have frontmatter", "Remove frontmatter from this reserved file."))
        return found

    if valid:
        found.append(finding("reserved-frontmatter-invalid", "error", rel, "Log file must not have frontmatter", "Remove frontmatter from this reserved file."))
    dates = []
    for heading in re.findall(r"^## (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE):
        try:
            dates.append(datetime.date.fromisoformat(heading))
        except ValueError:
            found.append(finding("log-date-invalid", "error", rel, f"Log heading {heading!r} is not an ISO date", "Use YYYY-MM-DD headings."))
    if dates != sorted(dates, reverse=True):
        found.append(finding("log-order-invalid", "error", rel, "Log dates are not newest first", "Sort date sections in descending order."))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wiki")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    a = ap.parse_args()
    root = Path(a.wiki).resolve()

    tax = root / "governance/taxonomy.md"
    if not tax.exists():
        print("ERROR governance taxonomy missing", file=sys.stderr)
        return 2
    taxd, ok, bad = frontmatter(tax)
    allowed = set(taxd.get("allowed_types", []))
    if not ok or not allowed:
        print("ERROR taxonomy has no readable allowed_types", file=sys.stderr)
        return 2

    policy, _, _ = frontmatter(root / "governance/policy.md") if (root / "governance/policy.md").exists() else ({}, False, False)
    linkpol, _, _ = frontmatter(root / "governance/link-policy.md") if (root / "governance/link-policy.md").exists() else ({}, False, False)
    
    found = []
    pages = list(sorted(root.rglob("*.md")))
    index_path = root / "index.md"
    index_content = index_path.read_text(encoding="utf-8") if index_path.exists() else ""
    inbound = {target for path in pages if path != index_path for target in links(path, root) if target.exists()}

    for path in pages:
        rel = str(path.relative_to(root))
        reserved = path.name in {"index.md", "log.md"}
        data, valid, unsupported = frontmatter(path)

        if reserved:
            found.extend(reserved_findings(path, root, data, valid, unsupported))
            continue
        if not valid:
            found.append(finding("frontmatter-missing", "error", rel, "Missing YAML frontmatter", "Add supported YAML frontmatter."))
            continue
        if unsupported:
            found.append(finding("frontmatter-unsupported", "error", rel, "Unsupported YAML construct", "Use the documented scalar, list, and mapping subset."))

        typ = data.get("type")
        if not typ:
            found.append(finding("type-missing", "error", rel, "Missing type", "Declare a taxonomy type."))
        elif typ not in allowed:
            found.append(finding("type-not-allowed", "error", rel, f"Type {typ!r} is not allowed", "Use allowed_types or govern an extension."))

        profile = data.get("profile")
        if profile and not (root / "governance/profiles" / (str(profile) + ".md")).exists():
            found.append(finding("profile-missing", "error", rel, "Profile is missing", "Create the governed profile."))

        body = path.read_text(encoding="utf-8")
        if "timestamp" in data:
            found.append(finding("legacy-timestamp", "warning", rel, "Legacy timestamp field is superseded in OKF v0.2", "Use generated.at and source-level dates."))
        if re.search(r"(?m)^# Citations\s*$", body):
            found.append(finding("legacy-citations", "warning", rel, "Legacy Citations section is superseded in OKF v0.2", "Use structured sources and per-claim footnotes."))

        if "generated" in data:
            gen = data["generated"]
            if not isinstance(gen, dict) or not gen.get("by") or not is_iso_datetime(gen.get("at")):
                found.append(finding("generated-invalid", "error", rel, "Malformed generated metadata", "Use generated: { by: producer/version, at: ISO-8601 datetime }."))
        if "verified" in data:
            ver = data["verified"]
            items = ver if isinstance(ver, list) else [ver]
            if not items or any(
                not isinstance(item, dict)
                or not item.get("by")
                or not is_iso_datetime(item.get("at"))
                for item in items
            ):
                found.append(finding("verified-invalid", "error", rel, "Malformed verified metadata", "Use verified entries with by and ISO-8601 datetime at values."))

        # v0.2 status validation
        if "status" in data:
            st = data["status"]
            if st not in ("draft", "stable", "deprecated"):
                found.append(finding("status-invalid", "error", rel, f"Invalid status {st!r}", "Use status: draft | stable | deprecated."))

        # v0.2 stale_after freshness validation
        if "stale_after" in data:
            sa = str(data["stale_after"]).strip()
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", sa):
                found.append(finding("stale-after-invalid", "error", rel, f"Invalid stale_after format {sa!r}", "Use YYYY-MM-DD date format."))
            else:
                try:
                    sa_date = datetime.date.fromisoformat(sa)
                    if sa_date <= datetime.date.today():
                        found.append(finding("stale-knowledge", "warning", rel, f"Page is past stale_after date ({sa})", "Review and refresh or deprecate this concept."))
                except ValueError:
                    found.append(finding("stale-after-invalid", "error", rel, f"Invalid stale_after date {sa!r}", "Use valid YYYY-MM-DD date."))

        # Link validation
        for target in links(path, root):
            if not target.exists():
                found.append(finding("link-broken", "error", rel, "Broken local link", "Point to an existing local file."))

        # Sources & provenance validation
        if "sources" in data:
            raw_sources = data["sources"]
            if isinstance(raw_sources, list):
                for source in raw_sources:
                    if isinstance(source, dict):
                        missing = [key for key in ("id", "resource") if not source.get(key)]
                        if missing:
                            found.append(finding("sources-invalid", "error", rel, f"Source entry missing {', '.join(missing)}", "Include stable id and resource values."))
                        res = source.get("resource")
                        if res and not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", str(res)):
                            target = (root / str(res).lstrip("/") if str(res).startswith("/") else path.parent / str(res)).resolve()
                            if not target.exists():
                                found.append(finding("source-ref-broken", "error", rel, "Referenced source is missing", "Correct the sources entry."))
                    elif isinstance(source, str):
                        found.append(finding("sources-invalid", "error", rel, "Source entry uses the legacy path-only shape", "Use a mapping with stable id and resource values."))
                    else:
                        found.append(finding("sources-invalid", "error", rel, "Invalid source entry", "Use string or mapping with resource."))
            else:
                found.append(finding("sources-invalid", "error", rel, "sources must be a list", "Declare sources as a list of entries."))

        # Origin and sensitivity governance policies
        for key, rule, allowed_key in (("origin", "origin-not-allowed", "allowed_origins"), ("sensitivity", "sensitivity-not-allowed", "sensitivity_levels")):
            if allowed_key not in policy:
                found.append(finding("rule-skipped", "information", rel, f"{rule} skipped: {allowed_key} is absent", "Add the governance key."))
            elif data.get(key) and data[key] not in policy[allowed_key]:
                found.append(finding(rule, "error", rel, f"{key} is not allowed", "Use a governed value."))

        # Relations vocabulary policy
        if "allowed_relations" not in linkpol:
            found.append(finding("rule-skipped", "information", rel, "relation-not-allowed skipped: allowed_relations is absent", "Add allowed_relations."))
        elif "# Relations" in path.read_text(encoding="utf-8"):
            section = path.read_text(encoding="utf-8").split("# Relations", 1)[1].split("\n# ", 1)[0]
            for label in re.findall(r"`([^`]+)`", section):
                if label not in linkpol["allowed_relations"]:
                    found.append(finding("relation-not-allowed", "error", rel, f"Relation {label!r} is not allowed", "Use allowed_relations."))

        # Provenance policy
        if typ not in {"Source", "Governance"} and "sources" not in data:
            found.append(finding("sources-missing", "warning", rel, "No provenance sources", "Add structured sources with stable id and resource values."))

        # Orphan concept & Index gap
        if path.parent != root / "governance" and not rel.startswith("governance/") and path.name not in {"index.md", "log.md"}:
            if path.resolve() not in inbound:
                found.append(finding("orphan-concept", "warning", rel, "No inbound relationship", "Link it from a related page."))
            if rel not in index_content:
                found.append(finding("index-gap", "warning", rel, "Not linked from index", "Add it to index.md."))

    if a.format == "json":
        print(json.dumps({"findings": found, "summary": {s: sum(x["severity"] == s for x in found) for s in ("error", "warning", "information")}}, indent=2))
    else:
        for x in found:
            print(f"{x['severity'].upper()} {x['file']}: {x['message']} — {x['suggestion']}")
        print(f"Checked {len(pages)} Markdown files: {sum(x['severity'] == 'error' for x in found)} errors, {sum(x['severity'] == 'warning' for x in found)} warnings.")
    return 1 if any(x["severity"] == "error" for x in found) else 0

if __name__ == "__main__":
    raise SystemExit(main())
