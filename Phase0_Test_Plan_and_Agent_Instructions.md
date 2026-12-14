# Phase 0 — Completion Test Plan and Coding-Agent Instructions

| | |
|---|---|
| **Version** | 1.0 — 13 December 2026 |
| **Derives from** | `Scripted_Phase0_Foundations_Implementation_Plan_v1.0.md` (tasks P0-T01…T16, P0-S00…S12; validation criteria V-01…V-30; exit gate §8), `SCRIPTIT_SRS.md`, `ScriptIt_Repo_Review_and_Change_Plan.md` |
| **Purpose** | A test suite whose result *is* the Phase 0 completion status. If the suite and the gate runner are green and the manual sign-offs are recorded, Phase 0 is complete; if not, the report says exactly which criterion is open. |

---

## 1. Instruction to give your coding agent (copy as-is)

> Create a top-level folder `tests/` and inside it a sub-folder `phase0_tests/` in **both** repositories (`scripted` engine repo and `ScriptIt` app repo). Implement the Phase 0 completion tests exactly as specified in `Phase0_Test_Plan_and_Agent_Instructions.md`.
>
> Rules:
> 1. One test ID per row of the catalogue (§5), named `P0-<criterion>-<nn>` (for example `P0-V02-01`). The ID must appear in the test name and in `tests/phase0_tests/tracker/criteria.yaml`.
> 2. Tag every test with its criterion: pytest marker `@pytest.mark.p0("V-02")` in the engine repo; `describe("[P0:V-17] …")` or `it("[P0:V-17] …")` in Vitest/Playwright in the ScriptIt repo.
> 3. Implement `make phase0-gate` (engine) and `npm run phase0:gate` (ScriptIt). Each runs the suite, merges results with `tracker/criteria.yaml` and `manual/*.yaml`, writes `tests/phase0_tests/reports/PHASE0_STATUS.md` and `phase0_status.json`, and exits non-zero unless every required criterion is **passed**.
> 4. Skipped, xfail, empty or `todo` tests count as **not passed**. A criterion with fewer tests than its `min_tests` count in `criteria.yaml` is **not passed**.
> 5. Never auto-update golden files or snapshots in CI. Golden files change only through a commit that states why.
> 6. Every negative test must include a *control* (the same input minus the defect passes) so a test cannot pass vacuously.
> 7. Do not weaken, delete or skip a test to make the gate green. If a test is wrong, fix it in a separate commit with the reason.
> 8. Commit the generated `PHASE0_STATUS.md` after each milestone so progress can be tracked in version control.
> 9. Work test-first for P0-S01 (data safety) and for the parser (V-01, V-02).
> 10. No network access in any test unless the test is named in §6 (toolchain checks).

---

## 2. Folder layout (create in both repositories)

```
tests/
└── phase0_tests/
    ├── README.md                    # how to run, how to read the report
    ├── tracker/
    │   ├── criteria.yaml            # V-01…V-30 + task checks: owner repo, min_tests, kind (auto|manual)
    │   └── traceability.csv         # test id → criterion → task → requirement (generated and committed)
    ├── manual/                      # owner sign-offs (YAML, one per item; see §7)
    │   ├── C0_syntax_freeze.yaml
    │   ├── V-11_roundtrip_readability.yaml
    │   ├── V-30_review_in_ui.yaml
    │   ├── C2_x00a_findings.yaml
    │   └── C3_gate_review.yaml
    ├── fixtures/                    # shared inputs (copied identically in both repos; CI diff check)
    │   ├── golden/                  # sample_p0.fountain (Appendix A), real_scene_01.fountain
    │   ├── negative/                # one failing file per error code: E-SYN-001.fountain …
    │   ├── corrupt_store/           # ScriptIt corrupt/oversized/hand-edited storage fixtures
    │   ├── legacy/                  # v1 and v2 workspace backups (+ owner's real data, anonymised copy)
    │   └── conformance/             # shared parser corpus + expected_tokens/*.json + expected_findings/*.json
    ├── engine/                      # (engine repo) pytest files: test_v01_lossless.py … test_v16_no_network.py
    ├── scriptit/                    # (ScriptIt repo) vitest/*.test.ts, playwright/*.spec.ts, rust/ (cargo tests)
    ├── integration/                 # cross-repo: scriptit export → engine compile → report → approve
    └── reports/                     # PHASE0_STATUS.md, phase0_status.json, junit XML (generated)
```

