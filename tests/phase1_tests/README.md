# Phase 1 Completion Test Suite

Implements `Phase1_Test_Plan_and_Agent_Instructions.md`.

## Running the Gate
- From repo root: `npm run phase1:gate`
- From Makefile: `make phase1-gate`

## Outputs
- `reports/PHASE1_STATUS.md` — Summary (`n/24 passed`), criteria table, task table, open manual sign-offs, open measurements, Phase 0 gate result, and gate verdict.
- `reports/phase1_status.json` — Machine-readable gate status.
- `tracker/traceability.csv` — Generated test-to-criterion-to-task traceability matrix.

## Toolchain & Hardware Requirements
- Pinned Blender: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (Blender 5.3.0, commit `02f0899d78e3`)
- Offline only: no network access during tests.
