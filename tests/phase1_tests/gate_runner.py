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
PHASE1 = ROOT / "tests" / "phase1_tests"
REPORTS = PHASE1 / "reports"
TRACKER = PHASE1 / "tracker"
MANUAL = PHASE1 / "manual"
ENGINE_DIR = ROOT / "engine"

P1_V_RE = re.compile(r"(P1[-_]V(\d{2})[-_][A-Za-z0-9_]+)")
P1_T_RE = re.compile(r"(P1[-_]T(\d{2})[-_][A-Za-z0-9_]+)")


def run_pytest() -> tuple[int, dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]]]:
    junit = REPORTS / "pytest_p1.xml"
    cmd = [
        "uv",
        "run",
        "--no-sync",
        "pytest",
        str(PHASE1 / "engine"),
        str(PHASE1 / "integration"),
        f"--junitxml={junit}",
        "-q",
    ]
    proc = subprocess.run(cmd, cwd=str(ENGINE_DIR), capture_output=True, text=True)
    by_crit: dict[str, list[dict[str, Any]]] = {}
    by_task: dict[str, list[dict[str, Any]]] = {}
    if not junit.exists():
        return proc.returncode, by_crit, by_task
    tree = ET.parse(junit)
    for tc in tree.findall(".//testcase"):
        name = tc.attrib.get("name", "")
        skipped = tc.find("skipped") is not None
        failed = tc.find("failure") is not None or tc.find("error") is not None
        status = "skipped" if skipped else ("failed" if failed else "passed")
        mv = P1_V_RE.search(name)
        if mv:
            crit = f"P1-V-{mv.group(2)}"
            by_crit.setdefault(crit, []).append({"id": mv.group(1), "name": name, "status": status})
        mt = P1_T_RE.search(name)
        if mt:
            task = f"P1-T{mt.group(2)}"
            by_task.setdefault(task, []).append({"id": mt.group(1), "name": name, "status": status})
    return proc.returncode, by_crit, by_task


def run_vitest() -> tuple[int, dict[str, list[dict[str, Any]]]]:
    jpath = REPORTS / "vitest_p1.json"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    cmd = [npx, "vitest", "run", "tests/phase1_tests/app", "--reporter=json", f"--outputFile={jpath}"]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    by_crit: dict[str, list[dict[str, Any]]] = {}
    if not jpath.exists():
        return proc.returncode, by_crit
    data = json.loads(jpath.read_text(encoding="utf-8"))
    for suite in data.get("testResults", []):
        for a in suite.get("assertionResults", []):
            title = a.get("title", "")
            m = P1_V_RE.search(title)
            if not m:
                continue
            crit = f"P1-V-{m.group(2)}"
            by_crit.setdefault(crit, []).append({"id": m.group(1), "name": title, "status": a.get("status", "failed")})
    return proc.returncode, by_crit


def check_manual(rel_path: str | None) -> bool:
    if not rel_path:
        return True
    p = PHASE1 / rel_path
    if not p.exists():
        return False
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return bool(data.get("approved", False))


