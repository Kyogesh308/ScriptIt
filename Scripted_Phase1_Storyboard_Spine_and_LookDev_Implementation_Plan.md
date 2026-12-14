# Scripted — Phase 1: Storyboard Spine and Look-Dev (Implementation Plan)

| | |
|---|---|
| **Document** | Phase 1 — Storyboard Spine and Look-Dev: Implementation Plan |
| **Version** | 1.0 (baseline for implementation after the Phase 0 gate) |
| **Date** | 13 December 2026 |
| **Status** | Derived from the PRD and the approved Phase 0 plan. Work begins when the Phase 0 exit gate (`C3_gate_review.yaml`) is signed; preparatory spikes marked *early* may start earlier without touching Phase 0 scope. |

## Derivation (PRD §0.2)

| | |
|---|---|
| **Derives from** | *Scripted — Master PRD v1.1* plus **CR-S2** (PRD v1.2 amendment record, Phase 0 plan v1.0 Appendix D); *Phase 0 — Foundations v1.0* (its outputs are this phase's inputs) |
| **Decisions implemented** | D-007, D-010, D-011, D-012, D-017, D-018 (resolved here), D-022 (deterministic side), D-024, D-025, D-028, D-031, D-032, D-035, D-036 (local backend), D-037, D-038, D-040(a); proposed D-041…D-045 (CR-S2) |
| **Principles served** | P-01…P-03, P-10, P-11, P-15…P-19, P-21; proposed P-22…P-25 |
| **Requirements implemented** | REQ-S3 (environments and anchor bindings), REQ-S5 (storyboard), REQ-RB-01…10 (local portability checks), REQ-Q-SB, REQ-Q-EO, REQ-Q-RR, REQ-Q-HA (G2, G3, G4 for the test sequence), REQ-LIC (first real asset imports), §11.2 (Look-Dev Library, visual contract), §13.2 (determinism B, spatial placement, visual quality) |
| **PRD roadmap outcomes (§15)** | Blender bridge + typed command API v1; first environment with anchor bindings; one stylised character (static, posed); camera presets + checks; storyboard panels via the review gallery; look-dev experiment → V1 visual contract and render-engine decision (D-018); shot-level revision |
| **Experiments** | X-01a, X-01b, X-01c, X-01d, X-01e, X-RJ, X-04a (start), X-RC (**conditional**) |
| **Open items it resolves** | D-018, D-034 (only if X-RC is triggered), D-035 (manifest promoted from Provisional), Q-07 (provisional defaults adopted), Q-20; Blender bridge choice |
| **Conflicts with PRD** | None. Where this plan adopts a provisional default the PRD left open, it is listed in §13. |

---

## 0. Entry criteria and inputs from Phase 0

Phase 1 consumes (does not rebuild) the following Phase 0 outputs. Any missing item is a hold.

| Input | Source | Used for |
|---|---|---|
| Frozen syntax v1 and IR schemas v1 (Screenplay IR, Staging IR) | P0-T02, T05, T06 | Shot list, placements, camera specs, asset requirements, anchor listings |
| Compiler and validator, error catalogue | P0-T06, T07 | The Command Plan is generated from a Staging IR with zero blocking findings |
| Build graph, state store, approvals (G1) | P0-T10, T11 | Staleness, approvals bound to hashes, event log |
| Licence and asset registry | P0-T12 | First real asset imports (environment, character, presets) |
| Toolchain pin, `doctor`, X-00a report (pinned Blender version, hardware profile, Level B tolerance policy) | P0-T15 | Blender version for the bridge and renders; budgets on RP-LOCAL-A |
| ScriptIt: shell, field framework, review workspace, engine bridge, export contract | P0-S01…S12 | Hosting for Phase 1's UI (§5.13) |
| Golden corpus (Appendix A sample, owner's real scene) | P0-T13, S12 | Phase 1 test productions |
| Active resource profile | PRD §1.6 | **RP-LOCAL-A** (RTX 3050 Laptop 4 GB, 16 GB DDR4, Windows 11) until the owner announces RP-LOCAL-B |

**Entry gate:** Phase 0 exit criteria met and signed; PRD v1.2 merged (CR-S2); Blender version pinned.

---

## 1. Objectives

| ID | Objective | PRD link |
|---|---|---|
| O-1.1 | A **typed command API v1** and a **headless Blender bridge** execute a deterministic **Command Plan** generated from the Staging IR; free-form `bpy` is never required. | D-010, §7.4 |
| O-1.2 | The first **environment** is built, scaled and **anchor-bound**: every declared anchor has a concrete transform, and the director approves it (G3). | D-025, S3, REQ-Q-EO |
| O-1.3 | **One stylised character**, static and posed, is approved (G2) and placed on the director's named anchors, with licence-clean provenance. | S2 (subset), D-023 |
| O-1.4 | A **camera preset library (shot grammar)** and **deterministic framing checks** (subject in frame, headroom, 180° rule, anchor placement) produce numbered **storyboard panels** per shot. | S5, REQ-Q-SB |
| O-1.5 | A **Look-Dev Library** and a **V1 visual contract** (owner-approved benchmark frames) are established, and the **render-engine policy** (D-018) is decided from measurements on the active profile. | §11.2, D-007, D-018 |
| O-1.6 | **Shot-level revision** works without side effects: one rejected shot is regenerated, adjacent shots are checked, approved shots are never overwritten silently. | D-012, S5 |
| O-1.7 | The **Render Job interface, job manifest and local backend** exist; rendering is idempotent, resumable and validated; portability checks (REQ-RB) run locally. | D-031, D-032, D-035, D-036 |
| O-1.8 | A **review gallery** in the Scripted UI lets the director approve, reject or comment on panels, anchor bindings and benchmark frames; approvals bind to hashes. | P-22, REQ-Q-HA |
| O-1.9 | **Determinism Level B is measured** for the Phase 1 toolchain (scene build and renders) and recorded. | §6.3, X-00a baseline |
| O-1.10 | Render **budgets** (time, VRAM, RAM, disk) are recorded against RP-LOCAL-A. | §13.4, R16 |

**Non-objectives (Phase 1 does not):** rig facial controls, visemes, voice, lip-sync (Phase 2); animation, locomotion, interactions (Phase 3); OTIO editing, grading, audio mix, final MP4 (Phase 4); remote rendering **implementation** (only the abstraction and, conditionally, the X-RC spike); embed a 3D viewport in the UI; auto-correct framing or invent staging; use an LLM to decide any creative or spatial value; add stages beyond S2 (subset), S3, S5 and the S8 render path.

---

## 2. Scope

### 2.1 In scope
1. Blender bridge selection (X-01e) and implementation; headless runner; typed command API v1 with schemas and error codes.
2. Command Plan generator (Staging IR → ordered command list), canonical and hashed; scene-state digest and verification.
3. Coordinate system, units, fixed-point conventions; anchor-binding data and the anchor-binding review (G3).
4. Environment pipeline: first location (the Phase 0 sample classroom), asset search/import with licence gating, scale and layout, anchors bound to transforms, Look-Dev lighting and atmosphere.
5. One stylised character: base selection or creation, attire variants as required by the sample, minimal posing armature, pose library (owned), G2 approval; labelled **proxy** stand-ins for other entities.
6. Camera Manager: shot-grammar presets, framing checks, camera specification from `camera` + `named_anchors` + `relations`.
7. Storyboard Manager: per-shot panel build, render (Workbench/flat or EEVEE per D-018 decision), contact sheets, shot numbering and grouping.
8. QA Engine (deterministic checks) and its report; optional vision-model second opinion as an *advisory* spike (D-022).
9. Look-Dev experiment (X-01a), Look-Dev Library v1, V1 visual contract, D-018 decision, hardware/time budgets.
10. Render Job interface, manifest schema v1 (promotes D-035), **local backend**, job ledger, resume, validation (pre-flight and post-flight).
11. Shot-level revision and staleness through the build graph; revision history.
12. Review gallery (Scripted UI workspace + static offline HTML contact sheets) writing approvals/comments to the state store.
13. Determinism Level B measurement for scene builds and renders; Phase 1 golden tests and image-diff regression.
14. Licence registry exercised on real assets; attribution output for Phase 1 assets.
15. X-RC (remote feasibility spike) **only if triggered** (§6.2).
16. Phase 1 test suite and gate runner (§9); Phase 1 report; Phase 2 plan draft after the gate.

### 2.2 Out of scope (deferred, with phase)
Face rig, visemes, expressions, voice (Phase 2) · hero-character performance (Phase 2) · motion kit, retargeting, interactions, continuity validation across animated shots (Phase 3) · OTIO, transitions, grading, audio, export (Phase 4) · remote backend adapters (Phase 4/5 unless X-RC triggers earlier work in the spike only) · packaging/archival (Phase 5) · constraint solver for placement (deferred and can never override director anchors, D-025) · storyboard publication formats (post-V1).

---

## 3. Architecture

### 3.1 Data flow (Phase 1 slice of PRD §7.1)

```
Staging IR (approved G1, hash H1)
   │  Command Plan generator (pure function: IR + asset library state + look-dev preset versions + toolchain pin)
   ▼
Command Plan (canonical JSON, hash H2)  ──►  Blender runner (headless)  ──►  scene state digest (hash H3) ──► verified vs plan
   │                                                                  └─►  .blend (build artefact, not the identity)
   ▼
Per-shot build:  environment ▸ props ▸ characters/proxies ▸ anchors ▸ camera ▸ lighting
   ▼
QA Engine (geometric checks) ──► findings
   ▼
Render Job (manifest, hash H4) ► Local backend ► frames + environment report ► post-flight validation
   ▼
Panels + contact sheets ──► Review gallery ──► approve / reject / comment (hash-bound) ──► State store
```

All steps up to the Blender runner are pure functions of their inputs and are Level A deterministic. Blender execution and rendering are Level B (measured). Artefact identity is the **hash of the plan and inputs**, not the `.blend` file bytes (`.blend` files are not assumed byte-reproducible; verified in X-01e).

### 3.2 Component design

| Component | Responsibility | Key design points |
|---|---|---|
| `command_api` | Schema-defined commands, validation, error codes | Pydantic v2 models → JSON Schema; versioned; every command is idempotent, declares preconditions and postconditions. |
| `plan` | Command Plan generator | Pure; stable ordering (scene → location → shot → entity id); no floats in the plan (fixed-point integers); hashed. |
| `bridge` | Headless Blender execution | One interface; selected implementation per X-01e; no arbitrary code execution by default; the same runner is used by local rendering. |
| `scene_digest` | Read-back of the built scene | Canonical JSON of objects, transforms (quantised), materials, cameras, lights; verifies the build against the plan. |
| `env_manager` | Environments and anchor bindings | Location registry; asset selection under licence rules; anchor → transform bindings; G3 data. |
| `char_manager` (subset) | One character, attire variants, poses | Static posed; identity spec; G2 data; proxies for others. |
| `camera_manager` | Shot grammar presets, framing checks | Parametrised, deterministic; violations reported, never auto-fixed. |
| `storyboard_manager` | Panel build/render/contact sheets | Shot identity, ordering and grouping; shot-level revision. |
| `qa` | Deterministic geometric checks | Catalogue `QA-*` (§5.12); optional vision second opinion kept separate. |
| `lookdev` | Look-Dev Library and visual contract | Presets as versioned data + `.blend` asset library; contract file with benchmark hashes. |
| `render` | Render Manager, Render Job interface, local backend, ledger | Manifest → job → frames; idempotent; resume; validation; per-shot profile (D-037). |
| `review` | Gallery data layer | Approvals, comments, versions, hash binding; static HTML export; used by the UI. |
| UI (Scripted app) | Workspaces for G2/G3/G4 and render status (§5.13) | Built on the ScriptIt shell and field framework; images generated by the engine, no embedded 3D viewport. |

### 3.3 Repository layout additions (engine repository `scripted`)

```
src/scripted/
├─ command_api/  (schemas.py, commands/*.py, errors.py)
├─ plan/         (generator.py, canonical.py)
├─ bridge/       (interface.py, <selected>.py, runner/blender_runner.py)
├─ scene/        (digest.py, units.py, coordinates.py)
├─ environment/  (locations.py, anchors.py, import.py)
├─ character/    (identity.py, attire.py, poses.py, proxy.py)
├─ camera/       (grammar.py, presets/*.json, checks.py)
├─ storyboard/   (panels.py, contact_sheet.py, revision.py)
├─ qa/           (geometric.py, catalogue.py, vision_advisory.py)
├─ lookdev/      (library.py, presets/*.json, contract.py)
├─ render/       (job.py, manifest.py, local_backend.py, ledger.py, validate.py)
└─ review/       (gallery.py, approvals.py, export_html.py)
assets/          (content-addressed library; Git-LFS or DVC for binaries, per the registry)
look_dev/        (Look-Dev Library source and benchmark scenes)
tests/phase1_tests/ (§9)
```

---

## 4. Technical decisions for Phase 1

All are **adopted defaults**; items marked *(experiment)* are confirmed or replaced by the named experiment, with criteria stated.

| # | Decision | Adopted default | Rationale / criteria |
|---|---|---|---|
| TD-P1-01 | Blender bridge *(X-01e)* | **Bespoke thin runner**: Blender started with `--background --python blender_runner.py`; JSON-RPC over stdio; executes only typed commands from the schema. Candidates (official Blender Lab MCP, `blender-remote`) are evaluated against the same criteria and adopted only if they beat it. | Criteria: headless on Windows, deterministic startup, schema-validated inputs, error propagation, batching/resume, no arbitrary code execution by default, licence, maintenance. The typed API is bridge-independent (PRD §7.4). |
| TD-P1-02 | Units and axes | Blender convention: right-handed, **Z-up**, **metres**; project config records them; character facing and camera conventions documented in `docs/coordinates.md`. | Matches the engine of record; avoids silent conversions. |
| TD-P1-03 | Numeric representation in plans and bindings | **Fixed-point integers**: lengths in micrometres, angles in micro-degrees, scale in parts-per-million; lens in micrometres (0.001 mm); Blender-side floats are derived from them. | Extends Phase 0 TD-06 (no floats in persisted IR) to the Command Plan (Level A). |
| TD-P1-04 | Artefact identity | Scene identity = hash(Command Plan + referenced asset hashes + Look-Dev preset versions + toolchain fingerprint). The `.blend` file is a build artefact. A **scene-state digest** read back from Blender verifies the build. | `.blend` byte-reproducibility is not assumed; verified in X-01e. |
| TD-P1-05 | Anchor binding storage | `anchor_bindings.<location>.v<N>.json`: qualified anchor id (`LOC_CLASSROOM.desk_left`) → position, yaw (and optional full rotation), clearance radius, notes; hashed; referenced by the Command Plan. | Anchors become concrete only here (S3); the director approves them (G3). |
| TD-P1-06 | Placement | `place_entity(entity, anchor, facing)` snaps the entity origin to the bound transform; facing comes from the screenplay/blocking data (or the anchor's default orientation, recorded as `DEFAULT` if used). The engine never searches for positions. | D-025. |
| TD-P1-07 | Entities without approved assets | Rendered as **labelled neutral proxies** (a standard capsule with the entity ID printed on it), flagged in QA and in the gallery; a sequence containing proxies cannot receive G4 as "final", only as "storyboard with proxies". | Keeps panels reviewable without inventing character design; D-026. |
| TD-P1-08 | Storyboard render look *(X-01a)* | Default: fast flat/Workbench-style panel for iteration; EEVEE (or the engine decided by X-01a) for look-dev frames. | D-018 decided by measured quality/time on RP-LOCAL-A. |
| TD-P1-09 | Final-quality engine *(X-01a)* | Candidates: EEVEE (version in the pinned LTS) and Cycles (CUDA/OptiX). Decision criteria: benchmark-frame approval, time per frame, peak VRAM/RAM on RP-LOCAL-A, portability to remote GPUs (Cycles expected to be the portable path; EEVEE headless availability unknown). | PRD §7.8.7. |
| TD-P1-10 | Image formats *(X-01a)* | Image sequences (D-017); PNG for panels; **EXR** for look-dev frames where depth/mist passes are needed; storage budget recorded. | PRD §7.6. |
| TD-P1-11 | Default frame settings (Q-07, provisional per D-028) | 16:9 landscape, 1920×1080 at 24 fps for benchmark frames; 960×540 for panels; all config-driven. | Cinematic landscape default; changes are configuration, not code. |
| TD-P1-12 | Render job manifest | Canonical JSON per PRD §7.8.3, schema v1, hashed, deterministic (REQ-RB-10); promoted from Provisional to Accepted when X-RJ passes. | D-035. |
| TD-P1-13 | Backend selection | Local backend only in Phase 1; owner-pinned `render_profile` per shot recorded in the manifest; no silent switching. | D-032, D-037. |
| TD-P1-14 | Review data | Approvals/comments in the state store keyed by (artefact hash, gate); comments never alter the screenplay or director data; a rejection stores a reason. | D-012, D-026. |
| TD-P1-15 | Asset library | Content-addressed storage; Git for text/config; Git-LFS or DVC for binaries (choice recorded in P1-T01); `.blend` for authored assets; glTF/GLB for imports. | PRD §7.6, §12. |
| TD-P1-16 | Image regression | SSIM (and a perceptual metric as secondary) with thresholds fixed from X-01a/Level B measurements; exact-hash comparison where the Level B policy says identical. | PRD §11.3. |
| TD-P1-17 | Vision QA | Optional, advisory, separate report; never a gate (D-022). | |

---

## 5. Specifications

### 5.1 Typed command API v1

Commands are schema-defined (JSON Schema generated from Pydantic models), versioned (`command_api: 1`), idempotent, and return `{ok, state_delta_hash, errors[]}`. Unknown commands, extra fields and out-of-range values are errors.

| Command | Purpose | Key parameters | Preconditions | Error codes |
|---|---|---|---|---|
| `scene.create` | New Blender scene for a screenplay scene | `scene_id`, units, fps, resolution | none | C-SCN-001 |
| `env.load` | Load/link a registered environment asset | `location_id`, `asset_id`, version | licence cleared; hash matches | C-ENV-001/002 |
| `env.bind_anchor` | Apply an approved anchor binding | `anchor_qualified_id`, transform | environment loaded | C-ANC-001 |
| `prop.place` | Place an object at an anchor or transform | `object_id`, `anchor` or `transform` | asset cleared | C-OBJ-001 |
| `entity.place` | Place a character/proxy on an anchor | `entity_id`, `anchor`, `facing` | anchor bound; entity asset or proxy available | C-PLC-001/002 |
| `entity.set_attire` | Select an attire variant | `entity_id`, `attire_id` | variant exists | C-ATT-001 |
| `entity.set_pose` | Apply a stored pose | `entity_id`, `pose_id` | pose compatible with rig | C-POS-001 |
| `shot.create` | Create a shot marker, camera and frame range | `shot_id`, `start_frame`, `end_frame` | scene exists | C-SHT-001 |
| `camera.set` | Apply a camera preset with targets and lens | `shot_id`, `preset`, `targets[]`, `lens_um` | shot exists; targets placed | C-CAM-001/002 |
| `light.apply_preset` | Apply a Look-Dev lighting/atmosphere preset | `scope` (scene/shot), `preset_id`, `version` | preset exists | C-LGT-001 |
| `render.configure` | Set engine/samples/denoise/seed/resolution/passes from a profile | `shot_id`, `profile_id` | profile defined | C-RND-001 |
| `scene.digest` | Read back the canonical scene state | `scope` | — | C-DIG-001 |
| `scene.save` | Save the build artefact | `path` (project-relative) | no absolute paths | C-IO-001 |

Rules: no command reads time, randomness or environment preferences; device selection is set only by `render.configure` from the manifest (REQ-RB-04). The Command API version, schemas and error codes are published in `docs/command_api.md` (generated).

### 5.2 Command Plan and scene-state digest
- The plan is an ordered list of commands with stable ordering: scene → environment → anchors → props → entities → shots (by shot order) → camera → lighting → render configuration.
- Each plan entry cites its **source** (Staging IR path/span and provenance class). A command whose parameters come from a `DEFAULT` or `DERIVED` value keeps that label.
- After execution, `scene.digest` produces canonical JSON (objects by name, transforms quantised to the fixed-point grid, light/camera parameters, material identifiers, collection membership). The digest must equal the **expected digest** computed from the plan for the quantised properties; mismatches are build errors (**C-VER-001**).
- The Command Plan hash (H2) and digest hash (H3) are build-graph nodes; staleness propagates from Staging IR changes at shot granularity (D-012).

### 5.3 Anchor binding (S3, G3)
- For each location, `env_manager` produces bindings for **every declared anchor**. Binding methods (all explicit, none automatic): (a) the director selects the transform in the anchor-binding view from a bound reference object or helper empty placed in the environment asset; (b) the environment asset ships named empties that match declared anchor names. The engine never infers anchors from geometry.
- Binding record: qualified id, position (µm), yaw (µdeg), optional pitch/roll, clearance radius (µm), source (`asset_empty` | `director_set`), approval state.
- **Validation:** all declared anchors bound (E-BND-001); no two exclusive anchors within clearance of each other (E-BND-002); anchor inside walkable/valid volume where the asset defines one (W-BND-003); binding unchanged since approval or approval is void (D-012).
- **G3 view:** top-down floor plan with anchors, plus per-anchor close-up renders; approve/reject/comment per binding (§5.13).

### 5.4 Environment pipeline (S3)
1. Identify locations in the Staging IR; group shots by location.
2. Search the registry/library for a base environment; evaluate licence (allow-list) and compatibility; import only records that are complete (REQ-LIC-04). If nothing suitable is found, build a **minimal blockout environment** from owned primitives and the director's location description, labelled as such.
3. Place furniture/props per the screenplay's spatial descriptions and `@object` blocks; anything not specified is not added (D-008). Set dressing beyond the screenplay is a *proposal* requiring approval (D-026).
4. Establish consistent scale and coordinate system; run the scale check (door height, desk height against a human-scale reference object).
5. Bind anchors (§5.3).
6. Apply Look-Dev lighting/atmosphere presets chosen by the director's `lighting` text mapped through an **owner-approved preset table** (a lookup from declared phrases to presets; unmapped text yields `UNRESOLVED`, never a guess).
7. Preview renders; store the approved environment version, bindings and previews; record licences.

**Rule (PRD S3):** shots in one location reference the same environment version; a state change is recorded as a state change, never as a new unrelated background.

### 5.5 Character subset (S2, G2)
- **Selection/creation:** reuse an owned or licence-clean stylised base where possible; otherwise build a minimal stylised base in Blender. No photorealistic humans (D-023).
- **Identity spec:** proportions, face/hair/clothing description exactly from the `@character` block; the build maps description → asset parameters through a **director-approved parameter sheet** reviewed at G2; free text that cannot be mapped is shown as `UNRESOLVED`, not interpreted.
- **Attire variants** required by the sample (`@attire`), nothing else.
- **Posing armature:** minimal body armature sufficient for static poses; **no face rig** and no viseme controls (Phase 2).
- **Pose library (owned):** standing idle, seated, a small set of neutral static poses; poses are stored data applied by `entity.set_pose`.
- **Proxies:** TD-P1-07.
- **G2 view:** turntable-style contact sheet (front, ¾, side, back, close-up face) with licence summary; approval binds to the asset hash.

### 5.6 Camera Manager and shot grammar (S5)
- **Presets** are parametrised JSON: for each `size` × `angle` × `movement` combination in the vocabularies — a camera placement rule relative to targets (distance as a multiple of subject height, height offset, yaw offset, lens), orientation rule, and framing target (subject region of frame). Movement presets in Phase 1 are **start/end frames of a move**, rendered as storyboard key frames (static key frames; animated moves are Phase 3).
- Inputs: `camera.size/angle/movement`, `lens_mm`, `named_anchors`, `relations`, director free-text `position_note` / `orientation_note` / `framing_note` (carried; notes that contradict a preset are shown in QA as `W-CAM-NOTE`, never applied).
- **Resolution order:** explicit director values → preset parameters → `UNRESOLVED` (blocking in strict mode). No preset parameter is invented outside the library; the library is versioned and owner-approved.
- **Checks (deterministic, §5.12):** subject in frame, headroom/lookroom tolerance, subject-size-in-frame band for the declared `size`, 180° rule across consecutive dialogue shots, no camera inside geometry, line-of-sight to subject.

### 5.7 Storyboard Manager
- Panel per shot: build scene state for the shot (environment ▸ props ▸ entities ▸ anchors ▸ attire/pose ▸ camera ▸ lighting), render, attach metadata (shot ID, source spans, plan hash, QA findings, render profile).
- **Numbering and grouping:** shot IDs come from the screenplay; contact sheets group by scene/location; order is the screenplay order.
- **Annotations on panels** (shot ID, anchors, QA flags) are rendered into a separate overlay layer, never into the approved image.
- **Panels with proxies or `UNRESOLVED` values** are labelled as such in the gallery.

### 5.8 Shot-level revision
- A rejection records the reason and, optionally, a **change request** tied to a screenplay field. The pipeline **never edits the screenplay**: the director changes the source (in ScriptIt) and re-exports, which stales only the affected shots via the build graph (D-029 versioned diff for the affected nodes).
- Revising a shot regenerates **only that shot's** plan nodes, renders and panel; unchanged shots are cache hits (D-012).
- Adjacent shots (previous/next in the scene) are re-checked by QA (continuity of placement inheritance, 180° rule) and flagged if affected.
- **Approved shots are never overwritten without explicit permission**; a new version is created, history retained, previous approvals shown as superseded.

### 5.9 Look-Dev Library and visual contract (§11.2)
- **Library contents (v1):** lighting rigs (e.g. window-key interior, practical-lamp, overcast exterior — names and settings finalised by the experiment, not decided here), atmosphere options (depth haze via mist/volume), depth-of-field settings, foreground/midground/background layering conventions, material sets for the stylised look, render profiles. Stored as versioned JSON presets plus a `.blend` asset library; each has a stable ID, version and hash.
- **Look-dev experiment X-01a** (§6.1) produces candidate looks that differ only by technique (lighting model, material approach, atmosphere method) so the owner chooses by looking, not by reading; **the owner approves** benchmark frames in the gallery.
- **Visual contract `visual_contract.v1.json`:** approved benchmark frame hashes, preset versions, render profile, engine, resolution/fps, depth/layering checklist (foreground/midground/background present; atmosphere present; scale cues present; lighting direction consistent with the screenplay), per-frame time/VRAM measurements. Later phases are measured against it.

### 5.10 Render Job interface, manifest and local backend
- **Interface (PRD §7.8.2):** `capabilities()`, `preflight(manifest)`, `submit(manifest)` (idempotent on the manifest hash), `status(job_id)`, `fetch(job_id)`, `cancel(job_id)`.
- **Manifest schema v1** (canonical JSON, hashed): job identity and idempotency key; project/scene/shot IDs and frame ranges; batch plan; scene reference (Command Plan hash + asset list with hashes and licence refs, or the saved `.blend` with project-relative assets); pinned Blender version and binary hash, add-ons, Python lockfile; render settings (engine, samples, denoiser, seed, resolution, fps, colour management, device policy, passes, output format and layout); resource requirements (min VRAM per device, RAM, disk, estimated time); expected outputs (frame count, dimensions, naming scheme); `render_profile` id. **No secrets, no absolute paths.**
- **Lifecycle:** `created → packaged → preflighted → submitted → running → output-ready → fetched → validated → accepted` with `failed`, `expired`, `cancelled` (PRD §7.8.5).
- **Local backend:** runs the pinned Blender via the bridge/runner on the active profile; per-frame ledger (frame hash, time, peak memory) in the state store; **resume renders only missing/invalid frames**; interrupted-render recovery tested (X-04a).
- **Preflight (REQ-RB-06):** package completeness and hashes, Blender version, add-ons, estimated VRAM/RAM/disk fit, path-case and line-ending checks simulating Windows → Linux, no network need.
- **Post-flight (REQ-RB-07):** frame count, dimensions, decodability, naming, no gaps, metadata; failures block acceptance.
- **Layout:** `renders/<shot_id>/frame_####.png|exr` + `metadata.json` + `environment_report.json`.
- **Portability:** every Phase 1 package passes the REQ-RB checks locally, so remote execution can later be added without changing other modules.

### 5.11 Review gallery and approvals
- **Gates in Phase 1:** G2 (character), G3 (environment and anchor bindings), G4 (storyboard sequence — storyboard-with-proxies label where applicable), plus the **visual-contract approval** (benchmark frames).
- Data: `approvals(artefact_hash, gate, decision, reason, by, at)`; `comments(artefact_hash, text, by, at)`; decisions are append-only; an approval is *stale* when the artefact hash is no longer current.
- Outputs: static HTML contact sheets (offline) and the in-app gallery view over the same data.

### 5.12 QA catalogue (deterministic)

| Code | Check | Severity |
|---|---|---|
| QA-PLC-001 | Entity origin within 1 mm of its bound anchor after placement | Error |
| QA-PLC-002 | Entity placed without a director anchor | Error |
| QA-PLC-003 | Two entities within clearance radius on the same exclusive anchor | Error |
| QA-GEO-001 | Entity or prop intersects environment geometry (bounding-volume test) | Warning |
| QA-CAM-001 | Declared subject not in camera frustum | Error |
| QA-CAM-002 | Headroom/lookroom outside the preset tolerance | Warning |
| QA-CAM-003 | Subject size in frame outside the band for the declared `size` | Warning |
| QA-CAM-004 | 180° rule violated across consecutive dialogue shots | Warning |
| QA-CAM-005 | Camera inside geometry or no line-of-sight to subject | Error |
| QA-REL-001 | A declared relation (`behind`, `left_of`, …) is not satisfied in the reference frame | Error |
| QA-SCL-001 | Scale check against reference object fails | Warning |
| QA-PRX-001 | Panel contains a proxy entity | Info (shown in gallery) |
| QA-LIC-001 | Asset used without a cleared licence record | Error (blocks) |
| QA-VER-001 | Scene-state digest differs from the plan's expected digest | Error |

Tolerances (headroom, size bands) are fixed in P1-T08 from the shot-grammar library; QA never changes the scene, it only reports. The optional vision second opinion lives in a separate report (`vision_advisory.json`) and can never approve or reject.

### 5.13 UI deliverables (P-22)

All workspaces live in the Scripted application on the ScriptIt shell and field framework (design tokens from `UI.md`). They display **engine-generated images**; there is no embedded 3D viewport.

| Workspace | Purpose | Key elements |
|---|---|---|
| **Environment and Anchors (G3)** | Review the environment, anchor bindings and licences | Floor-plan view of anchors, per-anchor close-ups, binding status badges (approved / stale / unresolved), licence summary, approve/reject/comment |
| **Character (G2)** | Review the character, attire variants and poses | Turntable sheet, parameter sheet with `UNRESOLVED` items, licence summary |
| **Storyboard** | Review panels per scene | Contact sheet, shot card (storyboard text, source spans, anchors, camera, QA flags, render profile), proxy/UNRESOLVED labels, version history, side-by-side with previous version |
| **Look-Dev** | Choose and approve the visual contract | Candidate looks side by side at the same shot, per-frame time/VRAM, depth/layering checklist, approve benchmark frames |
| **Render jobs** | See job state | Manifest summary, per-frame progress, failures with causes, resume, environment report |
| **Status bar / readiness** | Pipeline status everywhere | G1…G4 status per scene/shot, stale approvals, blocking findings; "Show what will happen" preview before any approval-voiding or expensive action (P-25) |

Every director-entered field in these workspaces comes from the field schema (field framework): label, help, example, needed-by stage, provenance badge.

### 5.14 Licensing in Phase 1
First real assets are imported here. Every asset requires a complete registry record (REQ-LIC-01) before use; `commercial_use: unknown` blocks (QA-LIC-001); redistribution-restricted sources (e.g. Mixamo) are not used in Phase 1; attribution file generated from the registry accompanies the Phase 1 report.

---

## 6. Experiments

### 6.1 Required experiments

| ID | Objective | Procedure (summary) | Acceptance / decision |
|---|---|---|---|
| **X-01e** Bridge options | Choose the Blender bridge | Implement the bespoke runner; evaluate the official Blender Lab MCP and `blender-remote` against TD-P1-01 criteria on Windows with the pinned Blender; test startup time, batching, error propagation, determinism of the scene digest, safety (no arbitrary exec by default) | Adopt/modify/reject recorded; typed API unchanged; `.blend` byte-reproducibility result recorded (TD-P1-04) |
| **X-RJ** Render Job interface | Validate interface, manifest, local backend, portability checks | Build manifest; run preflight with injected faults (missing asset, wrong Blender, absolute path, case clash, VRAM overrun); render; kill mid-job; resume | Manifest deterministic (Level A); faults detected; resume renders only missing frames; D-035 promoted |
| **X-01a** Look-dev | Establish the visual contract and decide D-018 | Build the benchmark scene (classroom, layered foreground/midground/background); produce candidate looks (technique variants); render with Workbench, EEVEE and Cycles at defined settings; record time, peak VRAM/RAM, sample counts, denoiser, passes; owner approves benchmark frames in the gallery | Visual contract file written; D-018 decided per shot type; budgets recorded; if RP-LOCAL-A cannot reach the approved frames within a tolerable time → trigger **X-RC** |
| **X-01b** Environment with anchor binding | Prove environment + anchors pipeline | Import/blockout the classroom; bind all declared anchors; verify placement accuracy; scale check; G3 review | 100% anchors bound; QA-PLC-001 passes; G3 approved |
| **X-01c** Storyboard generation | Same environment + approved character across all sample shots | Generate all panels for the sample scene and the real scene; run QA; contact sheets; G4 (with proxy labels) | Every shot has a panel; checks pass or are reported; owner approves |
| **X-01d** Shot revision | Revise one shot without damaging others | Reject one shot; change one `named_anchors`/camera field in the source; re-export; regenerate; compare all other shots by image diff and hashes; check adjacent shots | Only the affected shot changes; others cache-hit; history retained; no silent overwrite |
| **X-04a** (start) Render shot ranges and interruption | Prove frame-range batching and recovery | Render a multi-shot sequence; interrupt at random points (≥ 10 trials); resume; validate | No re-render of completed frames; final frame sets identical to an uninterrupted run (per the Level B policy) |

### 6.2 Conditional experiment X-RC (remote render feasibility)
- **Trigger:** X-01a shows RP-LOCAL-A cannot reach the owner-approved benchmark frames at an acceptable render time/VRAM, **or** the owner announces that remote rendering should be explored.
- **Time-boxed spike:** per PRD §7.8.9 patterns P2/P3/P4 only; confirm pinned Blender runs on the platform, Cycles GPU works, EEVEE availability, per-device VRAM, package transfer, resume after session loss, output retrieval, policy compliance (D-039). Output is a decision report (D-034); no adapter is built in Phase 1 unless the report recommends it and the owner approves via CR.
- **If not triggered:** X-RC runs at the start of Phase 4 per D-040. Quotas and availability are read at execution time, never hard-coded.

---

## 7. Work breakdown

Sizes: **S** · **M** · **L**. No calendar estimates; sequencing by dependency. "Done" means acceptance criteria **and** the mapped tests pass.

| ID | Task | Depends | Size | Outputs | Acceptance criteria |
|---|---|---|---|---|---|
| **P1-T01** | Phase 1 bootstrap: repo additions, asset library layout, Git-LFS/DVC decision, Blender pinned and recorded, `tests/phase1_tests/` skeleton and gate runner | Phase 0 gate | S | Layout, tooling | `make phase1-gate` runs (mostly MISSING); Blender launches headless via the pin. |
| **P1-T02** | Bridge spike and decision (X-01e): bespoke runner + candidate evaluation | T01 | M | `bridge/`, evaluation note | Decision recorded; runner executes a no-op plan end to end. |
| **P1-T03** | Command API v1: schemas, validation, error codes, generated docs | T01 | M | `command_api/`, `docs/command_api.md` | Every command has schema, positive/negative tests, idempotency test. |
| **P1-T04** | Units, coordinates, fixed-point conventions; `docs/coordinates.md` | T01 | S | `scene/units.py`, docs | Round-trip fixed-point ↔ Blender within tolerance; no floats in plans (schema scan). |
| **P1-T05** | Command Plan generator + scene-state digest + verification | T02, T03, T04, Phase 0 | L | `plan/`, `scene/digest.py` | Plan byte-identical across runs/environments; digest matches expected for the sample. |
| **P1-T06** | Environment pipeline + anchor binding + QA placement checks (X-01b) | T05 | L | `environment/`, bindings | All declared anchors bound; QA-PLC-001/002/003 pass; scale check passes. |
| **P1-T07** | Character subset: identity spec, parameter sheet, attire, poses, proxy (G2) | T05 | L | `character/` | One approved character; proxies render labelled; licence records complete. |
| **P1-T08** | Camera Manager: shot-grammar library, preset resolution, framing checks | T05 | L | `camera/` | Presets for every vocabulary combination used in the corpus; QA-CAM-001…005 and QA-REL-001 tested with positive/negative cases; tolerances recorded. |
| **P1-T09** | Storyboard Manager: panel build/render, contact sheets, numbering/grouping, overlays | T06, T07, T08 | L | `storyboard/` | Panels for all sample shots; metadata complete; overlays separate from images. |
| **P1-T10** | Render Job interface, manifest v1, local backend, ledger, preflight/post-flight (X-RJ, X-04a start) | T02, T05 | L | `render/` | Faults detected; resume correct; manifest deterministic; REQ-RB-01…10 checks pass locally. |
| **P1-T11** | Look-Dev Library v1 + look-dev experiment (X-01a) + visual contract + D-018 decision + budgets | T06, T08, T10 | L | `lookdev/`, report | Owner-approved benchmark frames; contract file; decision and budgets recorded; X-RC trigger evaluated. |
| **P1-T12** | Review gallery data layer, approvals, comments, static HTML export | T09 | M | `review/` | Approvals bind to hashes; stale detection; append-only history; offline HTML works. |
| **P1-T13** | Shot-level revision, staleness integration, adjacent-shot checks (X-01d) | T09, T12, Phase 0 graph | M | `storyboard/revision.py` | Only the affected shot regenerated; others cache hits; no silent overwrite. |
| **P1-T14** | **UI:** Environment/Anchors (G3), Character (G2), Storyboard, Look-Dev, Render jobs, status bar (§5.13) | T06…T13, ScriptIt shell | L | Scripted app workspaces | All gate actions possible from the UI; field framework used; accessibility checklist (V-29-style) passes. |
| **P1-T15** | QA Engine catalogue, reports, optional vision advisory spike | T06, T08, T09 | M | `qa/` | Every QA code has a triggering test; advisory report never gates. |
| **P1-T16** | Determinism Level B measurement (scene build + renders) and golden/image-diff suite | T10, T11 | M | `tests/`, report | Level B matrix (repeat, restart, CPU/GPU if available) documented; thresholds for image regression fixed. |
| **P1-T17** | Licensing exercise: register all Phase 1 assets, attribution output | T06, T07 | S | Registry records, attribution file | Zero assets used without complete record. |
| **P1-T18** | Conditional X-RC spike (only if triggered) | T11 | M | Decision report | Report per §6.2; no adapter built without CR. |
| **P1-T19** | Phase 1 test suite completion, gate runner, Phase 1 report, Phase 2 plan draft | all | M | `tests/phase1_tests/`, report | §8–§10 satisfied. |

**Critical path:** T01 → T02/T03/T04 → T05 → T06/T07/T08 → T09 → T10 → T11 → T12 → T13 → T14 → T19. T10 can start after T02/T05; T16 follows T10/T11. **T02 and T11's benchmark-scene preparation should start early** because X-01a drives the engine decision and the X-RC trigger.

**Checkpoints with the owner**
- **C1-0:** bridge decision and command API v1 (T02/T03).
- **C1-1 (G3):** environment and anchor bindings approved.
- **C1-2 (G2):** character approved.
- **C1-3:** benchmark frames approved — the **visual contract** and D-018.
- **C1-4 (G4):** storyboard sequence approved (with proxy labels where applicable).
- **C1-5:** shot-revision demonstration (X-01d).
- **C1-6:** Phase 1 gate review.

---

## 8. Validation criteria

| ID | Criterion | Method | Threshold |
|---|---|---|---|
| P1-V-01 | **Command API conformance** | Schema tests: unknown/extra/out-of-range inputs rejected; idempotency | 100% of commands |
| P1-V-02 | **Plan determinism (Level A)** | Repeat, clean env, shuffled input order, other cwd/locale/timezone | Byte-identical plan and manifest |
| P1-V-03 | **No floats / no absolute paths** in plans, bindings, manifests | Schema/regex scan | Zero occurrences |
| P1-V-04 | **Scene build correctness** | Digest read-back equals expected digest | 100% on the sample and real scene |
| P1-V-05 | **Anchor completeness and accuracy** | All declared anchors bound; placement error ≤ 1 mm | 100% |
| P1-V-06 | **No unanchored placement** | QA-PLC-002 and negative tests | Always caught; none created |
| P1-V-07 | **Spatial relations** | QA-REL-001 on sample shots; negative cases | Declared relations satisfied or reported |
| P1-V-08 | **Camera checks** | QA-CAM-* positive/negative suite | All codes demonstrated |
| P1-V-09 | **Storyboard completeness** | Every shot in the Staging IR has a panel; numbering/order match | 100% |
| P1-V-10 | **Revision isolation** | X-01d: change one shot; image/hashes of all others unchanged | Only expected nodes rebuilt; zero diffs elsewhere |
| P1-V-11 | **Approval integrity** | Approve → edit → approval stale; no silent overwrite | Always |
| P1-V-12 | **Render job integrity** | Preflight fault injection; post-flight validation; frame count/dimension/decodability | All faults caught |
| P1-V-13 | **Resume correctness** | ≥ 10 random interruptions | No completed frame re-rendered; outputs equal an uninterrupted run per Level B policy |
| P1-V-14 | **Portability checks (REQ-RB)** | Path/case/line-ending simulation; self-contained package; no network | Pass |
| P1-V-15 | **Determinism Level B measured** | Frame hashes across repeats/restart (and CPU/GPU if available) | Measured and documented; tolerance policy approved |
| P1-V-16 | **Visual contract approved** | Owner approval in the gallery; contract file complete | Signed |
| P1-V-17 | **Engine decision recorded** | D-018 decision with measurements | Present and approved |
| P1-V-18 | **Budgets recorded** | Time/VRAM/RAM/disk per benchmark frame on RP-LOCAL-A | Present; within owner-accepted limits or X-RC triggered |
| P1-V-19 | **Licence gating** | Every Phase 1 asset has a complete record; unknown blocks | 100% |
| P1-V-20 | **Proxy labelling** | Proxies always flagged in gallery and QA | 100% |
| P1-V-21 | **No LLM in build/render path** | Network disabled; import audit | Passes |
| P1-V-22 | **UI completeness** | Playwright flows for G2, G3, G4, look-dev approval, render status, revision | All pass; accessibility checks |
| P1-V-23 | **Image regression** | SSIM/perceptual comparison of golden renders | Within thresholds fixed in T16 |
| P1-V-24 | **Phase 0 regression** | Phase 0 gate suite still green | Green |

---

## 9. Phase 1 test suite and tracking

Same method as Phase 0 (`Phase0_Test_Plan_and_Agent_Instructions.md`):

> Create `tests/phase1_tests/` in the engine and application repositories with `tracker/criteria.yaml` (P1-V-01…P1-V-24 and task checks), `fixtures/` (sample scene, real scene, benchmark scene, fault-injection packages, golden renders), `engine/`, `app/` (Playwright), `integration/`, `manual/`, `reports/`. Test IDs `P1-Vxx-nn`, markers/labels carry the criterion. `make phase1-gate` and `npm run phase1:gate` write `PHASE1_STATUS.md`; skipped/xfail/empty tests count as not passed; negative tests include controls; golden images never auto-update; the Phase 0 gate runs inside the Phase 1 gate (P1-V-24).

Manual sign-off files (YAML, as in Phase 0): `C1-1_G3_environment.yaml`, `C1-2_G2_character.yaml`, `C1-3_visual_contract.yaml`, `C1-4_G4_storyboard.yaml`, `C1-5_revision_demo.yaml`, `C1-6_gate_review.yaml`.

Test emphasis: command-plan determinism and fixed-point round-trips; digest verification; fault-injection for preflight/post-flight; interruption/resume; revision isolation by image diff; approval hash binding; every QA code with a control.

---

## 10. Completion requirements (exit gate for Phase 1)

Phase 1 is complete only when **all** are true:
1. P1-T01…T17 and T19 meet their acceptance criteria (T18 only if triggered).
2. P1-V-01…P1-V-24 pass; manual sign-offs C1-1…C1-6 recorded.
3. The **visual contract** (owner-approved benchmark frames) and the **D-018 render-engine decision** are recorded in the decision log and PRD (CR if any decision changed).
4. The sample scene **and the owner's real scene** produce a complete storyboard from the Staging IR, with every placement on a director anchor and all QA findings resolved or explicitly acknowledged.
5. Shot-level revision is demonstrated without side effects (X-01d).
6. Render Job interface, manifest v1 and local backend pass X-RJ/X-04a; D-035 promoted to Accepted.
7. Level B determinism is measured and the tolerance policy approved.
8. Budgets on RP-LOCAL-A are recorded; if RP-LOCAL-B has been announced, budgets are re-measured per D-038.
9. Phase 1 report written (results vs criteria, defects, deviations, decisions, risks, recommendations); decision log current; attribution file generated.
10. The Phase 2 implementation document is drafted from the PRD + Phase 1 report **only after** this gate.

**Hold conditions:** any failure of P1-V-02 (plan determinism), P1-V-05/06 (anchors), P1-V-10 (revision isolation), P1-V-19 (licences) or P1-V-21 (no LLM in path) blocks the gate.

---

## 11. Risks specific to Phase 1

| # | Risk | Mitigation |
|---|---|---|
| P1-R1 | RP-LOCAL-A (4 GB VRAM / 16 GB RAM) cannot reach the quality bar for finals (PRD R3/R16) | Measure early (X-01a); lightweight look-dev settings; per-shot profiles; trigger X-RC; RP-LOCAL-B on upgrade. |
| P1-R2 | Blender bridge instability or poor Windows behaviour | Bespoke runner as baseline; evaluation criteria; typed API is bridge-independent. |
| P1-R3 | `.blend` files not reproducible; scene hashing ambiguous | Identity from plan + inputs; digest verification (TD-P1-04); X-01e measures. |
| P1-R4 | Fixed-point ↔ Blender float mismatches create placement error | Quantisation tests; ≤ 1 mm tolerance; digest compares quantised values. |
| P1-R5 | Environment/character assets unavailable or licence-blocked | Blockout fallback built from owned primitives; registry gating; no Mixamo in Phase 1. |
| P1-R6 | Look-dev drifts into creative invention | Owner chooses among technique variants; presets table maps declared phrases only; `UNRESOLVED` instead of guesses. |
| P1-R7 | Framing checks too strict/loose | Tolerances in the versioned shot-grammar library, reviewed at C1-1…C1-4; violations are reported, never auto-fixed. |
| P1-R8 | Cross-backend visual mismatch later (PRD R19) | Portability checks now; Cycles portability recorded; one profile per shot. |
| P1-R9 | Scope creep into rigging/animation | Out-of-scope list (§2.2); CR process; static poses only. |
| P1-R10 | UI work expands (viewport temptation) | Engine-generated images only; workspaces limited to §5.13. |
| P1-R11 | Disk growth from frames/EXR | Budgets; content-addressed storage; pruning rules for non-approved renders defined in P1-T10. |
| P1-R12 | Remote platform distraction (PRD R22) | X-RC conditional and time-boxed; no adapters without CR. |

---

## 12. Phase 1 deliverables

1. Typed command API v1 (schemas, docs), Command Plan generator, scene-state digest, bridge implementation and decision note.
2. First environment (approved), anchor-binding data and G3 record; location registry.
3. One approved stylised character with attire variants and pose library; proxy entity; G2 record.
4. Camera shot-grammar library and framing checks; QA Engine and catalogue.
5. Storyboard panels, contact sheets, shot metadata and revision history; review gallery (in-app and static HTML).
6. Look-Dev Library v1, benchmark scene, **visual contract**, D-018 decision, budgets on RP-LOCAL-A.
7. Render Job interface, manifest schema v1, local backend, ledger, preflight/post-flight validation.
8. Level B determinism report; image-regression suite.
9. UI workspaces (§5.13).
10. `tests/phase1_tests/`, `PHASE1_STATUS.md`, manual sign-offs.
11. Phase 1 report, updated decision log, attribution file, and (if triggered) the X-RC decision report.

---

## 13. Decisions recorded (adopted defaults)

Changes before the relevant checkpoint go through the change-request process.

| Ref | Decision | Status |
|---|---|---|
| P1-D1 | Bespoke thin Blender runner is the baseline bridge; candidates may replace it only by beating it in X-01e. | Adopted (experiment-confirmed) |
| P1-D2 | Fixed-point integers in all plans, bindings and manifests; Blender Z-up metres. | Adopted |
| P1-D3 | Artefact identity = hash of plan + inputs; `.blend` is a build artefact; digest verification. | Adopted |
| P1-D4 | Proxies for entities without approved assets; sequences with proxies are "storyboard with proxies". | Adopted |
| P1-D5 | Default look-dev frame 1920×1080 at 24 fps, 16:9; panels 960×540 (Q-07 provisional, config-driven). | Adopted (provisional, D-028) |
| P1-D6 | QA is deterministic and non-correcting; vision QA advisory only. | Adopted (D-022) |
| P1-D7 | Revisions never edit the screenplay; the director changes the source in ScriptIt and re-exports. | Adopted |
| P1-D8 | UI shows engine-generated images; no embedded 3D viewport. | Adopted (CR-S2) |
| P1-D9 | X-RC runs only if triggered by X-01a (or announced by the owner); otherwise at the start of Phase 4. | Adopted (D-040) |
| P1-D10 | Sample scene and the owner's real scene are the Phase 1 test productions. | Adopted |

**Inputs used when available (not blockers):** RP-LOCAL-B announcement and OS; paid Colab status and account displays (only if X-RC runs); any existing environment/character references the owner wants considered (they are evaluated like other assets, never assumed).

---

## 14. Next steps (in order)

1. Pass the Phase 0 gate; merge PRD v1.2 (CR-S2); record the pinned Blender version.
2. **P1-T01** bootstrap; create `tests/phase1_tests/` and the gate runner.
3. Start **P1-T02** (bridge, X-01e), **P1-T03** (command API) and **P1-T04** (units) in parallel; prepare the X-01a benchmark scene early.
4. **P1-T05** plan generator and digest; **C1-0** checkpoint.
5. **P1-T06, T07, T08** in parallel (environment/anchors, character, camera), each with its QA checks; **C1-1** (G3) and **C1-2** (G2).
6. **P1-T09** storyboard; **P1-T10** render job and local backend; **P1-T11** look-dev, visual contract and D-018; evaluate the X-RC trigger; **C1-3**.
7. **P1-T12, T13, T15, T16, T17**: review data, revision, QA completion, Level B, licences; **C1-4**, **C1-5**.
8. **P1-T14** UI workspaces finalised and tested; **P1-T19** report and gate (**C1-6**).
9. Draft the **Phase 2 plan** (hero character rig, face rig, visemes, English voice experiment, alignment, lip-sync comparison) from the PRD and the Phase 1 report.

---

## Appendix A — Command Plan excerpt (shape, not final)

```json
{
  "command_api": 1,
  "plan_version": 1,
  "source_staging_ir_hash": "sha256:…",
  "scene": "SC001",
  "commands": [
    {"id": "c0001", "cmd": "scene.create",
     "args": {"scene_id": "SC001", "units": "metre", "fps_num": 24, "fps_den": 1, "res_x": 1920, "res_y": 1080},
     "src": {"ir_path": "scenes[0]", "prov": "DEFAULT", "default_id": "DFLT-FRAME-01"}},
    {"id": "c0002", "cmd": "env.load",
     "args": {"location_id": "LOC_CLASSROOM", "asset_id": "AST_ENV_CLASSROOM_01", "version": 1},
     "src": {"ir_path": "locations[0]", "prov": "DIRECTOR"}},
    {"id": "c0010", "cmd": "entity.place",
     "args": {"entity_id": "CHR_ARJUN", "anchor": "LOC_CLASSROOM.desk_left", "facing": {"yaw_udeg": 90000000}},
     "src": {"ir_path": "shots[0].placements[0]", "prov": "DIRECTOR", "span": {"start": 2841, "end": 2884}}},
    {"id": "c0020", "cmd": "camera.set",
     "args": {"shot_id": "SHOT_001", "preset": "wide.eye_level.static", "targets": ["CHR_ARJUN", "CHR_RAVI"], "lens_um": 35000},
     "src": {"ir_path": "shots[0].camera", "prov": "DIRECTOR"}}
  ]
}
```

## Appendix B — Render job manifest excerpt (shape, not final)

```json
{
  "manifest_version": 1,
  "job_key": "sha256:…",
  "project": "sample_p0", "scene": "SC001",
  "shots": [{"shot_id": "SHOT_001", "frame_start": 1001, "frame_end": 1096}],
  "scene_ref": {"command_plan_hash": "sha256:…", "assets": [{"id": "AST_ENV_CLASSROOM_01", "sha256": "…", "licence_record": "LIC-0001"}]},
  "toolchain": {"blender": "<pinned version>", "blender_sha256": "…", "addons": [], "python_lock_sha256": "…"},
  "render_profile": "RP-LOCAL-A.lookdev.v1",
  "settings": {"engine": "<per D-018>", "samples": 128, "denoiser": "…", "seed": 1, "res_x": 1920, "res_y": 1080,
               "fps_num": 24, "fps_den": 1, "device_policy": "OPTIX_OR_CUDA_EXPLICIT", "passes": ["z", "mist"], "format": "EXR"},
  "resources": {"min_vram_per_device_mb": 4096, "ram_mb": 8192, "disk_mb": 4096, "estimated_seconds": null},
  "expected": {"frames": 96, "width": 1920, "height": 1080, "naming": "frame_####.exr"},
  "network_required": false
}
```

## Appendix C — Visual contract sketch

```json
{
  "contract_version": 1,
  "benchmark_frames": [{"id": "BF-01", "hash": "sha256:…", "shot": "SHOT_002", "approved_by": "owner", "approved_at_ref": "approvals/…"}],
  "look": {"lighting_preset": "…@v1", "atmosphere_preset": "…@v1", "material_set": "…@v1", "dof_preset": "…@v1"},
  "render_policy": {"storyboard": "<engine>", "final": "<engine>", "resolution": "1920x1080", "fps": "24/1"},
  "checklist": {"foreground_midground_background": true, "atmosphere": true, "scale_cues": true, "lighting_direction_consistent": true},
  "measurements": {"seconds_per_frame_rp_local_a": null, "peak_vram_mb": null, "peak_ram_mb": null}
}
```
