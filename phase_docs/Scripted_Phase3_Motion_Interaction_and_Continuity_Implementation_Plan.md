# Scripted — Phase 3: Motion, Interaction and Continuity (Implementation Plan)

| | |
|---|---|
| **Document** | Phase 3 — Motion, Interaction and Continuity: Implementation Plan |
| **Version** | 1.0 |
| **Date** | 14 December 2026 |
| **Status** | Derived from the PRD, Phase 0 plan v1.0, Phase 1 plan v1.0, Phase 2 plan v1.0 and the Phase 2 run reports (including the NICKED-refined.pdf acceptance run). Work begins when the entry conditions in §0 are met. Items marked *early* may start before every Phase 2 sign-off is recorded. |

## Derivation

| | |
|---|---|
| **Derives from** | *Scripted — Master PRD v1.1* plus CR-S2; Phase 0, 1 and 2 plans; the Phase 2 acceptance run (`output/REPORT.md`) |
| **Decisions implemented** | D-001, D-003, D-004, D-007, D-008, D-009, D-026, D-032, D-038; P2-D2, P2-D5, P2-D6, P2-D9, P2-D11, P2-D14 |
| **Requirements implemented** | Body motion and interaction (PRD S7), camera moves, single-timeline continuity validation, revision invalidation, G6 for non-talking and mixed shots, G7 (scene animatic) where defined by the PRD |
| **Experiments** | X-03a…X-03e; X-04b (animated shot rendering on the active profile); X-RC only if triggered |
| **Conflicts with PRD** | None. Adopted defaults for open items are in §13. |

---

## 0. Entry criteria, inputs and Phase 2 debt

### 0.1 Inputs from earlier phases

| Input | Used for |
|---|---|
| Approved hero character, rig, attire variants, viseme contract v1 (Phase 2) | Motion is retargeted onto this rig; face tracks and body motion share one timeline |
| Environment with approved anchors and the walkable-area data (Phase 1, G3) | Locomotion targets and obstacle data |
| Command API v2, Command Plan, scene-digest verification | Extended to v3 for motion, camera moves and interactions |
| Frozen dialogue audio, alignment, viseme and expression tracks | Placed on the same shot timeline as body motion |
| Render Job interface, manifest, resume | Rendering animated shots |
| Look-Dev visual contract and engine decision (D-018) | Look of animated frames |
| Field framework, workspaces, tokens | New Motion, Blocking and Continuity workspaces |
| Resource profile | **RP-LOCAL-A** (RTX 3050 Laptop 4 GB / 16 GB DDR4 / Windows 11) until RP-LOCAL-B is announced |

### 0.2 Phase 2 debt carried into Phase 3

Each item below must be listed in `output/REPORT.md` of the Phase 2 pass with a status. **Blocking** items must be closed before the matching Phase 3 task starts.

| # | Debt item | Blocks | Treatment |
|---|---|---|---|
| DEBT-1 | Dialogue extraction accuracy on PDF imports: confirm why speaker cues moved from 592 to 482, and list what the 13 blocked lines were | P3-T01 (bootstrap only) | Verify against the PDF; record as importer limitation if heuristic. A screenplay authored in ScriptIt is the reference input for Phase 3 tests |
| DEBT-2 | Nine Phase 2 plan criteria marked `NOT-IMPLEMENTED` in the reconciliation | Per criterion (see below) | Each criterion is assigned to a Phase 3 task, or stays open with a reason |
| DEBT-3 | Voice route (X-02c), aligner decision, lip-sync backend comparison (X-02d) | None for motion work | Continue in parallel; Phase 3 uses the Phase 2 default pipeline |
| DEBT-4 | G2, G5, G6 owner approvals and Phase 0/1 sign-offs pending | P3-T09 (G6 for mixed shots) | Record against current hashes before the Phase 3 gate |
| DEBT-5 | Passes that were vacuous in the first run (P2-S07, S09, S11, S16 and related plan criteria) | None | Already corrected by the non-silence tests; keep them in the Phase 3 regression set |
| DEBT-6 | Previews so far show a placeholder character, not the approved rig | P3-T03 | Replaced by real rig output in this phase; every Phase 3 task must produce visible output |
| DEBT-7 | Loudness spread (−28.4 to −20.7 LUFS) | None | Normalisation belongs to Phase 4; measurement stays |

**Entry gate:** Phase 2 reconciliation file lists DEBT-1…7 with status; hero rig and viseme contract v1 exist as files with hashes; `make phase2-gate` and `npm run phase2:gate` are green; all earlier test suites still pass.

---

## 1. Objectives

| ID | Objective |
|---|---|
| O-3.1 | An **owned motion kit**: a versioned library of body-motion clips authored for the hero rig (idle, walk, turn, stop, sit, stand, pick up, put down, open/close door, gesture set), with metadata, contact definitions and licence records. |
| O-3.2 | **Retargeting-ready rig**: the Phase 2 body rig meets the naming, orientation and constraint conventions needed to play every clip and to retarget clips onto later characters. |
| O-3.3 | **Locomotion to anchors**: characters move between director-named anchors along deterministic paths that respect walkable areas and obstacles, with no foot sliding beyond tolerance. |
| O-3.4 | **Interactions**: sit/stand, pick-up/put-down, door open/close and hand-over, each with measurable contact accuracy against the target prop or anchor. |
| O-3.5 | **Director-driven action only**: every action traces to a director-authored block or action table entry. Prose in the screenplay is never parsed into actions (D-008, D-026). |
| O-3.6 | **Animated camera moves**: static, pan, tilt, dolly, track and orbit presets with integer parameters, eased by fixed tables, validated for framing and collisions. |
| O-3.7 | **Single-timeline composition**: body motion, face tracks, audio, camera and prop state resolve on one shot timeline per shot, and shots chain into a scene timeline. |
| O-3.8 | **Continuity validation**: a deterministic state machine tracks position, posture, held props, door states and attire across shots and flags violations. |
| O-3.9 | **Revision invalidation**: changing any input stales exactly the dependent motion, plan, preview and render artefacts and the approvals bound to them. |
| O-3.10 | **Visible output**: every Phase 3 task produces watchable previews in `output/`, and the first complete animated scene preview (with audio) is reviewed at G6 and G7. |

