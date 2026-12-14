from __future__ import annotations

import json
from pathlib import Path

from scripted.ir.screenplay import ScreenplayIR
from scripted.ir.staging import StagingIR


def export_schemas(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "screenplay_ir.v1.json").write_text(
        json.dumps(ScreenplayIR.model_json_schema(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (out_dir / "staging_ir.v1.json").write_text(
        json.dumps(StagingIR.model_json_schema(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
