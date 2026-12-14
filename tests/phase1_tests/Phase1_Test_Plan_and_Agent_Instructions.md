# Phase 1 — Completion Test Plan and Coding-Agent Instructions

| | |
|---|---|
| **Version** | 1.0 — 14 December 2026 |
| **Derives from** | `Scripted_Phase1_Storyboard_Spine_and_LookDev_Implementation_Plan.md` (tasks P1-T01…T19; validation criteria P1-V-01…P1-V-24; exit gate §10), `Phase0_Test_Plan_and_Agent_Instructions.md` (method), PRD v1.1 + CR-S2 |
| **Purpose** | A test suite whose result *is* the Phase 1 completion status. If both gate runners are green and the manual sign-offs are recorded, Phase 1 is complete; otherwise the report names the open criterion. |
| **Resource profile** | Performance and budget tests run on **RP-LOCAL-A** (RTX 3050 Laptop 4 GB, 16 GB DDR4, Windows 11) until the owner announces RP-LOCAL-B (PRD D-038). |

---

## 1. Instruction to give your coding agent (copy as-is)

> In **both** repositories (`scripted` engine and `ScriptIt`/Scripted app) create `tests/phase1_tests/` next to the existing `tests/phase0_tests/`. Implement the Phase 1 completion tests exactly as specified in `Phase1_Test_Plan_and_Agent_Instructions.md`.
>
> Rules:
> 1. One test ID per catalogue row, named `P1-V<nn>-<nn>` (for example `P1-V05-03`); task checks use `P1-T<nn>-<nn>`. The ID appears in the test name and in `tests/phase1_tests/tracker/criteria.yaml`.
> 2. Tag every test with its criterion: pytest marker `@pytest.mark.p1("P1-V-05")` (engine); `describe("[P1:P1-V-22] …")` (Vitest/Playwright).
> 3. Implement `make phase1-gate` (engine) and `npm run phase1:gate` (app). Each runs the suite, merges results with `tracker/criteria.yaml` and `manual/*.yaml`, writes `tests/phase1_tests/reports/PHASE1_STATUS.md` and `phase1_status.json`, and exits non-zero unless every required criterion is **passed**.
> 4. The Phase 0 gate runs inside the Phase 1 gate (criterion P1-V-24); a red Phase 0 gate makes Phase 1 red.
> 5. Skipped, xfail, empty or `todo` tests count as **not passed**. A criterion with fewer mapped tests than its `min_tests` is **not passed**.
> 6. Every negative test includes a **control** (same input minus the defect passes).
> 7. Golden images, digests and plans are never auto-updated in CI; they change only in a commit that states why.
> 8. Tests that need Blender run it **headless with the pinned version** recorded in the toolchain fingerprint; if the pinned Blender is absent the test **fails** (it does not skip).
> 9. No network access in any test, except where §6 names it. LLM or vision-model calls are forbidden in every test except `P1-V21-*` checks that assert their absence.
> 10. Do not weaken, delete or skip a test to turn the gate green; fix a wrong test in a separate commit with the reason.
> 11. Commit the generated `PHASE1_STATUS.md` after each milestone.
> 12. Work test-first for P1-T03 (command API), P1-T04 (units), P1-T05 (plan/digest), P1-T10 (render job).

---

## 2. Folder layout (create in both repositories)

