#!/usr/bin/env python3
"""Capture immutable OKF Wiki sources with stable identity."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import SplitResult, urlsplit, urlunsplit

MARKITDOWN_VERSION = "0.1.6"
MAX_SOURCE_BYTES = 64 * 1024 * 1024
MANIFEST_VERSION = 1


def canonicalize_url(value: str) -> str:
    parsed = urlsplit(value)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError("canonical URL must use http or https")
    host = parsed.hostname.lower()
    port = parsed.port
    if port and not ((parsed.scheme.lower() == "http" and port == 80) or (parsed.scheme.lower() == "https" and port == 443)):
        host = f"{host}:{port}"
    path = parsed.path or "/"
    return urlunsplit(SplitResult(parsed.scheme.lower(), host, path, parsed.query, ""))


def source_bytes(source: str) -> tuple[bytes, str, str | None]:
    parsed = urlsplit(source)
    if parsed.scheme.lower() in {"http", "https"}:
        canonical_url = canonicalize_url(source)
        request = urllib.request.Request(canonical_url, headers={"User-Agent": "okf-wiki-capture/1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            declared_size = response.headers.get("Content-Length")
            if declared_size and int(declared_size) > MAX_SOURCE_BYTES:
                raise ValueError(f"source exceeds the {MAX_SOURCE_BYTES}-byte limit")
            data = response.read(MAX_SOURCE_BYTES + 1)
        if len(data) > MAX_SOURCE_BYTES:
            raise ValueError(f"source exceeds the {MAX_SOURCE_BYTES}-byte limit")
        name = Path(urlsplit(canonical_url).path).name or "web-source.html"
        return data, name, canonical_url
    path = Path(source).expanduser().resolve()
    file_stat = path.stat()
    if not stat.S_ISREG(file_stat.st_mode):
        raise ValueError("source must be a regular file")
    if file_stat.st_size > MAX_SOURCE_BYTES:
        raise ValueError(f"source exceeds the {MAX_SOURCE_BYTES}-byte limit")
    with path.open("rb") as handle:
        data = handle.read(MAX_SOURCE_BYTES + 1)
    if len(data) > MAX_SOURCE_BYTES:
        raise ValueError(f"source exceeds the {MAX_SOURCE_BYTES}-byte limit")
    return data, path.name, None


def load_manifest(path: Path) -> dict[str, object]:
    if not path.exists():
        return {"version": MANIFEST_VERSION, "sources": []}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("version") != MANIFEST_VERSION or not isinstance(payload.get("sources"), list):
        raise ValueError("source manifest has an unsupported shape")
    return payload


def installed_markitdown_version() -> str:
    return importlib.metadata.version("markitdown")


def slugify(name: str) -> str:
    stem = Path(name).stem
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "source"


def capture(
    vault: Path,
    source: str,
    *,
    canonical_url: str | None = None,
    source_kind: str = "original",
    origin: str = "external",
    sensitivity: str = "private",
    confidence: str = "medium",
    convert: bool = False,
    verification: str = "partial",
) -> tuple[int, dict[str, object]]:
    sources_root = vault.resolve() / "sources"
    manifest_path = sources_root / "manifest.json"
    manifest = load_manifest(manifest_path)
    data, source_name, detected_url = source_bytes(source)
    canonical = canonicalize_url(canonical_url) if canonical_url else detected_url
    sha256 = hashlib.sha256(data).hexdigest()

    for record in manifest["sources"]:
        if isinstance(record, dict) and record.get("sha256") == sha256:
            return 2, {
                "status": "duplicate",
                "sha256": sha256,
                "existing_path": record.get("original_path"),
                "canonical_url": record.get("canonical_url"),
            }

    slug = slugify(source_name)
    suffix = Path(source_name).suffix.lower() or ".bin"
    original_rel = Path("sources/originals") / f"{slug}-{sha256[:12]}{suffix}"
    capture_rel = Path("sources/captures") / f"{slug}-{sha256[:12]}.md" if convert else None
    original_path = vault.resolve() / original_rel
    capture_path = vault.resolve() / capture_rel if capture_rel else None

    conversion = None
    if convert:
        version = installed_markitdown_version()
        if version != MARKITDOWN_VERSION:
            raise RuntimeError(f"MarkItDown {MARKITDOWN_VERSION} is required; found {version}")
        conversion = {
            "tool": "markitdown",
            "version": MARKITDOWN_VERSION,
            "command": f"python -m markitdown {original_rel.as_posix()} -o {capture_rel.as_posix()}",
            "verification": verification,
        }

    record = {
        "id": f"sha256:{sha256}",
        "sha256": sha256,
        "canonical_url": canonical,
        "origin": origin,
        "source_kind": source_kind,
        "confidence": confidence,
        "sensitivity": sensitivity,
        "created": date.today().isoformat(),
        "original_path": original_rel.as_posix(),
        "capture_path": capture_rel.as_posix() if capture_rel else None,
        "conversion": conversion,
    }
    updated = {"version": MANIFEST_VERSION, "sources": [*manifest["sources"], record]}

    sources_root.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".capture-staging-", dir=sources_root))
    created: list[Path] = []
    try:
        staged_original = stage / source_name
        staged_original.write_bytes(data)
        staged_capture = stage / "capture.md"
        if convert:
            command = [sys.executable, "-m", "markitdown", str(staged_original), "-o", str(staged_capture)]
            subprocess.run(command, check=True)
            if not staged_capture.is_file() or not staged_capture.read_text(encoding="utf-8").strip():
                raise RuntimeError("MarkItDown produced an empty capture")

        original_path.parent.mkdir(parents=True, exist_ok=True)
        if original_path.exists() or (capture_path and capture_path.exists()):
            raise FileExistsError("capture target already exists outside the source manifest")
        os.replace(staged_original, original_path)
        created.append(original_path)
        if capture_path:
            capture_path.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staged_capture, capture_path)
            created.append(capture_path)

        staged_manifest = stage / "manifest.json"
        staged_manifest.write_text(json.dumps(updated, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(staged_manifest, manifest_path)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    finally:
        shutil.rmtree(stage, ignore_errors=True)

    return 0, {"status": "captured", **record}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--confidence", choices=("high", "medium", "low"), default="medium")
    parser.add_argument("source")
    parser.add_argument("--vault", required=True)
    parser.add_argument("--canonical-url")
    parser.add_argument("--source-kind", choices=("original", "capture", "transcript", "knowledge-note", "erratum"), default="original")
    parser.add_argument("--origin", choices=("external", "human", "ai-assisted"), default="external")
    parser.add_argument("--sensitivity", choices=("public", "private", "confidential"), default="private")
    parser.add_argument("--convert", action="store_true")
    parser.add_argument("--verification", choices=("reviewed", "partial", "failed"), default="partial")
    args = parser.parse_args()
    try:
        code, result = capture(
            Path(args.vault), args.source,
            confidence=args.confidence,
            canonical_url=args.canonical_url,
            source_kind=args.source_kind,
            origin=args.origin,
            sensitivity=args.sensitivity,
            convert=args.convert,
            verification=args.verification,
        )
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
