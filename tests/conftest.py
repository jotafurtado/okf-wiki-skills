from __future__ import annotations
import json
from pathlib import Path

def answers(path: Path) -> Path:
    target = path / "answers.json"
    target.write_text(json.dumps({"vault_name":"Test","content_language":"en","default_sensitivity":"private","authorized_providers":[],"retained_types":["Source","Concept","Governance"]}))
    return target