```
tests/
├── phase0_tests/                    # already exists; must stay green
└── phase1_tests/
    ├── README.md                    # how to run, how to read the report, GPU/Blender requirements
    ├── tracker/
    │   ├── criteria.yaml            # P1-V-01…24 + task checks: repo, min_tests, kind (auto|manual|measured), blocking_gate
    │   └── traceability.csv         # test id → criterion → task → requirement (generated, committed)
    ├── manual/                      # owner sign-offs (YAML)
    │   ├── C1-0_bridge_and_api.yaml
    │   ├── C1-1_G3_environment.yaml
    │   ├── C1-2_G2_character.yaml
    │   ├── C1-3_visual_contract.yaml
    │   ├── C1-4_G4_storyboard.yaml
    │   ├── C1-5_revision_demo.yaml
    │   └── C1-6_gate_review.yaml
    ├── fixtures/
    │   ├── staging_ir/              # approved Staging IR for sample_p0 and real_scene_01 (from Phase 0 outputs)
    │   ├── plans/                   # golden Command Plans + expected scene digests
    │   ├── bindings/                # golden anchor bindings (classroom)
    │   ├── manifests/               # golden render manifests; fault-injection packages (missing asset, wrong Blender,
    │   │                            #   absolute path, path-case clash, CRLF, VRAM overrun, secret present)
    │   ├── scenes/                  # benchmark scene (look-dev), minimal scene for unit tests
    │   ├── golden_images/           # reference panels/frames + tolerances.yaml
    │   ├── assets/                  # tiny licence-clean test assets + registry records (cleared / unknown / blocked)
    │   └── negative/                # one failing input per QA / command / build error code with controls
    ├── engine/                      # pytest: test_p1v01_command_api.py … test_p1v21_no_llm.py
    ├── blender/                     # tests executed inside headless Blender via the runner
    ├── app/                         # Playwright specs for UI workspaces (app repo)
    ├── integration/                 # staging IR → plan → build → render → gallery → approval
    ├── measure/                     # measurement scripts that write evidence files (budgets, Level B)
    └── reports/                     # PHASE1_STATUS.md, phase1_status.json, junit XML, measurement evidence
```

`fixtures/staging_ir` is generated from the Phase 0 sample and the real scene by the Phase 0 pipeline and then **frozen**; a CI check fails if it differs from a fresh regeneration unless the commit explains the Phase 0 change.

---

## 3. How completion is computed

`criteria.yaml` entry (example):

```yaml
- id: P1-V-05
  title: Anchor completeness and accuracy
  repo: engine
  kind: auto                 # auto | manual | measured (needs an evidence file under reports/)
  min_tests: 5
  tasks: [P1-T06]
  blocking_gate: true
  needs_blender: true
```

Status per criterion: **PASSED** (≥ `min_tests` mapped tests, all passed, none skipped; `manual` also needs an approved owner file; `measured` also needs a valid evidence file) · **FAILED** · **MISSING** (too few tests) · **PENDING-MANUAL** · **PENDING-MEASURE**.
**Phase 1 complete** = every criterion PASSED, every task check PASSED (P1-T18 only if triggered), `C1-6_gate_review.yaml` signed. Hold conditions (P1-V-02, 05, 06, 10, 19, 21) are listed first.

`PHASE1_STATUS.md` contains: summary (`n/24 passed`), criteria table, task table, open manual sign-offs, open measurements, the Phase 0 gate result, and a gate verdict line.

---

## 4. Test conventions

- **Engine:** pytest, hypothesis (property tests), `pytest-socket` (block network), golden files compared byte-for-byte, `--randomly` ordering; Blender-dependent tests invoke the runner as a subprocess and fail if the pin differs from `toolchain.lock`.
- **Blender side:** tests in `blender/` run inside headless Blender through the runner and report JSON results; the pytest wrapper asserts them.
- **App:** Vitest for logic, Playwright (Windows) for workspaces; axe-core for accessibility.
- **Determinism checks:** subprocess runs with different `TZ`, `LANG`, working directory, input ordering, and a fresh virtual environment.
- **Clocks, randomness, IDs:** injected; no test depends on wall-clock time.
- **Image comparison:** SSIM plus a secondary perceptual metric; thresholds come from `fixtures/golden_images/tolerances.yaml`, which is produced by P1-T16 and then frozen. Exact-hash comparison is used wherever the approved Level B policy says outputs are identical.
- **Measured criteria** write evidence (`reports/evidence/<criterion>.json`: machine fingerprint from `doctor`, Blender version, timings, memory) and the gate validates schema and presence.

