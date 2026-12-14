.PHONY: phase0-gate phase1-gate phase2-gate phase3-gate verify

phase0-gate:
	cd engine && uv run --no-sync python ../tests/phase0_tests/gate_runner.py

phase1-gate:
	cd engine && uv run --no-sync python ../tests/phase1_tests/gate_runner.py

verify:
	cd engine && uv run --no-sync ruff check src && uv run --no-sync pytest
	npm run check && npm test && npm run build