**Non-objectives:** music, ambience, SFX, final mix, grading, transitions, final MP4 packaging (Phase 4); remote rendering adapters (Phase 4/5); crowds or multiple simultaneous characters beyond what the sample and the first real scene need; facial performance beyond the Phase 2 contract; physics or cloth simulation; motion capture ingestion unless a licence-cleared dataset passes review; languages other than English; any LLM in the motion path.

---

## 2. Scope

### 2.1 In scope
1. Motion kit authoring and metadata schema; clip validation.
2. Rig conventions for retargeting; body-rig upgrades required by the kit.
3. Walkable-area and obstacle data from the environment; deterministic path planner on integer grids.
4. Locomotion synthesis from kit clips (blend, speed matching, turn-in-place, stops) with foot-contact handling.
5. Interaction library and interaction targets (seat anchors, prop grasp points, door hinge data).
6. Action vocabulary mapped from director blocks and the `actions:` table in project configuration; no syntax change unless the existing `@blocking` and `@intent` blocks cannot express an action (then a change request).
7. Camera move presets and a camera path validator.
8. Timeline composer and Command API v3.
9. Continuity state machine and QA catalogue extension.
10. Revision invalidation tests on the build graph.
11. Animated shot preview and final render through the Render Job interface; X-04b measurements.
12. UI workspaces (§5.12) and the output folder structure for review.
13. Phase 3 test suite, gate runner, report, Phase 4 plan draft after the gate.

### 2.2 Out of scope (deferred)
Music, ambience, SFX, mix, grading, titles, subtitles, transitions (Phase 4) · packaging and cloud (Phase 5) · additional characters beyond the sample's and the first real scene's cast, built from the same rig by parameter sheet · generative or inferred body language, gaze or blinks not authored by the director · retargeting to non-humanoid rigs.

---

## 3. Architecture

### 3.1 Data flow (Phase 3 slice)

```
Screenplay IR + director blocks (@blocking, @intent, @camera, @action table)  ─► Action plan (DIRECTOR/DERIVED/UNRESOLVED labelled)
        │
        ├─► Walkable map + obstacles (from approved environment)
        │        └─► Path planner (integer A*, fixed tie-breaks) ─► Path (waypoints in µm)
        │
        ├─► Motion kit clips + metadata ─► Motion synthesiser (blend, speed match, contacts) ─► Body motion track (per entity)
        │
        ├─► Camera preset + params ─► Camera track
        │
        ├─► Face/viseme/expression tracks + audio (Phase 2)
        ▼
Timeline composer (integer ms, rational fps) ─► Shot timeline ─► Scene timeline
        ▼
Continuity validator (state machine across shots)  ─► findings (errors block)
        ▼
Command Plan v3 ─► Blender runner ─► digest verification (C-VER-001) ─► Preview ─► G6 ─► Render Job ─► frames ─► G7 (scene animatic)
```

All steps before Blender are pure functions of their inputs (Level A). Blender evaluation and renders follow the Level A/B rules already established (plan hash identity; digest read-back; image tolerance for renders).

### 3.2 Component design

| Component | Responsibility | Key design points |
|---|---|---|
| `motion_kit` | Clip library and metadata | Each clip: id, version, frame rate, duration (ms), root motion data, foot-contact windows, loop points, tags, source (`owned` / `candidate`), licence record id, hash. |
| `rig_conventions` | Naming/orientation/constraint rules | Documented bone naming, rest pose, forward axis, IK/FK switch rules; contract tests. |
| `walkmap` | Walkable area and obstacles | Integer occupancy grid at a fixed cell size (default 100 mm) derived from approved environment geometry and director-placed props; cached by environment hash. |
| `pathing` | Deterministic path planner | Integer A* with fixed neighbour order and tie-breaks; string-pulled waypoints; clearance radius from character profile; output in µm. |
| `locomotion` | Walk/turn/stop synthesis | Speed from director data or the character profile default (labelled `DEFAULT`); stride matching; foot-plant markers; no foot sliding beyond tolerance. |
| `interaction` | Sit/stand/pick-up/put-down/door/hand-over | Targets expose contact points (seat anchor, grasp points, hinge axis); approach pose computed deterministically; attach/detach events logged as state changes. |
| `camera` | Presets and path validation | Presets are parameterised and eased by fixed integer tables; validator checks subject framing, near-plane and collision clearance. |
| `timeline` | Compose and resolve | One clock per shot; layers: body, face, audio, camera, prop state, events; scene timeline chains shots with explicit cut points only. |
| `continuity` | State machine and findings | Tracks position, facing, posture, hand contents, door states, attire, prop locations per entity; compares exit state of a shot with entry state of the next. |
| `command_api` v3 | New commands | Additive over v2; same validation and idempotency rules. |
| `invalidation` | Staleness propagation | Uses the build graph; reports the exact set of invalidated artefacts and approvals before an edit is applied ("show what will happen"). |
| UI | Motion, Blocking, Continuity, Scene Review workspaces | Field-framework driven; plays engine-generated video only. |

