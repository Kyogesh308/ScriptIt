from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from scripted import __version__
from scripted.compile.project_config import ProjectConfig
from scripted.compile.screenplay_ir import build_screenplay_ir
from scripted.compile.staging import compile_staging_ir
from scripted.graph.hashing import compute_node_hash, sha256_canonical
from scripted.ir.schema_export import export_schemas
from scripted.report.roundtrip import (
    render_ambiguity_report,
    render_defaults_report,
    render_requirements_report,
    render_roundtrip_html,
    render_roundtrip_markdown,
)
from scripted.toolchain.doctor import collect_fingerprint
from scripted.validate.catalogue import generate_error_catalogue_md
from scripted.validate.engine import validate_ir


def _compile_text(fountain_text: str, yaml_text: str = "", file_name: str = "screenplay.fountain") -> dict[str, Any]:
    cfg = ProjectConfig.from_yaml(yaml_text) if yaml_text else ProjectConfig()
    sp_ir = build_screenplay_ir(fountain_text, file_name, cfg)
    st_ir = compile_staging_ir(sp_ir, cfg)
    findings = validate_ir(fountain_text.encode("utf-8"), sp_ir, st_ir, cfg)

    sp_hash = sha256_canonical(sp_ir.model_dump(mode="json"))
    st_hash = compute_node_hash(
        "staging_ir",
        [sp_hash],
        {"strict_mode": cfg.strict_mode},
        st_ir.schema_version,
    )
    blocking = [f for f in findings if f.severity == "E"]

    return {
        "screenplay_ir": sp_ir,
        "staging_ir": st_ir,
        "findings": findings,
        "blocking_count": len(blocking),
        "screenplay_ir_hash": sp_hash,
        "staging_ir_hash": st_hash,
    }


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any]:
    method = req.get("method", "")
    params = req.get("params") or {}
    req_id = req.get("id", 1)

    if method == "engine.version":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "engine_version": __version__,
                "schema_version": "staging_ir.v1",
                "syntax_version": "1",
            },
        }

    fountain = str(params.get("fountain", ""))
    project_yaml = str(params.get("project_yaml", ""))

    if method in {"ingest", "compile", "validate"}:
        res = _compile_text(fountain, project_yaml)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "source_sha256": res["screenplay_ir"].source.sha256,
                "screenplay_ir_hash": res["screenplay_ir_hash"],
                "staging_ir_hash": res["staging_ir_hash"],
                "blocking_count": res["blocking_count"],
                "findings": [f.model_dump(mode="json") for f in res["findings"]],
            },
        }

    if method == "report":
        res = _compile_text(fountain, project_yaml)
        kind = str(params.get("kind", "roundtrip"))
        if kind == "ambiguity":
            body = render_ambiguity_report(res["findings"])
        elif kind == "defaults":
            body = render_defaults_report(res["staging_ir"])
        elif kind == "requirements":
            body = render_requirements_report(res["staging_ir"])
        elif kind == "roundtrip_html":
            body = render_roundtrip_html(res["screenplay_ir"], res["staging_ir"], res["findings"])
        else:
            body = render_roundtrip_markdown(res["screenplay_ir"], res["staging_ir"])
        return {"jsonrpc": "2.0", "id": req_id, "result": {"kind": kind, "content": body}}

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Unknown method '{method}'"},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="scripted", description="Scripted Phase 0 Engine")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("doctor", help="Print environment and toolchain fingerprint")
    sub.add_parser("rpc", help="Run JSON-RPC 2.0 server over stdio")

    p_val = sub.add_parser("validate", help="Compile and validate a Fountain screenplay")
    p_val.add_argument("fountain", type=Path)
    p_val.add_argument("--config", type=Path, default=None)

    p_rep = sub.add_parser("report", help="Generate round-trip report")
    p_rep.add_argument("fountain", type=Path)
    p_rep.add_argument("--config", type=Path, default=None)
    p_rep.add_argument("--format", choices=["md", "html"], default="md")

    p_sch = sub.add_parser("schemas", help="Export JSON Schemas and error catalogue")
    p_sch.add_argument("out_dir", type=Path)

    args = parser.parse_args(argv)

    if args.cmd == "doctor":
        print(json.dumps(collect_fingerprint(), indent=2))
        return 0

    if args.cmd == "rpc":
        line = sys.stdin.readline()
        if not line.strip():
            return 2
        req = json.loads(line)
        resp = handle_rpc_request(req)
        print(json.dumps(resp))
        return 0

    if args.cmd == "validate":
        text = args.fountain.read_text(encoding="utf-8")
        yaml_text = args.config.read_text(encoding="utf-8") if args.config else ""
        res = _compile_text(text, yaml_text, args.fountain.name)
        print(
            json.dumps(
                {
                    "staging_ir_hash": res["staging_ir_hash"],
                    "blocking_count": res["blocking_count"],
                    "findings": [f.model_dump(mode="json") for f in res["findings"]],
                },
                indent=2,
            )
        )
        return 1 if res["blocking_count"] > 0 else 0

    if args.cmd == "report":
        text = args.fountain.read_text(encoding="utf-8")
        yaml_text = args.config.read_text(encoding="utf-8") if args.config else ""
        res = _compile_text(text, yaml_text, args.fountain.name)
        if args.format == "html":
            print(render_roundtrip_html(res["screenplay_ir"], res["staging_ir"], res["findings"]))
        else:
            print(render_roundtrip_markdown(res["screenplay_ir"], res["staging_ir"]))
        return 0

    if args.cmd == "schemas":
        export_schemas(args.out_dir)
        (args.out_dir.parent / "docs").mkdir(parents=True, exist_ok=True)
        (args.out_dir.parent / "docs" / "error_catalogue.md").write_text(
            generate_error_catalogue_md(), encoding="utf-8"
        )
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
