# TSI Build Log (`docs/tsi/BUILD_LOG.md`)

- **2026-12-17:** Created branch `OptimizedMaster1` from `origin/master`.
- **Phase A:** Implemented `interpreter/` (`screenplay_interpreter`) with `pyproject.toml`, `config/tsi.yaml`, `config/vocab.yaml` synced from `scripted.ir.vocab` & `scripted.ir.ids.ID_PATTERNS`, `tsi doctor`, and reverse-import isolation test.
- **Phase B:** Implemented deterministic `pdfplumber` / `python-docx` / `.txt` / `.fountain` ingestion with `E-ING-001..005` checks; verified 121-page `NICKED-refined.pdf` ingestion.
- **Phase C:** Implemented layout-based `classify_pages_to_elements` (stripping page numbers, stitching wrapped dialogue) and `segment_scenes` (`E-STR-001`).
- **Phase D:** Implemented `LLMProvider`, `FakeLLMProvider`, `OllamaProvider` (stdlib `urllib`), `ResponseCache`, `json_guard_validate`, and `check_cloud_consent` (`E-LLM-002`).
- **Phase E:** Implemented `IDLedger`, `ContinuityLedger`, `Pass1Result`/`Pass2Result` (line IDs only), and `rulebooks/00_global_principles.md`.
- **Phase F:** Implemented `CPIRBundle` and pure deterministic `emit_fountain` / `emit_project_yaml`; verified Appendix A compiles in unmodified `scripted.cli._compile_text` with 0 blocking findings.
- **Phase G & H:** Implemented `run_tsi_pipeline` (S0–S13) and verified **First Milestone**: `NICKED-refined.pdf` scenes 1–5 compile in unmodified engine strict mode with **0 blocking findings** and `review.md` generated.