---

## 5. Test catalogue

⛔ = hold condition. Counts are minimums.

### 5.1 Engine and Blender criteria

| Criterion | Tests | Fixtures | Pass condition |
|---|---|---|---|
| **P1-V-01 Command API conformance** (min 14) | `P1-V01-01…13` one test per command (`scene.create`, `env.load`, `env.bind_anchor`, `prop.place`, `entity.place`, `entity.set_attire`, `entity.set_pose`, `shot.create`, `camera.set`, `light.apply_preset`, `render.configure`, `scene.digest`, `scene.save`): valid input accepted; unknown field, missing field, out-of-range value, wrong type rejected with the documented error code · `-14` calling each command twice yields the same digest (idempotency) · `-15` unknown command rejected · `-16` generated JSON Schema equals committed schema · `-17` error-code table in `docs/command_api.md` equals the code catalogue | negative | 100% of commands |
| **P1-V-02 Plan determinism (Level A)** ⛔ (min 7) | `P1-V02-01` plan from the same Staging IR ×20 is byte-identical · `-02` clean virtual environment · `-03` shuffled input dictionary/file order · `-04` different working directory · `-05` different `TZ`/`LANG` · `-06` manifest byte-identical under the same variants · `-07` plan hash unchanged when only an unrelated shot changes elsewhere (stable ordering) | staging_ir | Byte-identical |
| **P1-V-03 No floats / no absolute paths** (min 5) | `P1-V03-01` schema scan of plans, bindings, manifests: no JSON floats · `-02` no absolute paths (Windows drive letters, UNC, POSIX roots) · `-03` fixed-point round-trip: µm ↔ metres, µdeg ↔ degrees, ppm ↔ scale within tolerance over 10,000 generated values · `-04` lens in µm reproduces focal length exactly for the integer-mm inputs of the corpus · `-05` injecting a float or absolute path is rejected with the right error code | plans, manifests | Zero occurrences |
| **P1-V-04 Scene build correctness** (min 6) | `P1-V04-01` build the sample scene in headless Blender; read-back digest equals the expected digest from the plan · `-02` same for the real scene · `-03` digest is stable across 5 repeated builds and a Blender restart · `-04` deliberately alter one transform after build → verification fails with `C-VER-001` · `-05` digest covers objects, collections, cameras, lights, material IDs (schema check) · `-06` build uses only plan data (environment preferences/addons dirs changed → same digest) | plans, scenes | 100% |
| **P1-V-05 Anchor completeness and accuracy** ⛔ (min 7) | `P1-V05-01` every declared anchor of every location in the corpus has a binding (E-BND-001 otherwise) · `-02` placement error ≤ 1 mm for every placed entity (QA-PLC-001) · `-03` two exclusive anchors inside clearance → E-BND-002 · `-04` binding changed after approval → approval stale · `-05` bindings come only from asset empties or director-set transforms (an engine-inferred binding is impossible: API offers no such path) · `-06` anchor outside valid volume → W-BND-003 where the asset defines one · `-07` qualified IDs resolve exactly (`LOC_X.anchor`) and ambiguous short names are rejected | bindings, scenes | 100% |
| **P1-V-06 No unanchored placement** ⛔ (min 4) | `P1-V06-01` entity without a director anchor → QA-PLC-002 and no placement is created · `-02` `entity.place` with a non-bound anchor → `C-PLC-001` · `-03` inherited placement (Phase 0 R-6) is applied only within a scene and carries a `DERIVED` label into the plan · `-04` no code path performs position search/solver (static check: the placement module imports no solver and offers no search function) | negative, staging_ir | Always caught; none created |
| **P1-V-07 Spatial relations** (min 6) | `P1-V07-01…06` one test per relation in the vocabulary (`behind`, `in_front_of`, `left_of`, `right_of`, `between`, `facing`, `near`, `on`, `attached_to`; group into ≥ 6 tests) in each reference frame (`camera`, `scene`, `character:<ID>`): satisfied → no finding; violated → QA-REL-001 with subject, object, frame in the message; controls included | negative, scenes | Satisfied or reported |
| **P1-V-08 Camera checks** (min 9) | `P1-V08-01` QA-CAM-001 subject outside frustum · `-02` QA-CAM-002 headroom/lookroom · `-03` QA-CAM-003 size band per declared `size` (each of the six sizes) · `-04` QA-CAM-004 180° rule across consecutive dialogue shots (and not across a scene boundary) · `-05` QA-CAM-005 camera inside geometry / no line of sight · `-06` preset resolution order: explicit director value > preset > `UNRESOLVED` (blocking in strict mode) · `-07` free-text notes contradicting a preset produce `W-CAM-NOTE` and are **not applied** · `-08` violations never modify the scene (digest before = after QA) · `-09` every vocabulary combination used in the corpus has a preset | negative, scenes | All codes demonstrated |
| **P1-V-09 Storyboard completeness** (min 6) | `P1-V09-01` every shot in the Staging IR has a panel · `-02` panel numbering/order equals the screenplay order · `-03` contact sheets group by scene/location · `-04` panel metadata complete (shot ID, source spans, plan hash, QA findings, render profile) · `-05` overlays are a separate layer: the approved image bytes contain no annotation · `-06` panels with proxies or `UNRESOLVED` values are labelled in metadata | integration | 100% |
| **P1-V-10 Revision isolation** ⛔ (min 6) | `P1-V10-01` X-01d: change one shot's `named_anchors` in the source, rebuild: **only that shot's** plan nodes, render and panel change; every other shot's hashes and image diffs are identical (zero diff) · `-02` unchanged shots are cache hits (build-graph log) · `-03` adjacent shots are re-checked and flagged if affected · `-04` approved shot is never overwritten: regeneration creates a new version, the old one is retained and marked superseded · `-05` revision history lists reason, change request, before/after hashes · `-06` the pipeline never writes to the screenplay source (file hash unchanged after a revision run) | integration | Only expected nodes rebuilt |
| **P1-V-11 Approval integrity** (min 5) | `P1-V11-01` approvals bind to the artefact hash · `-02` approve → edit input → approval shown stale (G2, G3, G4, visual contract each) · `-03` decisions and comments append-only (update/delete rejected) · `-04` a rejection requires a reason · `-05` comments never alter screenplay or director data | store | Always |
| **P1-V-12 Render job integrity** (min 10) | `P1-V12-01` manifest passes schema; `-02` preflight catches missing asset · `-03` wrong Blender version/hash · `-04` missing add-on · `-05` absolute path · `-06` path-case clash (Windows→Linux simulation) · `-07` CRLF/LF hazard · `-08` estimated VRAM/RAM/disk overrun · `-09` secret present in package (REQ-RB-09) · `-10` post-flight: frame count, dimensions, decodability, naming, gaps, metadata each detected on a corrupted output set · `-11` a failed post-flight blocks acceptance · `-12` job lifecycle states follow the allowed transitions only | manifests | All faults caught |
| **P1-V-13 Resume correctness** (min 5) | `P1-V13-01` interrupt at ≥ 10 random points (seeded, recorded): resume renders only missing/invalid frames · `-02` completed frames are never re-rendered (ledger + file mtimes/hashes) · `-03` final frame set equals an uninterrupted run (exact hashes, or within the approved Level B policy) · `-04` `submit` is idempotent on the manifest hash · `-05` bounded retries record causes; `cancel` stops cleanly | scenes | As stated |
| **P1-V-14 Portability checks (REQ-RB)** (min 6) | `P1-V14-01` render runs with no GUI and no user preferences (REQ-RB-01/04: temp profile dir, device chosen from the manifest) · `-02` package is self-contained: run with network disabled and no access outside the package (REQ-RB-08) · `-03` no absolute paths (REQ-RB-03) · `-04` pinned Blender/add-ons/lockfile recorded (REQ-RB-02/05) · `-05` package creation and manifest are deterministic (REQ-RB-10) · `-06` package contains nothing beyond what the render needs (REQ-RB-09 allow-list diff) | manifests | Pass |
| **P1-V-15 Determinism Level B measured** (kind: measured; min 4 + evidence) | `P1-V15-01` repeat render ×5 same machine: frame hashes recorded · `-02` after Blender restart/clean profile · `-03` CPU vs GPU where available · `-04` seed change produces different noise where expected (Cycles) · evidence file `reports/evidence/P1-V-15.json` with machine fingerprint, tolerance proposal and result | scenes | Measured and documented; tolerance policy approved (manual file `C1-3` or `C1-6` records approval) |
| **P1-V-16 Visual contract approved** (kind: manual + auto min 4) | `P1-V16-01` `visual_contract.v1.json` validates against its schema · `-02` benchmark frame hashes in the contract equal the approved frames in the store · `-03` preset versions in the contract exist in the Look-Dev Library · `-04` checklist fields (foreground/midground/background, atmosphere, scale cues, lighting direction) are present and true · manual `C1-3_visual_contract.yaml` approved | contract | Auto pass **and** signed |
| **P1-V-17 Engine decision recorded** (min 3) | `P1-V17-01` decision record for D-018 exists in the decision log with per-shot-type policy · `-02` it cites the measurement evidence files (time, VRAM, RAM, samples, denoiser) · `-03` portability note (Cycles/EEVEE headless availability) present | decision log | Present and cites evidence |
| **P1-V-18 Budgets recorded** (kind: measured; min 3 + evidence) | `P1-V18-01` time per frame, peak VRAM, peak RAM, disk per benchmark frame recorded on RP-LOCAL-A · `-02` budgets file validates (profile id, Blender version, settings) · `-03` if any benchmark frame exceeds the owner-accepted limit, an X-RC trigger record exists | benchmark scene | Present; within limits or trigger recorded |
| **P1-V-19 Licence gating** ⛔ (min 6) | `P1-V19-01` asset with `commercial_use: unknown` cannot be loaded (QA-LIC-001; `env.load` fails) · `-02` blocked licence cannot be cleared · `-03` incomplete record blocks use (REQ-LIC-04) · `-04` every asset referenced by any Phase 1 plan has a complete registry record (corpus scan) · `-05` attribution file generated from records only and matches · `-06` redistribution-restricted sources (e.g. Mixamo) are not referenced by any Phase 1 plan | assets | 100% |
| **P1-V-20 Proxy labelling** (min 4) | `P1-V20-01` entity without approved asset renders as the standard proxy with its ID · `-02` QA-PRX-001 raised and shown in panel metadata and gallery · `-03` a sequence containing proxies cannot be approved as "final" (G4 decision type is "storyboard with proxies") · `-04` proxy geometry/label is identical across runs (hash) | scenes | 100% |
| **P1-V-21 No LLM or network in build/render path** ⛔ (min 3) | `P1-V21-01` plan, build, QA, render and review modules run with sockets blocked · `-02` import audit: none of these modules imports HTTP, LLM or vision clients (the optional `vision_advisory` module is excluded and must not be imported by gate code) · `-03` full integration run with no proxy/DNS environment variables | integration | Passes |
| **P1-V-23 Image regression** (min 4) | `P1-V23-01` golden panels: SSIM and perceptual metric within `tolerances.yaml` · `-02` deliberately perturbed render (exposure, 1-pixel shift) fails the comparison (the test can fail) · `-03` golden update requires a commit message token (`golden-update:`) checked by a hook · `-04` thresholds file is frozen and hashed | golden_images | Within thresholds |
| **P1-V-24 Phase 0 regression** (min 1) | `P1-V24-01` runs `make phase0-gate` / `npm run phase0:gate` and requires exit 0 | — | Green |

