from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

import yaml

INTERPRETER_ROOT = Path(__file__).resolve().parents[2]
VOCAB_PATH = INTERPRETER_ROOT / "config" / "vocab.yaml"


def export_engine_vocab() -> dict[str, Any]:
    """Read engine vocabularies & ID patterns read-only from scripted."""
    from scripted.ir import ids as engine_ids
    from scripted.ir import vocab as engine_vocab

    vocab_data: dict[str, Any] = {}
    for attr in dir(engine_vocab):
        if attr.isupper():
            val = getattr(engine_vocab, attr)
            if isinstance(val, (list, tuple, set, frozenset)):
                vocab_data[attr] = sorted(str(x) for x in val)
            elif isinstance(val, dict):
                vocab_data[attr] = val
    patterns = {k: v.pattern for k, v in getattr(engine_ids, "ID_PATTERNS", {}).items()}
    return {"vocab": vocab_data, "id_patterns": patterns}


def sync_vocab(out_path: Path = VOCAB_PATH) -> Path:
    data = export_engine_vocab()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(yaml.safe_dump(data, sort_keys=True), encoding="utf-8")
    return out_path


def run_doctor(base_url: str = "http://localhost:11434") -> dict[str, Any]:
    engine_ok = False
    try:
        import scripted.cli  # noqa: F401
        engine_ok = True
    except ImportError:
        engine_ok = False

    pdfplumber_ok = False
    try:
        import pdfplumber  # noqa: F401
        pdfplumber_ok = True
    except ImportError:
        pdfplumber_ok = False

    ollama_ok = False
    try:
        with urllib.request.urlopen(f"{base_url}/api/tags", timeout=1.5) as resp:
            ollama_ok = resp.status == 200
    except (OSError, ValueError):
        ollama_ok = False

    return {
        "python": sys.version.split()[0],
        "engine_import": engine_ok,
        "pdfplumber": pdfplumber_ok,
        "ollama_reachable": ollama_ok,
        "cloud_env_present": {
            "ANTHROPIC_API_KEY": bool(os.environ.get("ANTHROPIC_API_KEY")),
            "OPENAI_API_KEY": bool(os.environ.get("OPENAI_API_KEY")),
        },
        "vocab_exists": VOCAB_PATH.exists(),
    }


def main_doctor(sync: bool = False) -> int:
    if sync:
        sync_vocab()
    rep = run_doctor()
    print(json.dumps(rep, indent=2))
    return 0 if rep["engine_import"] else 2