### 3.3 Repository layout additions (engine repository)

```
src/scripted/
├─ motion_kit/   (schema.py, validate.py, library/*.json, clips/*.blend|*.json)
├─ rig/          (conventions.py, retarget.py)
├─ walkmap/      (build.py, cache.py)
├─ pathing/      (astar.py, smooth.py)
├─ locomotion/   (synth.py, contacts.py)
├─ interaction/  (sit.py, pickup.py, door.py, handover.py, targets.py)
├─ camera/       (presets.py, validate.py, easing.py)
├─ timeline/     (compose.py, scene.py)
├─ continuity/   (state.py, rules.py, report.py)
├─ invalidation/ (impact.py)
└─ command_api/  (commands/motion.py, commands/camera.py, commands/interact.py)   # v3
assets/motion/   (owned clips, previews, metadata)
tests/phase3_tests/ (§9)
output/phase3/   (reviewable outputs, §10)
```

---

## 4. Technical decisions

All are adopted defaults; items marked *(experiment)* are confirmed by the named experiment.

| # | Decision | Adopted default | Rationale |
|---|---|---|---|
| TD-P3-01 | Motion source | **Owned kit**: clips authored by keyframe and procedural methods inside Blender for the hero rig. Third-party libraries or datasets enter only as *Candidates* after a licence record; non-commercial datasets are excluded. | Licence cleanliness (D-021 principle), identity consistency. |
| TD-P3-02 | Clip authoring approach *(X-03a)* | Procedural base cycles (walk, turn) with hand-tuned keyframe overlays; every clip carries foot-contact metadata. Compare against one candidate licence-cleared library clip set on quality and effort. | Measurable quality, ownership. |
| TD-P3-03 | Units and time | µm, µdeg, ppm, integer ms; frame conversion rule from TD-P2-06. | Level A extends to motion. |
| TD-P3-04 | Path planning | Integer A* on an occupancy grid (cell 100 mm default), 8-neighbour with fixed tie-break order, then deterministic string pulling; clearance radius from character profile. | Deterministic, explainable. |
| TD-P3-05 | Walk speed | From the director's action block when given; otherwise the character profile default, labelled `DEFAULT` and shown at G6. | D-008. |
| TD-P3-06 | Foot handling *(X-03a)* | Foot-plant windows from clip metadata; IK pinning during plants; sliding measured per step; tolerance set in X-03a and frozen. | Measurable. |
| TD-P3-07 | Interaction contact | Contact points defined as data on props and anchors; interaction poses solved by IK to those points; tolerance measured in mm and frozen in X-03b. | Verifiable. |
| TD-P3-08 | Action authoring | Director blocks (`@blocking`, `@intent`) plus an `actions:` table in `scripted.project.yaml` mapping director verbs to kit clips or interaction types. **No parsing of screenplay prose** for actions. | D-008, D-026. |
| TD-P3-09 | Camera moves *(X-03c)* | Presets with integer parameters (start/end pose, duration, easing id); easing from fixed integer tables; validator checks framing and clearance. | Determinism. |
| TD-P3-10 | Timeline layers | One shot clock; layer priority: events > body > face > camera; layer conflicts reported, never silently resolved. | Predictability. |
| TD-P3-11 | Continuity | State machine over entity state; strict mode blocks on error findings; warnings need acknowledgement. | Hard failure beats silent drift. |
| TD-P3-12 | Invalidation | Computed from the build graph with an impact report before the change; approvals auto-void only when a bound hash changes. | PRD approval model. |
| TD-P3-13 | Preview engine | The Phase 1 storyboard/preview engine for fast previews; final through the D-018 engine; measured on RP-LOCAL-A in X-04b. | Budget safety. |
| TD-P3-14 | GPU scheduling | One GPU-heavy job at a time, as in P2-D11. | 4 GB VRAM. |
| TD-P3-15 | Multi-character scenes | Same rig, parameter sheet per character; characters without an approved build use labelled proxies (QA-PRX-001) and may only use the generic kit. | Scope control. |
| TD-P3-16 | Prop attachment | Hand/prop attach is an event with a socket name and offset; detach places the prop at a director-named anchor or by stated release rule. | Traceability. |
| TD-P3-17 | Visible output rule | Each task in §7 lists a preview file it must write under `output/phase3/`; a task without its preview is not done. | Owner visibility. |

---

## 5. Specifications

### 5.1 Motion clip metadata
```json
{
  "clip_id": "MK_WALK_FWD_NORMAL_V1",
  "version": 1,
  "fps_num": 24, "fps_den": 1,
  "duration_ms": 1000,
  "root_motion": {"stride_um": 1350000, "loop": true},
  "foot_contacts": [{"foot": "L", "plant_start_ms": 0, "plant_end_ms": 450}, {"foot": "R", "plant_start_ms": 500, "plant_end_ms": 950}],
  "tags": ["locomotion", "forward", "normal"],
  "source": "owned",
  "licence_record": "LIC-0201",
  "rig_conventions_version": 1,
  "sha256": "…"
}
```