### 5.2 App (UI) criterion

| Criterion | Tests | Pass condition |
|---|---|---|
| **P1-V-22 UI completeness** (min 12, Playwright on Windows) | `P1-V22-01` **G3 workspace**: floor-plan with all anchors, per-anchor close-ups, binding status badges (approved/stale/unresolved), licence summary; approve/reject/comment writes to the store · `-02` **G2 workspace**: turntable sheet, parameter sheet with `UNRESOLVED` items visible, licence summary · `-03` **Storyboard**: contact sheet, shot card shows storyboard text, source spans, anchors, camera, QA flags, render profile, proxy labels, version history · `-04` side-by-side comparison with previous version · `-05` **Look-Dev**: candidate looks side by side for the same shot, per-frame time/VRAM, checklist, approve benchmark frames · `-06` **Render jobs**: manifest summary, per-frame progress, failure causes, resume action · `-07` status bar shows G1…G4 state per scene/shot and stale approvals · `-08` a "show what will happen" preview appears before any action that voids approvals or starts an expensive render (P-25) · `-09` every director-entered field comes from the field schema (label, help, example, needed-by, provenance badge present; schema-driven test over all forms) · `-10` UI works with the engine absent: clear empty states, standalone features intact · `-11` accessibility: keyboard-only walkthrough of G3 → G4; axe-core has no serious/critical violations; contrast of tokens ≥ 4.5:1 in both themes; status never conveyed by colour alone · `-12` no embedded 3D viewport: the workspaces display only engine-generated images (static scan for WebGL/three.js usage) |

