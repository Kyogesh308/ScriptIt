from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

_ENGINE_SRC = Path(__file__).resolve().parents[3] / "engine" / "src"
if _ENGINE_SRC.exists() and str(_ENGINE_SRC) not in sys.path:
    sys.path.insert(0, str(_ENGINE_SRC))

from screenplay_interpreter.orchestration.doctor import main_doctor


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tsi", description="Traditional Screenplay Interpreter (TSI)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_doc = sub.add_parser("doctor", help="Check environment, engine import, and providers")
    p_doc.add_argument("--sync-vocab", action="store_true", help="Sync config/vocab.yaml from engine")

    args = parser.parse_args(argv)
    if args.cmd == "doctor":
        return main_doctor(sync=args.sync_vocab)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