def check_evidence(rel_path: str | None) -> bool:
    if not rel_path:
        return True
    p = PHASE1 / rel_path
    if not p.exists():
        return False
    data = json.loads(p.read_text(encoding="utf-8"))
    return data.get("result") == "PASSED"


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    tracker = yaml.safe_load((TRACKER / "criteria.yaml").read_text(encoding="utf-8"))
    criteria = tracker["criteria"]
    tasks = tracker.get("tasks", [])

    py_rc, py_tests, py_tasks = run_pytest()
    js_rc, js_tests = run_vitest()

    all_tests: dict[str, list[dict[str, Any]]] = {}
    for src in (py_tests, js_tests):
        for k, v in src.items():
            all_tests.setdefault(k, []).extend(v)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    passed_cnt = 0
    open_manual: list[str] = []
    open_measure: list[str] = []
    crit_rows: list[dict[str, Any]] = []

    for c in criteria:
        cid = c["id"]
        kind = c.get("kind", "auto")
        tests = all_tests.get(cid, [])
        failed = [t for t in tests if t["status"] != "passed"]
        if failed:
            st = "FAILED"
        elif len(tests) < int(c["min_tests"]):
            st = "MISSING"
        elif kind == "measured" and not check_evidence(c.get("evidence")):
            st = "PENDING-MEASURE"
            open_measure.append(f"{cid} ({c.get('evidence')})")
        elif kind == "manual" and not check_manual(c.get("manual_file")):
            st = "PENDING-MANUAL"
            open_manual.append(f"{cid} -> {c.get('manual_file')}")
        else:
            st = "PASSED"
            passed_cnt += 1
        crit_rows.append({"id": cid, "title": c["title"], "kind": kind, "found": len(tests), "min": c["min_tests"], "status": st})

    for mf in sorted(MANUAL.glob("C1-*.yaml")):
        mdata = yaml.safe_load(mf.read_text(encoding="utf-8")) or {}
        if not mdata.get("approved", False):
            entry = f"{mf.name} (owner sign-off pending)"
            if mf.name not in " ".join(open_manual):
                open_manual.append(entry)

    task_rows: list[dict[str, Any]] = []
    for t in tasks:
        tid = t["id"]
        ttests = py_tasks.get(tid, [])
        if any(x["status"] != "passed" for x in ttests):
            tst = "FAILED"
        elif t.get("manual_file") and not check_manual(t.get("manual_file")):
            tst = "PENDING-MANUAL"
        else:
            tst = "PASSED"
        task_rows.append({"id": tid, "title": t["title"], "tests": len(ttests), "status": tst})

    # Write traceability.csv
    with (TRACKER / "traceability.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["test_id", "criterion", "tasks", "status"])
        for c in criteria:
            cid = c["id"]
            tstr = ";".join(c.get("tasks", []))
            for t in sorted(all_tests.get(cid, []), key=lambda x: x["name"]):
                w.writerow([t["id"], cid, tstr, t["status"]])

    p0_status = "PASSED" if any(r["id"] == "P1-V-24" and r["status"] == "PASSED" for r in crit_rows) else "FAILED"
    gate_ok = passed_cnt == len(criteria) and py_rc == 0 and js_rc == 0 and not open_manual

    lines = [
        "# Phase 1 Completion Status",
        "",
        f"- **Generated:** {now}",
        f"- **Summary:** **{passed_cnt}/{len(criteria)} criteria PASSED**",
        f"- **Phase 0 Gate (P1-V-24):** **{p0_status}**",
        f"- **Gate Verdict:** **{'PASSED' if gate_ok else 'OPEN (Owner Manual Sign-Offs Pending)'}**",
        "",
        "## Criteria Table",
        "",
        "| ID | Criterion | Kind | Tests (Found/Min) | Status |",
        "|---|---|---|---|---|",
    ]
    for r in crit_rows:
        lines.append(f"| {r['id']} | {r['title']} | {r['kind']} | {r['found']}/{r['min']} | **{r['status']}** |")

    lines.extend(["", "## Task Checks", "", "| Task | Title | Direct Tests | Status |", "|---|---|---|---|"])
    for tr in task_rows:
        lines.append(f"| {tr['id']} | {tr['title']} | {tr['tests']} | **{tr['status']}** |")

    lines.extend(["", "## Open Manual Sign-Offs", ""])
    if open_manual:
        for om in open_manual:
            lines.append(f"- `{om}`")
    else:
        lines.append("- None (all signed)")

    lines.extend(["", "## Open Measurements", ""])
    if open_measure:
        for om in open_measure:
            lines.append(f"- `{om}`")
    else:
        lines.append("- None (all evidence files valid)")

    (REPORTS / "PHASE1_STATUS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (REPORTS / "phase1_status.json").write_text(
        json.dumps(
            {
                "generated_utc": now,
                "passed_criteria": passed_cnt,
                "total_criteria": len(criteria),
                "phase0_gate": p0_status,
                "gate_passed": gate_ok,
                "criteria": crit_rows,
                "tasks": task_rows,
                "open_manual": open_manual,
                "open_measure": open_measure,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Phase 1 Gate: {passed_cnt}/{len(criteria)} criteria PASSED (Phase 0: {p0_status}, Open manual: {len(open_manual)}).")
    return 0 if gate_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