### 5.3 Task-level checks

| Task | Tests | Pass condition |
|---|---|---|
| **P1-T01** | `P1-T01-01` Blender launches headless via the pinned binary and records version/hash; `-02` asset library layout and LFS/DVC configuration present; `-03` `make phase1-gate` runs and writes a report | Bootstrap works |
| **P1-T02** | `P1-T02-01` runner executes a no-op plan end to end; `-02` bridge evaluation note exists with all TD-P1-01 criteria filled; `-03` runner rejects non-schema input (no arbitrary code execution path); `-04` `.blend` byte-reproducibility result recorded; manual `C1-0_bridge_and_api.yaml` | Decision recorded and signed |
| **P1-T03** | covered by P1-V-01 plus `P1-T03-01` generated docs equal committed docs | — |
| **P1-T04** | covered by P1-V-03; `P1-T04-01` `docs/coordinates.md` states axes, units, facing/camera conventions and the tests assert them (Z-up, metres, right-handed) | Conventions enforced |
| **P1-T05** | `P1-T05-01` every plan entry cites its source span and provenance class; `-02` a plan command derived from a `DEFAULT` keeps the label; `-03` plan generator rejects a Staging IR with blocking findings | Traceable |
| **P1-T06** | `P1-T06-01` environment loads only records with cleared licences; `-02` blockout fallback is built from owned primitives and labelled; `-03` no object is added that the screenplay or `@object` blocks do not specify; `-04` scale check (QA-SCL-001); `-05` shots at one location share one environment version; `-06` lighting text maps only through the approved preset table, unmapped text is `UNRESOLVED`; manual `C1-1_G3_environment.yaml` | Pipeline rules hold; G3 signed |
| **P1-T07** | `P1-T07-01` parameter sheet maps description → asset parameters, unmappable text stays `UNRESOLVED`; `-02` only attire variants declared in `@attire` exist; `-03` poses are stored data applied by command; `-04` no face rig or viseme controls exist (negative check); `-05` licence records complete; manual `C1-2_G2_character.yaml` | G2 signed |
| **P1-T08** | covered by P1-V-08; `P1-T08-01` tolerances recorded in the preset library and versioned | Library versioned |
| **P1-T10** | covered by P1-V-12/13/14; `P1-T10-01` pruning rule for non-approved renders defined and tested | Rules hold |
| **P1-T11** | `P1-T11-01` candidate looks differ only by technique (config diff check); `-02` benchmark scene has foreground, midground and background layers (scene digest check); `-03` experiment report contains engine comparison table (Workbench, EEVEE, Cycles); `-04` X-RC trigger evaluation recorded; manual `C1-3_visual_contract.yaml` | Contract signed |
| **P1-T12** | covered by P1-V-11; `P1-T12-01` static HTML contact sheet opens offline and shows approvals | Offline works |
| **P1-T13** | covered by P1-V-10; manual `C1-5_revision_demo.yaml` | Demo signed |
| **P1-T15** | `P1-T15-01` every QA code has a triggering test and a control; `-02` the vision-advisory report is written to a separate file and gate code never reads it; `-03` QA never mutates the scene | Catalogue complete |
| **P1-T16** | `P1-T16-01` Level B matrix and tolerance policy documents exist; `-02` `tolerances.yaml` produced and hashed; `-03` golden images regenerate only through the documented command | Frozen thresholds |
| **P1-T17** | covered by P1-V-19; `P1-T17-01` attribution file shipped with the Phase 1 report | Attribution present |
| **P1-T18** (only if triggered) | `P1-T18-01` decision report covers patterns P2/P3/P4: pinned Blender runs, Cycles GPU, EEVEE availability, per-device VRAM, transfer, resume after session loss, policy compliance; `-02` no adapter code exists unless a CR is recorded; `-03` no secrets in any notebook/package | Report only |
| **P1-T19** | `P1-T19-01` Phase 1 report contains results vs criteria, defects, deviations, decisions, risks; `-02` decision log current; PRD change requests recorded if any decision changed | Report complete |