### 5.2 Action plan record
```json
{
  "action_id": "ACT_SC004_SHOT003_001",
  "entity": "CHR_ARJUN",
  "verb": "walk_to",
  "target": {"type": "anchor", "id": "ANC_DOOR_A"},
  "params": {"speed": {"value_mm_per_s": 1300, "provenance": "DEFAULT"}},
  "provenance": "DIRECTOR",
  "src": {"file": "screenplay.fountain", "start": 10120, "end": 10188, "line": 214}
}
```
Rules: every action has a source span or an `actions:` table entry; an action naming an anchor that does not exist is `E-ACT-001`; a verb with no mapping is `E-ACT-002` (blocking), never guessed.

### 5.3 Walkable map and pathing
- Grid built from approved environment geometry (floor polygons minus obstacle footprints plus clearance) and director-placed props; cell size in config (default 100 mm).
- Planner: integer A*, neighbour order fixed (N, NE, E, SE, S, SW, W, NW), cost integer, ties broken by lowest cell index; string pulling with integer line-of-sight checks.
- Output: waypoints in µm and the path hash. No path → `E-PTH-001` with the blocking obstacle reported. Path through an obstacle margin → `W-PTH-002`.
- Moving characters are treated as dynamic obstacles only when the director has declared simultaneous movement; otherwise `E-PTH-003` if paths collide in time.

### 5.4 Locomotion synthesis
1. Select clips by verb and params (walk, turn-in-place, stop).
2. Match speed by clip speed scaling within a stated limit (default ±15%); outside the limit select another clip or report `E-LOC-001`.
3. Place foot plants from metadata; IK pin during plants.
4. Turn handling: turn-in-place clip for large heading changes; smooth heading along the path otherwise (fixed curvature limit).
5. Starts and stops use dedicated clips when available, otherwise a labelled fixed blend.
6. Emit a body motion track (sampled in integer-quantised channel values) and its hash.

### 5.5 Interactions
| Verb | Needs | Result | Checks |
|---|---|---|---|
| `sit` / `stand` | Seat anchor with pelvis target, facing | Approach, turn, lower, settle; stand reverses | Pelvis within tolerance of target, no seat penetration, feet planted |
| `pick_up` / `put_down` | Prop with grasp points, target anchor/surface | Reach, grasp, attach event, lift; reverse for put-down | Hand-to-grasp distance at attach, no prop penetration, no teleporting |
| `open_door` / `close_door` | Door with hinge axis, handle point, swing limits | Approach, reach, handle contact, door rotation | Hand at handle at contact, swing monotonic and within limits |
| `hand_over` | Two entities, prop, meeting point | Both reach, transfer attach event | Both hands within tolerance of the prop at transfer |
All tolerances fixed in X-03b and written to `thresholds.json`.

### 5.6 Camera moves
- Presets: `static`, `pan`, `tilt`, `dolly`, `track` (follow entity at fixed offset), `orbit` (around anchor).
- Parameters in integer units; easing by id from fixed tables (`linear`, `ease_in`, `ease_out`, `ease_in_out`).
- Validator: subject framing at start/mid/end per the shot's composition block; near-plane and obstacle clearance; speed limit for the preset.
- Camera moves are never inferred. A shot without a camera block keeps the Phase 1 grammar default (labelled).

### 5.7 Timeline composition
- Each shot has an integer-ms timeline with layers: `events`, `body[entity]`, `face[entity]`, `audio`, `camera`, `props`.
- Actions are placed by director-declared timing (`at`, `after`, `with` relations to dialogue lines or other actions). Ambiguous placement is `UNRESOLVED` and blocks.
- Dialogue durations come from frozen audio; actions that depend on dialogue use its words/phones as sync points only when the director references them.
- Shot duration: declared, else derived and labelled (`DERIVE-SHOT-DUR`), as in Phase 2.
- The scene timeline chains shots by explicit cut points; no overlap and no gap unless declared.

### 5.8 Continuity state machine
State per entity: position (µm), facing (µdeg), posture (`stand`, `sit`, `kneel`, …), hand contents (left/right prop ids), attire id; per prop: location (anchor/entity socket/world position); per door: `open_ppm` (0…1 000 000). A shot's exit state is compared with the next shot's entry state in the same scene. Differences not explained by an action or a declared cut-time jump produce findings:
| Code | Check | Severity |
|---|---|---|
| CON-001 | Entity position jumps between shots without an action or a declared time skip | Error |
| CON-002 | Posture mismatch (for example seated in one shot and standing in the next without an action) | Error |
| CON-003 | Prop location or hand contents mismatch | Error |
| CON-004 | Door state mismatch | Error |
| CON-005 | Attire mismatch without a declared change | Error |
| CON-006 | Facing mismatch above tolerance | Warning |
| CON-007 | Declared time skip applied (informational) | Info |

### 5.9 Revision invalidation
- Change classes: screenplay text, director block, `actions:` table, anchor binding, environment, character, motion kit clip, audio, camera preset, profile versions.
- For each change the engine reports `impact.json` listing invalidated artefacts (tracks, plans, previews, renders) and voided approvals **before** applying it.
- Tests assert exact sets: an edit to one line of dialogue voids only that line's audio, alignment, tracks, affected shot plans and previews; an edit to a camera preset in one shot affects only that shot.

