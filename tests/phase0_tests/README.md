# Phase 0 Completion Test Suite

This directory implements [Phase0_Test_Plan_and_Agent_Instructions.md](../../Phase0_Test_Plan_and_Agent_Instructions.md).

## Running the Gate

From the repository root:
```powershell
npm run phase0:gate
```

Or directly via `uv`:
```powershell
cd engine
uv run python ../tests/phase0_tests/gate_runner.py
```

## Reading the Report

- `reports/PHASE0_STATUS.md`: Human-readable status of all 30 validation criteria (`V-01`..`V-30`), hold conditions, task checks, and open manual sign-offs.
- `reports/phase0_status.json`: Machine-readable JSON summary.
- `tracker/traceability.csv`: Generated mapping of `test_id -> criterion -> tasks`.