---

## 6. Fixtures and measurement evidence

| Item | Content | Used by |
|---|---|---|
| `staging_ir/sample_p0`, `real_scene_01` | Frozen Staging IR from Phase 0 | V-02, 04, 05, 07, 09, 10 |
| `plans/*`, `scenes/*` | Golden Command Plans, expected digests, minimal and benchmark scenes | V-01…V-04, V-12…V-15 |
| `bindings/classroom.json` | Golden anchor bindings for `desk_left`, `window_wall`, `door_main` | V-05 |
| `manifests/faults/*` | One package per preflight fault, plus controls | V-12, V-14 |
| `assets/*` | Tiny licence-clean assets and registry records (cleared / unknown / blocked / incomplete) | V-19, V-20 |
| `golden_images/*` + `tolerances.yaml` | Reference panels/frames and thresholds | V-23 |
| `negative/*` | One failing input per code (`C-*`, `E-BND-*`, `QA-*`) with control | V-01, V-05…V-08 |
| `evidence/*.json` | Measurement outputs (`P1-V-15`, `P1-V-18`, benchmark timings) | measured criteria |
| Network exception list | Package installs and the pinned-Blender fetch in P1-T01 only | — |

Test-only dependencies (SSIM/perceptual metric libraries, image libraries, `pytest-socket`, Playwright, axe-core) are recorded in the licence registry before use. The tiny test assets are original or licence-clean and carry registry records.