### 5.10 Command API v3 (additive)
| Command | Purpose | Key parameters | Errors |
|---|---|---|---|
| `motion.play_clip` | Apply a kit clip to an entity on a timeline | `entity_id`, `clip_id`, `start_ms`, `speed_ppm` | C-MOT-001/002 |
| `motion.walk_path` | Apply a planned path with locomotion | `entity_id`, `path_hash`, `start_ms` | C-MOT-003 |
| `interact.sit` / `interact.stand` | Seat interaction | `entity_id`, `anchor_id`, `start_ms` | C-INT-001 |
| `interact.pick_up` / `interact.put_down` | Prop interaction | `entity_id`, `prop_id`, `socket`, `target_id`, `start_ms` | C-INT-002/003 |
| `interact.door` | Open/close | `entity_id`, `door_id`, `state`, `start_ms` | C-INT-004 |
| `camera.move` | Apply a camera preset | `shot_id`, `preset`, `params`, `start_ms`, `duration_ms` | C-CAM-004 |
| `timeline.verify` | Verify layer coverage and conflicts | `shot_id` | C-TML-001 |
Rules unchanged: schema-validated, idempotent, no clock/randomness, no floats; tracks referenced by hash. The scene digest is extended with body channel keyframes (quantised), prop attach events, door states and camera path samples.

### 5.11 QA catalogue extension
| Code | Check | Severity |
|---|---|---|
| E-ACT-001/002 | Action references missing anchor / unmapped verb | Error |
| E-PTH-001/003 | No path / time collision of paths | Error |
| W-PTH-002 | Path within obstacle margin | Warning |
| E-LOC-001 | Speed scaling outside the clip limit | Error |
| MOT-001 | Foot sliding above tolerance | Error |
| MOT-002 | Body or prop penetration above tolerance | Error |
| MOT-003 | Hand-to-target distance at contact above tolerance | Error |
| MOT-004 | Pose pop (frame-to-frame joint jump above limit) | Error |
| CAM-004/005 | Camera framing or clearance failure | Error |
| TML-001 | Layer conflict not resolved by priority rule | Error |
| CON-001…007 | See §5.8 | As listed |
| INV-001 | Edit applied without a stored impact report | Error |

### 5.12 UI deliverables (P-22)
| Workspace | Purpose | Key elements |
|---|---|---|
| **Blocking & Actions** | Author and review actions | Action table form; per-shot action list with provenance badges; unresolved targets highlighted; "show what will happen" panel (path, duration, affected approvals) |
| **Motion Library** | Browse kit clips | Clip previews, metadata, contact windows, licence badge, usage count |
| **Path Preview** | Review walk paths | Top-down map image with obstacles, path and clearance (engine-rendered PNG), measured length and duration |
| **Timeline** | Per-shot layers | Layers for body, face, audio, camera, events; playhead; conflicts marked; derived durations labelled |
| **Continuity** | Review findings | Entry/exit state table per shot; findings with codes, links to shots, acknowledgements |
| **Scene Review (G6/G7)** | Approve | Scene preview video with audio; QA metrics; approve/reject/comment; stale approvals marked |
| **Impact viewer** | Revision invalidation | Before/after list of invalidated artefacts |
UI plays engine-generated video and images; no embedded 3D viewport.

---

## 6. Experiments

| ID | Objective | Procedure | Acceptance |
|---|---|---|---|
| **X-03a** Locomotion quality | Verify owned walk/turn/stop clips and foot handling | Author clips; run straight, curved and turning paths at several speeds; measure foot sliding, pose pops and stride matching; compare one candidate licence-cleared clip set on quality and effort | Sliding and pop tolerances recorded and met; decision recorded |
| **X-03b** Interaction accuracy | Verify sit/stand, pick-up/put-down, door, hand-over | Run each interaction on the sample scene and the first real scene's props; measure contact distances, penetration, attach timing | Tolerances frozen; all interactions meet them |
| **X-03c** Camera moves | Verify presets and the validator | Run each preset on varied subjects; measure framing error, clearance; check determinism of easing tables | Presets deterministic; validator catches seeded faults |
| **X-03d** Continuity on a real scene | Run the validator on one complete real scene (chosen by the Phase 2 selection rule) | Author the director blocks for that scene in ScriptIt; build timeline; validate; inject controlled faults (teleport, missing prop) | All seeded faults caught; no false errors on the clean scene, or false positives listed |
| **X-03e** Retargeting | Verify rig conventions allow a second character to use the kit | Build the second character from the parameter sheet; play the walk, sit and pick-up clips | Clips play without manual per-character fixes, or the needed rule changes are recorded |
| **X-04b** Animated shot rendering | Measure render budgets for animated shots on the active profile | Render motion shots through the Render Job interface in the engines under consideration; interrupt/resume; record time/frame, VRAM/RAM | Budgets recorded; resume works; engine decision confirmed or amended |
| **X-RC** (conditional) | As Phase 1/2 | Only if triggered by X-04b or announced by the owner | Decision report only |

---

## 7. Work breakdown

Sizes: **S** · **M** · **L**. "Done" means acceptance criteria, mapped tests, and the listed preview file.

