from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
PHASE0 = ROOT / "tests" / "phase0_tests"
REPORTS = PHASE0 / "reports"
TRACKER = PHASE0 / "tracker"
MANUAL = PHASE0 / "manual"
ENGINE_DIR = ROOT / "engine"

V_RE = re.compile(r"(P0[-_](V\d{2})[-_][A-Za-z0-9_]+)")


def run_pytest() -> tuple[int, dict[str, list[dict[str, Any]]]]:
    junit_path = REPORTS / "pytest_junit.xml"
    cmd = [
        "uv",
        "run",
        "--no-sync",
        "pytest",
        str(PHASE0 / "engine"),
        str(PHASE0 / "integration"),
        f"--junitxml={junit_path}",
        "-q",
    ]
    proc = subprocess.run(cmd, cwd=str(ENGINE_DIR), capture_output=True, text=True)
    by_crit: dict[str, list[dict[str, Any]]] = {}
    if not junit_path.exists():
        return proc.returncode, by_crit

    tree = ET.parse(junit_path)
    for tc in tree.findall(".//testcase"):
        name = tc.attrib.get("name", "")
        m = V_RE.search(name)
        if not m:
            continue
        test_id = m.group(1).replace("_", "-")
        crit = f"{m.group(2)[0]}-{m.group(2)[1:]}"
        skipped = tc.find("skipped") is not None
        failed = tc.find("failure") is not None or tc.find("error") is not None
        status = "skipped" if skipped else ("failed" if failed else "passed")
        by_crit.setdefault(crit, []).append({"id": test_id, "name": name, "status": status})
    return proc.returncode, by_crit


def run_vitest() -> tuple[int, dict[str, list[dict[str, Any]]]]:
    json_path = REPORTS / "vitest_results.json"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    cmd = [
        npx,
        "vitest",
        "run",
        "tests/phase0_tests/scriptit",
        "--reporter=json",
        f"--outputFile={json_path}",
    ]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    by_crit: dict[str, list[dict[str, Any]]] = {}
    if not json_path.exists():
        return proc.returncode, by_crit

    data = json.loads(json_path.read_text(encoding="utf-8"))
    for suite in data.get("testResults", []):
        for assertion in suite.get("assertionResults", []):
            title = assertion.get("title", "")
            m = V_RE.search(title)
            if not m:
                continue
            test_id = m.group(1).replace("_", "-")
            crit = f"{m.group(2)[0]}-{m.group(2)[1:]}"
            st = assertion.get("status", "failed")
            if st not in {"passed", "failed"}:
                st = "skipped"
            by_crit.setdefault(crit, []).append({"id": test_id, "name": title, "status": st})
    return proc.returncode, by_crit


def load_manual(filename: str) -> dict[str, Any]:
    p = MANUAL / filename
    if not p.exists():
        return {"approved": False, "reason": "missing file"}
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return data if isinstance(data, dict) else {"approved": False}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    criteria_doc = yaml.safe_load((TRACKER / "criteria.yaml").read_text(encoding="utf-8"))
    criteria = criteria_doc["criteria"]

    py_rc, py_tests = run_pytest()
    js_rc, js_tests = run_vitest()

    all_tests: dict[str, list[dict[str, Any]]] = {}
    for src in (py_tests, js_tests):
        for k, v in src.items():
            all_tests.setdefault(k, []).extend(v)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    results: list[dict[str, Any]] = []
    trace_rows: list[list[str]] = []

    for c in criteria:
        cid = c["id"]
        tests = all_tests.get(cid, [])
        passed_cnt = sum(1 for t in tests if t["status"] == "passed")
        failed_names = [t["id"] for t in tests if t["status"] == "failed"]
        skipped_names = [t["id"] for t in tests if t["status"] == "skipped"]

        for t in tests:
            trace_rows.append([t["id"], cid, ",".join(c.get("tasks", [])), c["repo"], t["status"]])

        if failed_names or skipped_names:
            status = "FAILED"
        elif len(tests) < int(c["min_tests"]):
            status = "MISSING"
        elif c["kind"] == "manual":
            mdata = load_manual(c["manual_file"])
            if mdata.get("approved") is True and mdata.get("date") and mdata.get("evidence"):
                status = "PASSED"
            else:
                status = "PENDING-MANUAL"
        else:
            status = "PASSED"

        results.append(
            {
                "id": cid,
                "title": c["title"],
                "repo": c["repo"],
                "kind": c["kind"],
                "blocking_gate": bool(c.get("blocking_gate", False)),
                "min_tests": int(c["min_tests"]),
                "found_tests": len(tests),
                "passed_tests": passed_cnt,
                "failed": failed_names + skipped_names,
                "status": status,
                "tasks": c.get("tasks", []),
            }
        )

    # Write traceability.csv
    with (TRACKER / "traceability.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "criterion", "tasks", "repo", "status"])
        w.writerows(sorted(trace_rows))

    passed_total = sum(1 for r in results if r["status"] == "PASSED")
    c3 = load_manual("C3_gate_review.yaml")
    c3_ok = c3.get("approved") is True and bool(c3.get("date")) and bool(c3.get("evidence"))
    gate_passed = passed_total == len(results) and c3_ok and py_rc == 0 and js_rc == 0

    # Write PHASE0_STATUS.md
    hold_rows = [r for r in results if r["blocking_gate"]]
    other_rows = [r for r in results if not r["blocking_gate"]]

    md: list[str] = [
        "# Phase 0 Completion Status",
        "",
        f"- **Generated:** {now}",
        f"- **Summary:** **{passed_total}/{len(results)} criteria PASSED**",
        f"- **Gate Verdict:** **{'PASSED' if gate_passed else 'NOT PASSED (open items remain)'}**",
        "",
        "## Hold Conditions (Must Never Fail)",
        "",
        "| ID | Criterion | Repo | Tests (Found/Min) | Status | Failing |",
        "|---|---|---|---|---|---|",
    ]
    for r in hold_rows:
        md.append(
            f"| **{r['id']}** | {r['title']} | {r['repo']} | {r['found_tests']}/{r['min_tests']} | **{r['status']}** | {', '.join(r['failed']) or '—'} |"
        )

    md.extend(
        [
            "",
            "## All Validation Criteria",
            "",
            "| ID | Criterion | Repo | Kind | Tests (Found/Min) | Status | Failing |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for r in other_rows:
        md.append(
            f"| {r['id']} | {r['title']} | {r['repo']} | {r['kind']} | {r['found_tests']}/{r['min_tests']} | **{r['status']}** | {', '.join(r['failed']) or '—'} |"
        )

    md.extend(["", "## Manual Sign-Offs", ""])
    for mf in ["C0_syntax_freeze.yaml", "V-11_roundtrip_readability.yaml", "V-30_review_in_ui.yaml", "C2_x00a_findings.yaml", "C3_gate_review.yaml"]:
        mdata = load_manual(mf)
        md.append(f"- `{mf}`: {'APPROVED' if mdata.get('approved') else 'PENDING'} — {mdata.get('notes', '')}")

    (REPORTS / "PHASE0_STATUS.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (REPORTS / "phase0_status.json").write_text(
        json.dumps(
            {
                "generated_at": now,
                "passed_criteria": passed_total,
                "total_criteria": len(results),
                "gate_passed": gate_passed,
                "criteria": results,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Phase 0 Gate: {passed_total}/{len(results)} criteria PASSED. Verdict: {'PASSED' if gate_passed else 'NOT PASSED'}")
    return 0 if gate_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