`fixtures/` is the single shared source; the `ScriptIt` repo vendors it by versioned copy and a CI check fails if the two copies differ (V-26).

---

## 3. How completion is computed

`criteria.yaml` entry (example):

```yaml
- id: V-02
  title: Dialogue fidelity
  repo: engine
  kind: auto            # auto = all mapped tests pass; manual = owner file required in addition
  min_tests: 4
  tasks: [P0-T03, P0-T07]
  blocking_gate: true   # hold condition (plan §8)
```

Status per criterion: **PASSED** (≥ `min_tests` mapped tests, all passed, none skipped; for `manual`, the owner file exists and `approved: true`) · **FAILED** · **MISSING** (too few tests) · **PENDING-MANUAL**.
**Phase 0 complete** = every criterion PASSED, every gate-checklist item in §7 PASSED, and `C3_gate_review.yaml` signed. Hold conditions (V-02, V-04, V-16, V-17, V-22) are shown first in the report.

Report format (`PHASE0_STATUS.md`): summary line (`n/30 passed`), table of criteria with status, tests, last-run time, failing test names; task table (T01…T16, S00…S12); open manual sign-offs; a "gate verdict" line.

---

## 4. Test conventions

- **Engine (Python):** pytest, hypothesis for property tests, `pytest-socket` (or equivalent) to block network, golden files compared byte-for-byte, `--randomly` ordering for determinism tests.
- **ScriptIt (TypeScript):** Vitest for model/migration/export/Fountain logic, `fast-check` for properties, Playwright for key UI flows (Windows), Rust `cargo test` for storage and bridge; `tauri build` run in the native-build job.
- **Determinism checks:** run in a subprocess with different `TZ`, `LANG`, working directory, input file order, and a freshly created virtual environment.
- **Time and randomness:** tests inject clocks and ID generators; no test depends on wall-clock time.
- **Coverage:** `coverage` (engine) and Vitest `--coverage` (ScriptIt) are reported, with thresholds in V-28/S09 below.

---

## 5. Test catalogue

Counts in `min_tests` are minimums; add more when they improve coverage. "Engine" and "ScriptIt" show where the tests live.

### 5.1 Engine criteria (V-01…V-16)