| ID | Task | Depends | Size | Outputs | Preview (TD-P3-17) | Acceptance |
|---|---|---|---|---|---|---|
| **P3-T01** | Bootstrap: `tests/phase3_tests/`, gate runner embedding Phase 2, debt register DEBT-1…7, toolchain pins | Phase 2 | M | Layout, register | — | Gate runs; debt register complete |
| **P3-T02** | Rig conventions and retarget tooling; contract tests | Phase 2 rig | M | `rig/conventions.py` | Rig pose sheet | Conventions documented; tests pass |
| **P3-T03** | Motion kit schema, validation, authoring of core clips (idle, walk, turn, stop) | T02 | L | `motion_kit/`, clips | Clip contact sheet video | Clips validate; metadata complete; licence records |
| **P3-T04** | Walkmap and path planner | Phase 1 env | M | `walkmap/`, `pathing/` | Path preview PNGs | Paths deterministic; error codes demonstrated |
| **P3-T05** | Locomotion synthesis and foot handling (X-03a) | T03, T04 | L | `locomotion/` | Walk preview videos | Sliding and pop tolerances frozen and met |
| **P3-T06** | Interaction targets and library: sit/stand, pick-up/put-down, door, hand-over (X-03b) | T03 | L | `interaction/` | One video per interaction | Contact tolerances frozen and met |
| **P3-T07** | Action vocabulary and `actions:` table; plan extraction from director blocks; no-prose-parsing static check | Phase 0 | M | `actions` module | Action list report | E-ACT codes demonstrated; static check passes |
| **P3-T08** | Camera presets and validator (X-03c) | Phase 1 camera | M | `camera/` | Camera move videos | Deterministic; faults caught |
| **P3-T09** | Timeline composer and scene timeline; Command API v3; plan and digest extension | T05…T08, Phase 2 | L | `timeline/`, `command_api/` | Shot timeline images | Digest verifies body, props, doors, camera |
| **P3-T10** | Continuity validator (X-03d) | T09 | L | `continuity/` | Continuity report HTML/MD | Seeded faults caught |
| **P3-T11** | Revision invalidation and impact reports | T09 | M | `invalidation/` | Impact report | Exact-set tests pass |
| **P3-T12** | Second character via parameter sheet and retargeting check (X-03e) | T03 | M | assets | Two-character walk video | Same kit plays on both, or rule changes recorded |
| **P3-T13** | Animated preview and final render pipeline; X-04b measurements | T09 | L | pipeline | Scene preview videos with audio | Render and resume work; budgets recorded |
| **P3-T14** | QA catalogue extension (MOT, CAM, CON, TML, INV) | T05…T11 | M | `qa/` | QA summary | Every code has a triggering test and a control |
| **P3-T15** | UI workspaces (§5.12) | T07…T13 | L | app | Playwright run videos | All flows work; accessibility checks |
| **P3-T16** | Review extensions: G6 for mixed shots, G7 scene animatic, stale handling | T13 | M | `review/` | — | Approvals hash-bound |
| **P3-T17** | First real scene end to end: author blocks in ScriptIt, run, review | T09…T16 | L | scene outputs | Full scene preview | Scene preview exists with audio, motion, camera; reviewed |
| **P3-T18** | Determinism and regression: Level A for plan steps, Level B for renders; Phase 0/1/2 regression | T13 | M | tests | — | Byte-identical Level A; thresholds frozen |
| **P3-T19** | Licensing exercise for motion clips and any third-party assets | T03 | S | records | — | Registry complete |
| **P3-T20** | Phase 3 test suite completion, gate runner, report, Phase 4 draft plan | all | M | `tests/phase3_tests/`, report | `output/phase3/REPORT.md` | §8–§10 satisfied |

**Critical path:** T01 → T02 → T03 → (T04 ∥ T07 ∥ T08) → T05/T06 → T09 → T10/T11/T13 → T15/T16 → T17 → T20. T04, T07 and T08 can start as soon as their inputs exist.

**Owner checkpoints**
- **C3-0:** debt register reviewed; Phase 2 approvals recorded.
- **C3-1:** motion kit core clips viewed (idle/walk/turn).
- **C3-2:** locomotion and interaction previews viewed (X-03a/b).
- **C3-3:** camera moves viewed.
- **C3-4 (G6):** mixed-shot approval for the sample scene.
- **C3-5 (G7):** first real scene animatic approval.
- **C3-6:** Phase 3 gate review.

---

## 8. Validation criteria

