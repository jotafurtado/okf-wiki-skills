#!/usr/bin/env python3
"""Read-only OKF governance validator; standard library only."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

def value(raw: str):
    raw = raw.split(" #", 1)[0].strip().strip('"\'')
    if raw.startswith("[") and raw.endswith("]"): return [x.strip().strip('"\'') for x in raw[1:-1].split(",") if x.strip()]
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
            data[active].append(value(line[4:])); continue
        if line.startswith("  ") and active and ":" in line:
            key, raw = (x.strip() for x in line.split(":", 1))
            if not isinstance(data.get(active), dict): data[active] = {}
            data[active][key] = value(raw); continue
        if line.startswith((" ", "\t")): unsupported = True; continue
        if ":" not in line: unsupported = True; continue
        key, raw = (x.strip() for x in line.split(":", 1)); data[key] = {} if not raw else value(raw); active = key if not raw else None
        if raw.startswith(("|", ">", "&", "*")): unsupported = True
    return data, True, unsupported

def finding(rule, severity, file, message, suggestion): return {"rule":rule,"severity":severity,"detection":"automatic","file":file,"message":message,"suggestion":suggestion}
def links(path, root):
    result=[]
    for target in re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
        target=target.split("#",1)[0].strip()
        if target and not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:",target): result.append((root / target.lstrip("/") if target.startswith("/") else path.parent / target).resolve())
    return result

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("wiki"); ap.add_argument("--format",choices=("text","json"),default="text"); a=ap.parse_args(); root=Path(a.wiki).resolve()
    tax=root/"governance/taxonomy.md"
    if not tax.exists(): print("ERROR governance taxonomy missing",file=sys.stderr); return 2
    taxd,ok,bad=frontmatter(tax); allowed=set(taxd.get("allowed_types",[]))
    if not ok or not allowed: print("ERROR taxonomy has no readable allowed_types",file=sys.stderr); return 2
    policy,_,_=frontmatter(root/"governance/policy.md") if (root/"governance/policy.md").exists() else ({},False,False)
    linkpol,_,_=frontmatter(root/"governance/link-policy.md") if (root/"governance/link-policy.md").exists() else ({},False,False)
    found=[]; pages=list(sorted(root.rglob("*.md"))); index=(root/"index.md").read_text(encoding="utf-8") if (root/"index.md").exists() else ""
    inbound = {target for path in pages if path != root / "index.md" for target in links(path, root) if target.exists()}
    for path in pages:
        rel=str(path.relative_to(root)); reserved=path.parent==root and path.name in {"index.md","log.md"}; data,valid,unsupported=frontmatter(path)
        if not reserved and not valid: found.append(finding("frontmatter-missing","error",rel,"Missing YAML frontmatter","Add supported YAML frontmatter.")); continue
        if unsupported: found.append(finding("frontmatter-unsupported","error",rel,"Unsupported YAML construct","Use the documented scalar, list, and mapping subset."))
        if reserved: continue
        typ=data.get("type")
        if not typ: found.append(finding("type-missing","error",rel,"Missing type","Declare a taxonomy type."))
        elif typ not in allowed: found.append(finding("type-not-allowed","error",rel,f"Type {typ!r} is not allowed","Use allowed_types or govern an extension."))
        profile=data.get("profile")
        if profile and not (root/"governance/profiles"/(str(profile)+".md")).exists(): found.append(finding("profile-missing","error",rel,"Profile is missing","Create the governed profile."))
        for target in links(path,root):
            if not target.exists(): found.append(finding("link-broken","error",rel,"Broken local link","Point to an existing local file."))
        for source in data.get("sources",[]) if isinstance(data.get("sources"),list) else []:
            target = (root / str(source).lstrip("/") if str(source).startswith("/") else path.parent / str(source)).resolve()
            if not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:",str(source)) and not target.exists(): found.append(finding("source-ref-broken","error",rel,"Referenced source is missing","Correct the sources entry."))
        for key, rule, allowed_key in (("origin","origin-not-allowed","allowed_origins"),("sensitivity","sensitivity-not-allowed","sensitivity_levels")):
            if allowed_key not in policy: found.append(finding("rule-skipped","information",rel,f"{rule} skipped: {allowed_key} is absent","Add the governance key."))
            elif data.get(key) and data[key] not in policy[allowed_key]: found.append(finding(rule,"error",rel,f"{key} is not allowed","Use a governed value."))
        if "allowed_relations" not in linkpol: found.append(finding("rule-skipped","information",rel,"relation-not-allowed skipped: allowed_relations is absent","Add allowed_relations."))
        elif "# Relations" in path.read_text(encoding="utf-8"):
            section = path.read_text(encoding="utf-8").split("# Relations",1)[1].split("\n# ", 1)[0]
            for label in re.findall(r"`([^`]+)`", section):
                if label not in linkpol["allowed_relations"]: found.append(finding("relation-not-allowed","error",rel,f"Relation {label!r} is not allowed","Use allowed_relations."))
        if typ not in {"Source","Governance"} and "# Citations" not in path.read_text(encoding="utf-8"): found.append(finding("citations-missing","warning",rel,"No Citations section","Add citations."))
        if path.parent != root/"governance" and not rel.startswith("governance/") and path.name not in {"index.md","log.md"}:
            if path.resolve() not in inbound: found.append(finding("orphan-concept","warning",rel,"No inbound relationship","Link it from a related page."))
            if rel not in index: found.append(finding("index-gap","warning",rel,"Not linked from index","Add it to index.md."))
    if a.format=="json": print(json.dumps({"findings":found,"summary":{s:sum(x["severity"]==s for x in found) for s in ("error","warning","information")}},indent=2))
    else:
        for x in found: print(f"{x['severity'].upper()} {x['file']}: {x['message']} — {x['suggestion']}")
        print(f"Checked {len(pages)} Markdown files: {sum(x['severity']=='error' for x in found)} errors, {sum(x['severity']=='warning' for x in found)} warnings.")
    return 1 if any(x["severity"]=="error" for x in found) else 0
if __name__=="__main__": raise SystemExit(main())