| Criterion | Tests (IDs) | Fixtures | Pass condition |
|---|---|---|---|
| **V-01 Lossless parsing** (min 4) | `P0-V01-01` golden corpus: concatenated tokens == source bytes · `-02` 10,000 hypothesis-generated Fountain/block inputs round-trip · `-03` CRLF/LF/no-final-newline/BOM/UTF-8 multibyte inputs · `-04` spans: for every token `source[start:end]` equals token text, line/col correct | golden, conformance | 100% equal |
| **V-02 Dialogue fidelity** (min 4) ⛔ | `P0-V02-01` every IR dialogue string byte-equals its source span on all golden files · `-02` mutating one dialogue byte in the IR triggers E-DLG-002 · `-03` unusual characters (smart quotes, Devanagari, emoji, trailing spaces) preserved · `-04` parentheticals stored verbatim as `delivery` | golden, negative | Zero exceptions |
| **V-03 No silent omission** (min 3) | `P0-V03-01` every Fountain element and block is in the IR or listed unassigned/unknown (count in = IR + reported) · `-02` elements before first `@shot` reported as unassigned · `-03` unknown block kind reported, not dropped | golden, negative | 100% accounted |
| **V-04 Level A determinism** (min 6) ⛔ | `P0-V04-01` repeat runs (×20) byte-identical IR/hashes · `-02` clean virtual environment · `-03` shuffled file/dict input order · `-04` different working directory · `-05` different `TZ`/`LANG` · `-06` no floats and no timestamps in hashed payloads (schema scan) | golden | Byte-identical in all variants |
| **V-05 Provenance completeness** (min 3) | `P0-V05-01` every semantic IR field is `Prov[T]` (schema walk) · `-02` E-PRV-001 on a hand-edited IR missing provenance · `-03` `DERIVED` entries always cite a rule ID, `DEFAULT` entries cite `default_id` and table version | golden, negative | 100% of fields |
| **V-06 Error-catalogue coverage** (min = number of codes) | One `P0-V06-<code>` test per error code: the matching negative fixture triggers exactly that code with correct span and message; plus `-ALL` asserting the catalogue and the negative corpus have identical code sets; plus controls | negative | Every code demonstrated |
| **V-07 Anchor integrity** (min 5) | `P0-V07-01` undeclared anchor → E-ANC-001 · `-02` anchor declared in another location → error · `-03` duplicate anchor name → error · `-04` no placement is ever created without a director-supplied anchor · `-05` exclusive-anchor conflict (E-ANC-003) | negative, golden | Always caught |
| **V-08 Strict mode** (min 4) | `P0-V08-01` default table empty at start · `-02` any `DEFAULT` becomes an error in strict mode · `-03` with a table entry and strict off, W-DEF appears in the defaults report · `-04` table version hashed into node inputs | golden | As stated |
| **V-09 Staleness correctness** (min 4) | `P0-V09-01` edit one shot → only that shot and dependents stale · `-02` unchanged nodes are cache hits · `-03` approval voided only when the Staging IR hash changes · `-04` whitespace-only change outside blocks does not stale shots (or is reported, per rule) | golden | Exactly expected set |
| **V-10 Approval workflow** (min 4) | `P0-V10-01` G1 binds to Staging IR hash · `-02` approve → edit → approval void, history retained · `-03` no timestamps inside hashed payloads · `-04` event log append-only (update/delete attempts rejected) | golden | As stated |
| **V-11 Round-trip readability** (min 3 auto + manual) | `P0-V11-01` report contains every dialogue/action line verbatim (byte match) · `-02` report generated from the Staging IR only (the source file is unavailable in the test) · `-03` HTML report has no network references | golden | Auto pass **and** `manual/V-11_roundtrip_readability.yaml` approved |
| **V-12 Licence gating** (min 5) | `P0-V12-01` `commercial_use: unknown` blocks clearance · `-02` blocked licence cannot be cleared · `-03` presets enforce Mixamo, XTTS-v2 weights and Piper (GPL) restrictions · `-04` attribution file generated from records only · `-05` allow-list is version-controlled and hashed | registry fixtures | As stated |
| **V-13 Toolchain reproducibility** (min 3) | `P0-V13-01` lockfile hashes verified; clean-env rebuild succeeds · `-02` `doctor` fingerprint recorded and stable across runs · `-03` fingerprint changes when a pinned version changes | — (network allowed for package fetch only) | Same results; fingerprint recorded |
| **V-14 X-00a completeness** (min 3 auto + manual) | `P0-V14-01` report file exists and contains determinism matrix, hardware profile, tolerance recommendation (schema check) · `-02` matrix covers repeats, restart, CPU/GPU where available, seed change · `-03` Level A suite does not depend on X-00a | `reports/X-00a.md` | Auto pass **and** `manual/C2_x00a_findings.yaml` approved |
| **V-15 Schema stability** (min 3) | `P0-V15-01` committed JSON Schemas equal freshly generated ones · `-02` breaking-change detector fails on a removed/renamed required field · `-03` schema versions present in every IR file | schemas | No unreviewed drift |
| **V-16 No LLM/network in compile path** (min 3) ⛔ | `P0-V16-01` full compile with sockets blocked passes · `-02` import audit: compile/validate/report modules import no HTTP, LLM or subprocess-network packages · `-03` environment without proxy/DNS variables passes | golden | Passes |

⛔ = hold condition: failure blocks the Phase 0 gate.

### 5.2 ScriptIt criteria (V-17…V-30)