| ID | Criterion | Method | Threshold |
|---|---|---|---|
| P3-V-01 | Kit completeness | Each required clip exists, validates against schema, has contact metadata and a licence record | 100% |
| P3-V-02 | Path determinism and correctness | Same inputs → byte-identical paths; no path crosses obstacles; clearance respected | Pass, seeded cases included |
| P3-V-03 | Foot sliding | MOT-001 across all locomotion test paths | Within frozen tolerance |
| P3-V-04 | Pose pops | MOT-004 across all clips and transitions | Zero above limit |
| P3-V-05 | Interaction contact accuracy | MOT-003 for every interaction in tests | Within frozen tolerance |
| P3-V-06 | Penetration | MOT-002 for body/prop/seat/door | Within frozen tolerance |
| P3-V-07 | Director-only actions | Static and dynamic checks: no code path derives actions from screenplay prose; every action has a source span or table entry | Pass |
| P3-V-08 | Unresolved handling | Missing anchor, unmapped verb, ambiguous timing block the build with codes | Demonstrated |
| P3-V-09 | Defaults labelled | Every `DEFAULT` or `DERIVED` value (speeds, durations, blends) is labelled and listed in the report | 100% |
| P3-V-10 | Camera moves | Determinism, framing, clearance; seeded faults caught | Pass |
| P3-V-11 | Timeline composition | Layers resolve with stated priority; conflicts reported; scene timeline chains with explicit cuts | Pass |
| P3-V-12 | Continuity detection | Seeded faults (teleport, wrong posture, missing prop, door state, attire) all caught; clean scene has no unexplained errors | 100% of seeded faults |
| P3-V-13 | Revision invalidation exactness | Edit tests across change classes produce the exact expected artefact and approval sets | Exact match |
| P3-V-14 | Determinism (Level A) | Action plans, paths, tracks, timelines, plans, digests, manifests: repeat, clean environment, shuffled input, other locale/timezone | Byte-identical |
| P3-V-15 | Digest verification | Read-back digest equals expected digest including body, props, doors, camera | 100% on test shots |
| P3-V-16 | Dialogue and audio integrity preserved | Phase 2 invariants hold on mixed shots; byte identity of dialogue text; audio hashes unchanged | Pass |
| P3-V-17 | Rendered animated shots | Preview and final render for sample scene shots; frame validity; resume; manifest | All shots |
| P3-V-18 | Retargeting | Second character plays core clips within the same tolerances | Pass or recorded rule changes |
| P3-V-19 | First real scene animatic | Scene preview with audio, motion and camera exists; G6/G7 recorded | Signed |
| P3-V-20 | Visible output rule | Every task has its preview file in `output/phase3/` and listed in the README | 100% |
| P3-V-21 | Non-vacuity | Every measured criterion fails on a degenerate input (zero-length clip, empty path, silent audio, static camera where motion is required) | Pass |
| P3-V-22 | Licence gating | All clips, models and add-ons have cleared records; no non-commercial dataset used | 100% |
| P3-V-23 | No LLM or network | Sockets blocked; import audit | Pass |
| P3-V-24 | Phase 2 regression | Phase 2 gate (embedding Phase 1 and Phase 0) green | Green |
| P3-V-25 | UI completeness | Playwright flows for all §5.12 workspaces; accessibility | Pass |
| P3-V-26 | Resource safety | One GPU-heavy job at a time; peak VRAM/RAM within RP-LOCAL-A limits; evidence files | Pass |
| P3-V-27 | Owner approvals | C3-0…C3-6 recorded against current hashes | Signed |

---

## 9. Test suite and tracking

Same method as earlier phases. The agent creates `tests/phase3_tests/` next to the existing phase folders with `tracker/criteria.yaml` (P3-V-01…27 and task checks), `fixtures/` (clips, walkmaps, seeded fault scenes, a short ScriptIt-authored scene, camera cases, degenerate inputs), `engine/`, `blender/`, `app/`, `integration/`, `measure/`, `manual/`, `reports/`. IDs `P3-V<nn>-<nn>`; gates `make phase3-gate` and `npm run phase3:gate` write `PHASE3_STATUS.md`. Skipped, xfail and empty tests count as failed. Negative tests include controls. Golden images and videos never update automatically. The Phase 2 gate runs inside the Phase 3 gate.

**Lessons from the Phase 2 run built in as rules:**
1. Every measured test must also fail on degenerate input (P3-V-21): zero duration, silent audio, static motion where movement is expected, empty path.
2. Every extraction or selection test checks both missing items and extras.
3. A gate pass is never reported without the count of vacuous or `NOT-IMPLEMENTED` criteria next to it.
4. The agent must show a failing run before fixing a test gap.

**Manual sign-offs:** `C3-0_debt_review.yaml` … `C3-6_gate_review.yaml`.

---

## 10. Output folder and owner review

Phase 3 writes to `output/phase3/` and keeps `output/` from earlier phases intact:

```
output/phase3/
├─ README.md                   # what to open first
├─ REPORT.md                   # results, findings, scorecard (same format as the Phase 2 report)
├─ debt_register.md
├─ motion_kit/                 # clip contact sheets (video), metadata tables
├─ paths/                      # top-down PNGs per path, path.json
├─ locomotion/                 # walk/turn/stop preview videos, sliding report
├─ interactions/               # one video per interaction, contact measurements
├─ camera/                     # one video per preset, framing report
├─ timelines/                  # per-shot timeline images
├─ continuity/                 # entry/exit state tables, findings
├─ impact/                     # impact reports from edit tests
├─ scenes/<scene_id>/          # command_plan.json, digest_check.json, scene_preview.mp4 (with audio)
├─ render_job/                 # manifests, resume evidence
├─ gates/                      # status files
└─ measurements/               # timings, memory
```
Every video is H.264 with audio muxed where dialogue exists. The README lists, in viewing order: scene preview, interaction videos, locomotion videos, camera videos, continuity report, report.

---

## 11. Completion requirements (exit gate)

Phase 3 is complete only when all are true:
1. P3-T01…T20 meet their acceptance criteria and their preview files exist.
2. P3-V-01…27 pass; manual sign-offs C3-0…C3-6 recorded against current hashes.
3. Tolerances (sliding, pop, contact, penetration, camera) are frozen and recorded with the experiments' evidence.
4. One complete real scene exists as an approved animatic with synchronised audio, body motion, face tracks and camera moves.
5. Continuity validator and revision invalidation are demonstrated on seeded faults and edits.
6. Phase 2 debt register has no open blocking item.
7. The licence registry is complete for all motion assets.
8. Budgets are re-measured on the active resource profile (RP-LOCAL-A, or RP-LOCAL-B if announced per D-038).
9. Phase 3 report written with scorecard, defects and recommendations; decision log current.
10. The Phase 4 plan is drafted from the PRD and the Phase 3 report only after this gate.

**Hold conditions:** failure of P3-V-07 (director-only actions), P3-V-14 (determinism), P3-V-16 (dialogue/audio integrity), P3-V-21 (non-vacuity), P3-V-22 (licences) or P3-V-23 (no LLM/network) blocks the gate.