---

## 7. Gate checklist and manual sign-offs

Automated gate items (all PASSED in `PHASE1_STATUS.md`): P1-V-01…P1-V-24, the task checks in §5.3 (T18 only if triggered), measured evidence files, and the Phase 0 gate.

Manual sign-off files (YAML, version-controlled):

```yaml
item: C1-3_visual_contract    # C1-0_bridge_and_api | C1-1_G3_environment | C1-2_G2_character | C1-4_G4_storyboard | C1-5_revision_demo | C1-6_gate_review
approved: true
by: <owner name>
date: 2027-01-15
evidence: reports/evidence/lookdev_gallery_export.html   # what was reviewed
approval_ref: approvals/<artefact_hash>                    # store record, so the sign-off binds to the exact artefact
notes: ""
```

| File | Confirms |
|---|---|
| `C1-0_bridge_and_api.yaml` | Bridge decision (X-01e) and command API v1 |
| `C1-1_G3_environment.yaml` | Environment and anchor bindings approved |
| `C1-2_G2_character.yaml` | Character, attire variants, poses approved |
| `C1-3_visual_contract.yaml` | Benchmark frames approved (the visual contract), D-018 decision, Level B tolerance policy |
| `C1-4_G4_storyboard.yaml` | Storyboard sequence approved (with proxy labels where applicable) |
| `C1-5_revision_demo.yaml` | Shot-revision demonstration accepted |
| `C1-6_gate_review.yaml` | Final gate review; valid only when every other item is PASSED |