| Criterion | Tests (IDs) | Fixtures | Pass condition |
|---|---|---|---|
| **V-17 Data safety** (min 8) ⛔ | `P0-V17-01…05` five corrupt/oversized/truncated/hand-edited stores: app starts, original raw data quarantined, nothing overwritten, recovery screen offers export · `-06` write failure injected (disk full / read-only): visible error, in-memory work retained · `-07` invalid restore file rejected with specific message, workspace untouched · `-08` restore creates a pre-restore snapshot and states what will be replaced | corrupt_store | Data never replaced silently |
| **V-18 Autosave and crash recovery** (min 5) | `P0-V18-01` change is persisted within the debounce interval · `-02` atomic write: kill during write leaves previous valid file (Rust test with fault injection) · `-03` 100 scripted kill-during-typing runs (Playwright/driver): loss ≤ one debounce interval · `-04` saved indicator reflects last *successful* write, never a pending one · `-05` rolling snapshots keep the last N and prune older | — | As stated |
| **V-19 Migration fidelity** (min 5) | `P0-V19-01` v1 fixture → v3 · `-02` v2 fixture → v3 · `-03` owner's real data (anonymised copy) → v3 with zero field loss · `-04` character split/duplicate cases listed in the `MigrationReport`, never silently altered · `-05` passwords discarded and reported; `pipelineId`s assigned once and stable on re-migration | legacy | Zero loss |
| **V-20 Fountain round-trip** (min 6) | `P0-V20-01` import→export identical on the conformance corpus · `-02` 5,000 `fast-check` generated documents round-trip · `-03` all 15 element types · `-04` dual dialogue, centred, lyrics, sections, synopses, notes, boneyard, scene numbers, emphasis · `-05` director-block constraints: no blank line, no `]]`, violation detected on export · `-06` dialogue/action text character-identical (hash) | conformance, golden | 100% |
| **V-21 Export determinism** (min 5) | `P0-V21-01` repeat pipeline export ×10 identical bytes · `-02` different `TZ`/locale/working directory · `-03` content files contain no timestamps (only `manifest.json`) · `-04` UTF-8 without BOM, LF only, fixed key order · `-05` re-export after save/reload identical | golden project | Byte-identical |
| **V-22 Authoring completeness** (min 6) ⛔ | `P0-V22-01` the Appendix A sample is entered through scripted UI flows (Playwright) and exports a source equal to the golden `sample_p0.fountain` · `-02` real screenplay scene imported and exported identically · `-03` **every entered field appears in the source, a dossier, or both** (field-coverage test driven by the field schema) · `-04` no director decision lost on round-trip (entities, shots, anchors, relations, camera, lighting, sound, blocking, intent, continuity) · `-05` exported source compiles in the engine with zero blocking findings (integration) · `-06` `sourcemap.json` maps every element uid to the exact byte range | golden, real_scene | Zero loss, zero blocking findings |
| **V-23 Third-party compatibility** (min 5) | `P0-V23-01` PDF page count, margins, fonts, (MORE)/(CONT'D) vs reference screenplays (layout assertions with a PDF parser) · `-02` PDF text extraction equals screenplay text · `-03` Fountain opens without error in two external parsers (CI uses their CLIs/libraries) · `-04` FDX validates against the FDX structure used by a third-party reader · `-05` no duplicated scene headings in any export | references | Layout and content match |
| **V-24 Standalone operation** (min 4) | `P0-V24-01` app flows (write, direct, export, dossiers, search) with engine absent and network blocked · `-02` readiness/review show a clear "engine not installed" state · `-03` version mismatch handshake degrades gracefully · `-04` bridge never writes into the project folder | — | All standalone features work |
| **V-25 No stored credentials / no `localStorage` store** (min 3) | `P0-V25-01` static scan: no password fields/hashes, no `localStorage` data persistence in `src/` · `-02` runtime scan of a fully used profile: no credential-like keys on disk · `-03` backups and `.scriptit` archives contain no profile secrets | — | None present |
| **V-26 Schema agreement** (min 4) | `P0-V26-01` field schema ↔ Staging IR schema agree on names, types, vocabularies · `-02` error codes referenced by fields exist in the engine catalogue · `-03` vendored fixtures identical across repos · `-04` generated TypeScript types equal committed types | schemas, fixtures | No drift |
| **V-27 Native build** (min 3) | `P0-V27-01` `cargo check` and `cargo test` pass on Windows · `-02` `tauri build` produces an installer · `-03` installed app starts with network disabled and opens a project | — | Installer produced; offline start |
| **V-28 Performance** (min 4) | `P0-V28-01` 120-page screenplay opens < 3 s on RP-LOCAL-A (measured; threshold from env var for CI) · `-02` typing latency p95 under budget in the editor benchmark · `-03` search < 300 ms · `-04` autosave never blocks input (long-task check) | 120-page fixture | Within budgets on the reference machine |
| **V-29 Accessibility** (min 4) | `P0-V29-01` keyboard-only walkthrough of write → direct → export (Playwright) · `-02` axe-core scan of each workspace: no serious/critical violations · `-03` contrast of every design token pair ≥ 4.5:1 (`UI.md` tokens, both themes) · `-04` status never conveyed by colour alone (provenance badges carry text) | — | Checklist passes |
| **V-30 Review-in-UI** (min 3 auto + manual) | `P0-V30-01` round-trip report viewer renders every shot · `-02` each engine finding jumps to the correct field via `sourcemap.json` · `-03` G1 approval recorded from the UI is void/*stale* after an edit | — | Auto pass **and** `manual/V-30_review_in_ui.yaml` approved |

### 5.3 Task-level checks (not covered by a V-criterion)

| Task | Tests (IDs) | Pass condition |
|---|---|---|
| **P0-T01** | `P0-T01-01` clean-env rebuild, `make verify` runs green on the suite; `-02` decision log file exists and is non-empty | Reproducible |
| **P0-T02** | `P0-T02-01` `docs/syntax_spec.md` contains every block kind, vocabulary and the blank-line constraint; `-02` every syntax example in the spec parses and compiles (docs are executable); `-03` third-party parser check of the blank-line behaviour recorded | Spec and examples verified |
| **P0-T04** | `P0-T04-01` duplicate/reuse of IDs rejected; `-02` ledger survives re-ingest; `-03` retired IDs stay reserved; `-04` reorder never renumbers | Ledger rules hold |
| **P0-T08** | `P0-T08-01` config loader rejects unknown keys; `-02` defaults table versioned | Config rules hold |
| **P0-T12** | covered by V-12 | — |
| **P0-T16** | `P0-T16-01` full CLI workflow end-to-end on the sample (ingest → compile → validate → report → approve); `-02` exit codes: non-zero on blocking findings; `-03` operator guide commands run as written (docs executable) | Workflow works |
| **P0-S00** | `P0-S00-01` baseline tag exists and lockfiles pass `npm ci`; `-02` `npm run check`, `npm test`, `npm run build` pass; `-03` verification report file present | Baseline verified |
| **P0-S03** | `P0-S03-01` element flow (Enter/Tab/Backspace) for all 15 types; `-02` copy/paste across scenes keeps types; `-03` undo/redo survives element-type change; `-04` delete/reorder/duplicate on scenes and elements; `-05` scene heading change never alters scene identity or `pipelineId`; `-06` Direction drawer reachable at 900 px width | Editor behaves |
| **P0-S05** | `P0-S05-01` anchors pickers offer only declared anchors; `-02` relation requires a reference frame; `-03` camera pickers limited to vocabularies; `-04` placement inheritance is displayed and overridable; `-05` links survive scene reorder; deleting a linked scene warns | Shot planner rules hold |
| **P0-S08** | `P0-S08-01` the query examples of SRS §11.2 return exactly the expected scenes; `-02` index rebuilds from files after deletion; `-03` prefix and negation operators | Search correct |
| **P0-S09** | `P0-S09-01` line coverage ≥ 80% on `src/model`, `src/export`, `src/editor` logic; `-02` ESLint and Prettier clean; `-03` CI workflow runs the gate on Windows | Thresholds met |
| **P0-S10** | `P0-S10-01` no generated files tracked in git; `-02` CSP present and restrictive; explicit Tauri capabilities exist; `-03` README commands work; `-04` docs/behaviour spot checks (shortcuts, autosave, storage) | Hygiene verified |
| **P0-S11** (Should) | `P0-S11-01` example plugin runs out of process; `-02` headless export byte-identical to the UI export | Optional; reported separately |
| **P0-S12** | `P0-S12-01` shared conformance corpus passes in both parsers with identical tokens and findings; `-02` end-to-end: ScriptIt export → engine compile → report → G1 on the real screenplay (integration test in `integration/`); `-03` every negative-corpus finding maps to a field in ScriptIt | Integration holds |

---

## 6. Fixtures to create

| Fixture | Content | Used by |
|---|---|---|
| `golden/sample_p0.fountain` | Appendix A sample (Arjun/Ravi classroom) with its blocks | V-01…V-10, V-20…V-23 |
| `golden/real_scene_01.fountain` + project folder | The owner's real screenplay scene(s) exported from ScriptIt (corpus entry #2) | V-22, S12 |
| `negative/<code>.fountain` + `<code>.control.fountain` | One failing file per error code and a corrected control | V-06 and others |
| `corrupt_store/*` | Truncated JSON, wrong schema version, wrong types, 50 MB document, hand-edited ids | V-17 |
| `legacy/v1_*.json`, `v2_*.json`, `owner_real_anonymised.json` | Old workspace backups, including character fields affected by the old merge/split behaviour | V-19 |
| `conformance/*.fountain` + expected tokens/findings | Parser corpus shared by both repos | V-01, V-20, S12 |
| `references/*.pdf` | Reference screenplay PDFs (own or freely licensed; licence recorded) | V-23 |
| `perf/screenplay_120pages.fountain` | Generated 120-page screenplay | V-28 |

Test-only dependencies (`pytest`, `hypothesis`, `pytest-socket`, `fast-check`, `axe-core`, a PDF text/layout parser, external Fountain parsers) are recorded in the licence registry before use.

---

## 7. Gate checklist and manual sign-offs

Automated gate items (all must be PASSED in `PHASE0_STATUS.md`): V-01…V-30 (V-11, V-14, V-30 also need manual files), every task check in §5.3 except S11, hold conditions first.

Manual sign-off files are YAML so they can be tracked in version control:

```yaml
item: C0_syntax_freeze        # V-11_roundtrip_readability | V-30_review_in_ui | C2_x00a_findings | C3_gate_review
approved: true
by: <owner name>
date: 2026-12-20
evidence: reports/roundtrip_sample_p0.html   # path to what was reviewed
notes: ""
```

| File | Confirms |
|---|---|
| `C0_syntax_freeze.yaml` | Syntax spec v1 (including SRS Appendix C additions and the blank-line constraint) approved and frozen |
| `V-11_roundtrip_readability.yaml` | The round-trip report faithfully reflects the sample screenplay |
| `V-30_review_in_ui.yaml` | The same review and G1 recording work inside ScriptIt |
| `C2_x00a_findings.yaml` | X-00a hardware and determinism findings and the Level B tolerance policy approved |
| `C3_gate_review.yaml` | Final gate review; allowed only when everything else is PASSED |

The gate runner refuses to mark `C3` valid unless all other items are PASSED, and the `date` and `evidence` fields are required.

---

## 8. Quality rules for the tests themselves

- Each test states the requirement it protects in a one-line docstring/comment (`# Protects: V-02, D-008`).
- Mutation controls: the gate includes a self-test (`P0-META-01`) that deliberately corrupts a dialogue byte, an anchor and a provenance field and verifies the relevant tests fail.
- `P0-META-02`: `traceability.csv` regenerates identically and lists every V-criterion, task and requirement ID from the plan, with no orphan tests.
- `P0-META-03`: no test file contains skip/xfail/todo markers (static scan).
- Flaky tests are fixed or removed with a recorded reason; retries are not used to hide failures.

---

## 9. Delivery order for the agent

1. Create `tests/phase0_tests/` skeleton, `criteria.yaml`, the gate runner and report generator in both repositories; commit the first (mostly MISSING) `PHASE0_STATUS.md`.
2. Add fixtures (golden, negative skeleton, corrupt_store, legacy) and the shared-fixture drift check.
3. Implement ScriptIt tests for V-17, V-18, V-19, V-25 first (data safety), then V-20, V-21, V-24, V-29.
4. Implement engine tests V-01, V-02, V-04, V-16 as the parser and compiler appear (test-first), then the rest in task order.
5. Implement integration tests (V-22.05, V-30, S12) when the bridge is live.
6. Add performance, native-build and third-party compatibility tests (V-23, V-27, V-28) on the reference Windows machine.
7. Run the gate after every merge; commit the status report; the owner signs the manual files as the corresponding checkpoints are reached.

**Definition of "Phase 0 perfectly complete":** `make phase0-gate` and `npm run phase0:gate` both exit 0, `PHASE0_STATUS.md` shows 30/30 criteria and all task checks PASSED, all manual files are approved, and `C3_gate_review.yaml` is signed.