---

## 12. Risks

| # | Risk | Mitigation |
|---|---|---|
| P3-R1 | Hand-authored motion quality looks stiff or mechanical | Procedural bases plus keyframe overlays; X-03a measures sliding and pops; quality review at C3-1/C3-2; candidate licence-cleared set compared |
| P3-R2 | Motion effort underestimated | Scope limited to the verbs the sample and first real scene need; extra verbs queue behind the gate |
| P3-R3 | IK and contact solving unstable in headless Blender | Contact tolerances measured early (X-03b); constraints documented; fall back to pre-solved keyed poses |
| P3-R4 | Director blocks cannot express needed actions | `actions:` table first; syntax change only via change request after C0-style review |
| P3-R5 | Inventing actions or timing | Director-only rule enforced by static check; `UNRESOLVED` blocks; defaults labelled |
| P3-R6 | Imported PDF screenplays lack structure | Reference input is a ScriptIt-authored scene; importer limitations logged in the debt register |
| P3-R7 | Render budgets exceed RP-LOCAL-A | Previews on the fast engine; X-04b measures; one GPU job at a time; RP-LOCAL-B re-measure; X-RC by trigger only |
| P3-R8 | Continuity validator false positives | Seeded-fault and clean-scene tests; acknowledgements recorded; thresholds reviewed at X-03d |
| P3-R9 | Vacuous or misleading passes | Non-vacuity criterion; debt and `NOT-IMPLEMENTED` counts shown beside every gate result |
| P3-R10 | Scope creep into music, mix or editing | Out-of-scope list; change-request process |

---

## 13. Decisions recorded (adopted defaults)

| Ref | Decision |
|---|---|
| P3-D1 | Motion source is an owned, authored kit; non-commercial datasets are excluded; third-party sets enter only as licence-reviewed candidates. |
| P3-D2 | Actions come only from director blocks and the `actions:` table; screenplay prose is never parsed into actions. |
| P3-D3 | Syntax v1 stays frozen; changes need a change request. |
| P3-D4 | Integer A* path planning on a 100 mm occupancy grid with fixed tie-breaks. |
| P3-D5 | Defaults (speeds, blends, derived durations) are labelled and listed at G6. |
| P3-D6 | Continuity runs in strict mode: errors block, warnings need acknowledgement. |
| P3-D7 | Invalidation shows an impact report before any edit applies. |
| P3-D8 | Every task writes a visible preview to `output/phase3/`. |
| P3-D9 | Phase 3 tests use a ScriptIt-authored scene as the reference input; PDF imports remain supported with logged limitations. |
| P3-D10 | Only the cast needed for the sample and the first real scene is built; others remain labelled proxies. |
| P3-D11 | Phase 2 debt is carried in a register with blocking/non-blocking status. |
| P3-D12 | One GPU-heavy job at a time on RP-LOCAL-A. |

**Inputs used when available (not blockers):** the owner's blocking preferences per scene, walk speed or style notes, preferred camera language, RP-LOCAL-B announcement.

---

## 14. Next steps (in order)

1. Record Phase 2 sign-offs and the debt register (P3-T01); resolve DEBT-1.
2. Rig conventions and the motion kit core clips (P3-T02, T03); view at **C3-1**.
3. Path planner, action vocabulary and camera presets in parallel (P3-T04, T07, T08).
4. Locomotion and interactions (P3-T05, T06); view at **C3-2**; camera at **C3-3**.
5. Timeline, Command API v3 (P3-T09); continuity and invalidation (P3-T10, T11); second character (P3-T12).
6. Render pipeline and X-04b (P3-T13); QA, UI, review (P3-T14…T16); **C3-4**.
7. First real scene end to end (P3-T17); **C3-5**.
8. Regression, licensing, report and gate (P3-T18…T20); **C3-6**.
9. Draft the Phase 4 plan (editing, sound design, music, mix, grading, final export) from the PRD and the Phase 3 report.

---

## Appendix A — Verb vocabulary (initial)

| Verb | Class | Needs | Kit/interaction |
|---|---|---|---|
| `stand_idle` | pose | entity | `MK_IDLE_*` |
| `walk_to` | locomotion | anchor | walk, turn, stop |
| `turn_to` | locomotion | anchor or entity | turn-in-place |
| `sit` / `stand` | interaction | seat anchor | sit/stand |
| `pick_up` / `put_down` | interaction | prop, target | reach, grasp |
| `open_door` / `close_door` | interaction | door | door clips |
| `hand_over` | interaction | two entities, prop | reach, transfer |
| `gesture` | pose | gesture id from table | gesture clips |

New verbs are added by extending the `actions:` table and the kit; each needs a clip or interaction, tests and a licence record.

## Appendix B — Configuration sketch
```yaml
# scripted.project.yaml (Phase 3 sections; director-authored through ScriptIt forms)
actions:
  walk_to:    { kind: locomotion, clip_family: walk }
  sit:        { kind: interaction, type: sit }
  pick_up:    { kind: interaction, type: pick_up }
character_profiles:
  CHR_ARJUN:  { walk_speed_mm_per_s: 1300, clearance_mm: 350 }
camera_presets:
  slow_dolly_in: { preset: dolly, start_offset_mm: 3000000, end_offset_mm: 2000000, duration_ms: 4000, easing: ease_in_out }
walkmap: { cell_mm: 100 }
tolerances_ref: tolerances.v1.json
```