The runner verifies each manual file's `approval_ref` against the state store (hash current, not stale); a stale approval makes the item **PENDING-MANUAL** again.

---

## 8. Quality rules for the tests themselves

- Each test has a one-line docstring/comment: `# Protects: P1-V-05, D-025`.
- **Mutation self-tests (`P1-META-01`):** the gate deliberately (a) shifts one anchor binding by 2 mm, (b) injects a float into a plan, (c) swaps a frame in a render set, (d) marks an asset `unknown`, (e) edits one shot's camera field, and verifies that V-05, V-03, V-12/13, V-19 and V-10 tests fail respectively.
- `P1-META-02`: `traceability.csv` regenerates identically and lists every criterion, task, REQ and decision ID in the Phase 1 plan with no orphan tests.
- `P1-META-03`: static scan: no skip/xfail/todo markers; no `time.sleep`-based synchronisation without a timeout assertion; no network imports in gate code.
- `P1-META-04`: every Blender-dependent test asserts the pinned Blender hash first.
- Flaky tests are fixed or removed with a recorded reason; retries never hide failures. GPU-dependent tests record the device from `doctor`; a test that needs a GPU **fails** on a machine without one (it is not silently skipped); CPU-only runs are allowed only for tests marked `cpu_ok` in `criteria.yaml`.

---

## 9. Delivery order for the agent

1. Create `tests/phase1_tests/` skeleton, `criteria.yaml`, gate runner and report generator in both repositories; commit the first (mostly MISSING) `PHASE1_STATUS.md`; wire the Phase 0 gate into P1-V-24.
2. Add fixtures that need no Blender: schemas, negative inputs, manifests with faults, licence-registry cases; implement P1-V-01, 02, 03 first (test-first).
3. Implement Blender-dependent tests (P1-V-04, 05, 06, 07, 08, 20) as the runner, plan generator and environment pipeline appear.
4. Implement render-job tests (P1-V-12, 13, 14) with fault injection and interruption drivers.
5. Implement review, revision and approval tests (P1-V-09, 10, 11) and the integration test staging IR → plan → build → render → gallery → approval.
6. Add measured criteria (P1-V-15, 17, 18) on RP-LOCAL-A and write evidence files; freeze `tolerances.yaml` (P1-V-23).
7. Add UI tests (P1-V-22) as workspaces land; run accessibility checks.
8. Add licence and no-LLM audits (P1-V-19, 21); run the mutation self-tests.
9. Run the gate after every merge; commit the status report; the owner signs the manual files at checkpoints C1-0…C1-6.

**Definition of "Phase 1 perfectly complete":** `make phase1-gate` and `npm run phase1:gate` both exit 0; `PHASE1_STATUS.md` shows 24/24 criteria and all task checks PASSED (including the embedded Phase 0 gate); all measured evidence files are valid; all manual files are approved against current (non-stale) artefact hashes; and `C1-6_gate_review.yaml` is signed.
