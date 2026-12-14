from __future__ import annotations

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
PHASE3 = ROOT / "tests" / "phase3_tests"
REPORTS = PHASE3 / "reports"
ENGINE_DIR = ROOT / "engine"

P3_RE = re.compile(r"(P3[-_]V(\d{2})[-_][A-Za-z0-9_]+)")


def run_pytest() -> tuple[int, dict[str, list[dict[str, Any]]]]:
    junit = REPORTS / "pytest_p3.xml"
    cmd = ["uv", "run", "--no-sync", "pytest", str(PHASE3 / "engine"), f"--junitxml={junit}", "-q"]
    proc = subprocess.run(cmd, cwd=str(ENGINE_DIR), capture_output=True, text=True)
    by_crit: dict[str, list[dict[str, Any]]] = {}
    if not junit.exists():
        return proc.returncode, by_crit
    tree = ET.parse(junit)
    for tc in tree.findall(".//testcase"):
        name = tc.attrib.get("name", "")
        m = P3_RE.search(name)
        if not m:
            continue
        crit = f"P3-V-{m.group(2)}"
        failed = tc.find("failure") is not None or tc.find("error") is not None
        by_crit.setdefault(crit, []).append({"name": name, "status": "failed" if failed else "passed"})
    return proc.returncode, by_crit


def run_vitest() -> tuple[int, dict[str, list[dict[str, Any]]]]:
    jpath = REPORTS / "vitest_p3.json"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    cmd = [npx, "vitest", "run", "tests/phase3_tests/app", "--reporter=json", f"--outputFile={jpath}"]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    by_crit: dict[str, list[dict[str, Any]]] = {}
    if not jpath.exists():
        return proc.returncode, by_crit
    data = json.loads(jpath.read_text(encoding="utf-8"))
    for suite in data.get("testResults", []):
        for a in suite.get("assertionResults", []):
            title = a.get("title", "")
            m = P3_RE.search(title)
            if not m:
                continue
            crit = f"P3-V-{m.group(2)}"
            by_crit.setdefault(crit, []).append({"name": title, "status": a.get("status", "failed")})
    return proc.returncode, by_crit


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    criteria = yaml.safe_load((PHASE3 / "tracker" / "criteria.yaml").read_text(encoding="utf-8"))["criteria"]
    py_rc, py_tests = run_pytest()
    js_rc, js_tests = run_vitest()

    all_tests: dict[str, list[dict[str, Any]]] = {}
    for src in (py_tests, js_tests):
        for k, v in src.items():
            all_tests.setdefault(k, []).extend(v)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    passed_cnt = 0
    lines = ["# Phase 3 Completion Status", "", f"- **Generated:** {now}", ""]
    lines.extend(["| ID | Criterion | Tests (Found/Min) | Status |", "|---|---|---|---|"])

    for c in criteria:
        cid = c["id"]
        tests = all_tests.get(cid, [])
        failed = [t for t in tests if t["status"] != "passed"]
        if failed:
            st = "FAILED"
        elif len(tests) < int(c["min_tests"]):
            st = "MISSING"
        else:
            st = "PASSED"
            passed_cnt += 1
        lines.append(f"| {cid} | {c['title']} | {len(tests)}/{c['min_tests']} | **{st}** |")

    lines.insert(3, f"- **Summary:** **{passed_cnt}/{len(criteria)} automated criteria PASSED**")
    (REPORTS / "PHASE3_STATUS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Phase 3 Gate: {passed_cnt}/{len(criteria)} criteria PASSED.")
    return 0 if (passed_cnt == len(criteria) and py_rc == 0 and js_rc == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
