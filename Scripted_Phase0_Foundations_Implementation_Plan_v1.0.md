# Scripted — Phase 0: Foundations (Implementation Plan)

| | |
|---|---|
| **Document** | Phase 0 — Foundations: Implementation Plan |
| **Version** | **1.0** (supersedes v0.9; revised for the ScriptIt change request CR-S2) |
| **Date** | 13 December 2026 |
| **Status** | Baseline for implementation. Engine tasks start at the C0 syntax checkpoint; ScriptIt work continues from the reported state (§2.3) after verification task P0-S00. |

## Derivation (PRD §0.2)

| | |
|---|---|
| **Derives from** | *Scripted — Master PRD v1.1* plus **CR-S2** (ScriptIt as the authoring stage and UI foundation; amendment record in Appendix D, to be merged as PRD v1.2) |
| **Naming (decided)** | **Scripted** = the whole production pipeline. **ScriptIt** = the authoring stage/tool and the UI foundation (shell, field framework, Authoring workspace) on which later stages build their workspaces. |
| **Decisions implemented** | D-003, D-004, D-005, D-008, D-009, D-011 (data side), D-012, D-015, D-017 (config only), D-019, D-025, D-026, D-027, D-029 (versioned source only); proposed D-041…D-045 (Appendix D) |
| **Principles served** | P-01, P-02, P-03, P-11, P-12, P-15, P-16, P-17, P-18, P-19; proposed P-22…P-25 (Appendix D) |
| **Requirements implemented** | REQ-CC-01…08, REQ-AU-01…03, REQ-IR-01…03, REQ-S1-01…08, REQ-LIC-01…05, REQ-Q-DI; determinism Level A (PRD §6.3) and the Level B baseline measurement; ScriptIt SRS requirements SR-* (see `SCRIPTIT_SRS.md`) |
| **Experiments** | X-00a (toolchain + Blender headless determinism baseline), X-00b (parsing fidelity) |
| **Open items it resolves** | Q-04 (answered by the ScriptIt audit), Q-05, Q-09, Q-10, Q-14; it *collects data for* Q-01 |
| **Conflicts with PRD v1.1** | One, resolved by CR-S2: v1.1 and plan v0.9 excluded UI from Phase 0. Replaced as described in §1 and Appendix D. |
| **Companion documents** | `SCRIPTIT_SRS.md` (requirements for ScriptIt), `ScriptIt_Repo_Review_and_Change_Plan.md` (findings F-xx, tasks T-xx, decisions D-A…D-F), `UI.md` in the ScriptIt repository (visual design tokens) |

### What changed from v0.9
1. ScriptIt (authoring UI) is **in scope** as a parallel track; the "no UI" non-objective is removed (§1, §2).
2. New objectives O-0.10…O-0.13, technical decisions TD-15…TD-22, specs §5.1.1, §5.12, §5.13, ScriptIt work packages P0-S00…S12, validation criteria V-17…V-30, risks PR-9…PR-15.
3. Round-trip review (G1) is performed in ScriptIt's review workspace as well as in the static report.
4. Review items R-1…R-12 are recorded as **adopted** (§11); owner decisions D-A…D-F are recorded.
5. Phase 0 exit gate extended (§8).

---

## 1. Objectives

Phase 0 builds the **deterministic data foundation** on which every later phase depends. It produces no pictures or audio. Its job is to make the following true:

| ID | Objective | PRD link |
|---|---|---|
| O-0.1 | The director can write a screenplay in a **frozen, documented syntax** (Fountain + director blocks) that carries all production information, including per-shot `named_anchors`. | D-015, D-004, REQ-AU-01…03 |
| O-0.2 | A **deterministic compiler** turns that screenplay into a **Screenplay IR** and then a **Staging IR**, with no LLM in the path and **byte-identical** output on repeat runs. | D-003, D-008, P-16, P-18 |
| O-0.3 | **Nothing is silently lost, reworded, invented or defaulted.** Every field carries a provenance class and a source span; every gap is reported. | D-008, D-026, REQ-CC-01…08 |
| O-0.4 | A **validator** catches broken references, undeclared anchors, contradictions and missing required data, with a stable error catalogue. | REQ-IR-03, REQ-S1-05/06 |
| O-0.5 | The director can **review the interpretation in plain language** (round-trip report) and **approve Gate G1** against a content hash. | REQ-S1-08, D-003, D-012 |
| O-0.6 | A **content-hashed build graph + state store** exist (skeleton), so staleness, approvals and reproducibility work from day one. | D-012, D-027 |
| O-0.7 | A **licence & asset registry** exists before any external asset is ever imported. | D-019, REQ-LIC |
| O-0.8 | The **toolchain is pinned** and a **Blender headless determinism baseline** is measured on the real hardware, so Level B determinism is evidence-based. | P-16, X-00a, R4, R12 |
| O-0.9 | A **golden test corpus** and regression suite lock in all of the above. | P-15 |
| O-0.10 | **ScriptIt** is the director's way into the pipeline: a local-first desktop tool in which every pipeline input is entered through clearly defined, guided fields, and which exports the frozen Phase 0 source. | CR-S2, D-003, D-004 |
| O-0.11 | **No creative decision made during writing is lost**: scene, character, location, shot, camera, lighting, sound, blocking, continuity and intent data are stored, exported (pipeline source + human dossiers) and round-trip. | D-008, P-02 |
| O-0.12 | ScriptIt is a **complete standalone screenwriting and director-planning application** that works with no engine and no network. | SRS §12 |
| O-0.13 | **Data safety** in the authoring tool: no silent data loss, autosave with crash recovery, validated import/restore, no stored credentials. | SRS §5.1, F-01…F-04 |

**Non-objectives (Phase 0 does not):** build characters (as 3D assets), environments, rigs, motion, audio, TTS, lip-sync, storyboard *renders*, renders-for-review, editing or final export; choose a TTS voice; decide render engine (D-018); embed a 3D viewport or any render UI; build UI for stages after authoring and review (each later phase ships its own workspace — proposed P-22); use any LLM in the compile path; add accounts, cloud sync or telemetry to ScriptIt.

---

## 2. Scope

### 2.1 In scope
1. Syntax specification v1 (Fountain + director blocks), frozen after owner approval.
2. Parser (lossless, span-preserving).
3. Screenplay IR + Staging IR schemas (Pydantic v2 models → versioned JSON Schema).
4. ID system and registries (scene, location, character, object, shot, anchor, asset).
5. Provenance model and project **defaults table** (strict mode).
6. Staging compiler (named-anchor resolution, shot list, asset requirement list).
7. Validator + error catalogue.
8. Reports: ambiguity & validation, defaults-used, **round-trip human-readable** report (HTML + Markdown).
9. Canonical serialisation, hashing, build-graph skeleton.
10. SQLite state store, approvals (G1), event log.
11. Licence & asset registry (data model, CLI, allow-list, attribution export). *No asset imports.*
12. Toolchain pinning, `doctor` command, environment fingerprint.
13. X-00a Blender headless determinism baseline.
14. Golden corpus, negative tests, property-based tests, Level A determinism tests.
15. CLI, operator guide, Phase 0 report.
16. **ScriptIt** (authoring stage, desktop app): data safety and storage, v3 project model with migrations, Fountain screenplay editor, character/location/anchor/prop/shot/direction workspaces, story bible, timeline, continuity, search, deterministic exports (industry and pipeline), human document set, theme/design tokens (`UI.md`), engine link and review workspace (readiness, round-trip report, G1).
17. **Field framework**: one versioned field schema drives forms, help text, controlled vocabularies, validation hints, exports and the engine's JSON Schema.
18. **Shared conformance corpus** used by both the ScriptIt Fountain parser and the Python engine parser.
19. Studio shell conventions (navigation, status bar, readiness and approval states) that later phases reuse.

### 2.2 Out of scope (deferred, with phase)
Workspaces for stages after authoring and review (storyboard/look-dev Phase 1, assets Phase 2, animation Phase 3, render/edit Phase 4, release Phase 4/5) · authorship email (deferred) · cloud sync, real-time collaboration and accounts (architecture is collaboration-*ready* only) · plugin protocol and headless ScriptIt commands (kept in the roadmap as P0-S11, Should) · UI-panel plugins · AI writing assistance. Blender bridge and command API (Phase 1) · look-dev and render engine decision (Phase 1) · anchor **geometry** binding (Phase 1 / S3) · characters/rigs (Phase 2) · voice/audio (Phase 2) · motion (Phase 3) · OTIO/FFmpeg editing (Phase 4) · packaging/archival (Phase 5) · screenplay structural diff UI (D-029 uses only versioned source in Phase 0; diff-driven staleness is exercised at graph level, not as a feature).

### 2.3 Baseline: reported state of ScriptIt (13 December 2026)

The owner's implementation report states that ScriptIt was refactored from the single-file `localStorage` prototype into a modular app. This plan treats that report as the **starting point** and requires verification (P0-S00) before any item is counted as done.

| Area | Reported as implemented | Status in this plan |
|---|---|---|
| Data safety | Author Profile (no passwords); schema-validated load with corrupt-data quarantine; debounced autosave; undo/redo; v1/v2 → v3 migration with `MigrationReport` (`src/model/migrations.ts`) | **Verify** (P0-S01, P0-S02) |
| Model | v3 entities (`Project`, `Scene`, `ScriptElement`, `Shot`, `Character`, `Location`, `Anchor`, `PropObject`, `BibleEntry`, `TimelineEvent`, `ContinuityState`, `Decision`), immutable `uid`, frozen `pipelineId` (`src/model/types.ts`, `schema.ts`) | **Verify** (P0-S02) |
| Backend (Rust) | Atomic folder-of-files writes, derived SQLite FTS5 index, pre-restore snapshots, optional Python engine JSON-RPC bridge (`src-tauri/src/main.rs`) | **Verify**; native compile not yet demonstrated (`cargo check` blocked by missing MSVC `link.exe`) → P0-S00 |
| UI | `UI.md` Dark/Light tokens, off-white page `#FBFAF7` with Dark Page toggle, non-colour-alone provenance badges, responsive 3-pane layout (`src/styles/`) | **Verify** (P0-S03) |
| Editor | 15-element Fountain editor (`src/editor/ScreenplayEditor.tsx`) | **Verify** (P0-S03) |
| Workspaces | Direction & Shot Planner drawer, separated Character fields, Locations/Anchors/Props, Story Bible, Timeline, Continuity, Search (`char:`, `loc:`, `angle:`), Readiness/G1 review | **Verify** (P0-S05, S08) |
| Exports | Deterministic Industry/Pipeline `.fountain` + `sourcemap.json`; `pdf-lib` paginated PDF; `.fdx`; fixed `.txt`; 8 production dossiers; `.scriptit` zip export/import; demonstrated on a real screenplay PDF (`Nicked-refined.pdf`) | **Verify** (P0-S06) |
| Checks | `npm run check`, `npm test` (5 Vitest tests), `npm run build` pass; changes pushed to `origin/master` | Test depth is thin (5 tests) → P0-S09 |
| **Known gaps (reported)** | Rust compilation blocked by missing MSVC `link.exe`; Python engine sidecar not wired to a live engine binary | P0-S00, P0-S07 |

**Reviewer's verification note.** When the public repository was fetched on 13 December 2026, `master` was at `c8f4141` ("Fix documentation links in README"), the **pre-refactor prototype**, and the refactored files named in the report were not visible there. Until the commits are visible on the remote (or the project folder is provided), the table above is unconfirmed and P0-S00 is the first task.

---

## 3. Architecture

### 3.1 Data flow (Phase 0 slice of PRD §7.1)

```
projects/<name>/
  screenplay.fountain   (+ scripted.project.yaml)      ← director-authored; immutable once ingested (REQ-CC-08)
        │ ingest: store bytes + SHA-256 as SourceVersion
        ▼
[Parser]  lossless tokens + source spans                       (Level A)
        ▼
[Screenplay IR builder]  as-written model + provenance
        ▼
[Staging compiler]  resolves ids, anchors, shot list, requirements
        ▼
[Validator]  rules → findings (errors / warnings / info)
        ▼
[Reports]  ambiguity+validation · defaults-used · round-trip
        ▼
[G1 approval]  director approves hash of Staging IR   → State store
```

All stages are pure functions of (source bytes, project config, schema version, toolchain version). No network. No LLM.

### 3.2 Component design

| Component | Responsibility | Key design points |
|---|---|---|
| `syntax` | Tokenise Fountain + director blocks. | **Lossless**: concatenating all tokens reproduces the source bytes exactly (property-tested). Every token has `(start_byte, end_byte, line, col)`. |
| `ir` | Typed models. | Pydantic v2; strict mode; `extra="forbid"`; every semantic field wrapped as `Prov[T]` (value + provenance + span). |
| `compile` | Screenplay IR → Staging IR. | Pure functions; stable ordering; no dict-order dependence; no floats in persisted IR. |
| `validate` | Rule engine. | Each rule has a code, severity, message template, and a unit test. Rules are data-driven where possible. |
| `report` | Human-readable outputs. | Round-trip report is generated *from the Staging IR only* (so it proves the IR contains the director's intent). |
| `graph` | Hashing, nodes, staleness. | Node hash = SHA-256(canonical JSON of {inputs' hashes, params, toolchain fingerprint, schema versions}). |
| `store` | SQLite persistence. | Append-only history for IR versions, approvals, events; migrations versioned. |
| `registry` | Licences/assets. | SPDX identifiers; allow-list file under version control; attribution export. |
| `toolchain` | Pinning, doctor, fingerprint. | Records Python, OS, CPU/GPU/driver, Blender, FFmpeg versions and hashes. |
| `cli` | Operator interface. | One command per stage; non-zero exit on blocking findings. |

### 3.3 Repository layout (proposed)

```
scripted/
├─ pyproject.toml            # dependencies pinned via lockfile
├─ uv.lock | requirements.lock
├─ src/scripted/
│  ├─ syntax/   (fountain.py, director_blocks.py, tokens.py)
│  ├─ ir/       (provenance.py, ids.py, screenplay.py, staging.py, vocab.py, schema_export.py)
│  ├─ compile/  (screenplay_ir.py, staging.py, requirements.py)
│  ├─ validate/ (engine.py, rules/*.py, catalogue.py)
│  ├─ report/   (ambiguity.py, defaults.py, roundtrip.py, templates/)
│  ├─ graph/    (canonical.py, hashing.py, nodes.py, staleness.py)
│  ├─ store/    (db.py, migrations/, approvals.py, events.py)
│  ├─ registry/ (licences.py, assets.py, allowlist.yaml, attribution.py)
│  ├─ toolchain/(doctor.py, fingerprint.py, blender_probe.py)
│  └─ cli.py
├─ schemas/                  # generated, versioned JSON Schemas (committed)
├─ docs/                     # syntax spec, error catalogue, operator guide, decision log
├─ projects/
│  └─ sample_p0/             # golden screenplay + project config
├─ tests/
│  ├─ unit/ property/ golden/ negative/ determinism/
│  └─ blender/               # X-00a fixtures
└─ reports/                  # phase reports, X-00a results
```

### 3.4 ScriptIt in the architecture (CR-S2)

```
┌──────────────── ScriptIt (Tauri v2 desktop app: Scripted's shell, authoring stage) ────────────────┐
│  UI: React + TypeScript, tokens from UI.md                                                         │
│   Workspaces: Screenplay · Characters · Locations/Anchors/Props · Direction & Shots · Story Bible   │
│               Timeline · Continuity · Search · Exports · Readiness/Review (G1)                      │
│  src/model (types, schema, migrations) · src/editor (Fountain editor) · src/export · src/styles     │
│  Rust backend: atomic folder-of-files I/O · FTS5 index · snapshots · engine JSON-RPC bridge         │
└───────────────┬───────────────────────────────────────────────────────┬────────────────────────────┘
        file contract (always)                                   JSON-RPC over stdio (optional)
                ▼                                                       ▼
   export bundle: screenplay.fountain + scripted.project.yaml    Python engine (this plan, T03–T11):
   + sourcemap.json + manifest.json  (Tier 2, hashed on ingest)   ingest · compile · validate · report · approve
```

Three tiers: **(1) working model** (ScriptIt project folder, JSON) → deterministic export → **(2) pipeline source** (Fountain + director blocks; the only compiler input, REQ-CC-08) → deterministic compile → **(3) Screenplay IR and Staging IR** (engine output). The compiler never reads tier 1. The engine remains the sole authority for validation; ScriptIt's local lint is advisory and uses the same error codes.

### 3.5 Repositories and shared artefacts
- Two repositories: **`ScriptIt`** (existing; desktop app) and **`scripted`** (engine; proposed layout in §3.3).
- **Shared, versioned artefacts** (single source of truth in the engine repo, consumed by ScriptIt through a versioned copy with a CI drift check): JSON Schemas (`schemas/`), error catalogue (codes and messages), controlled vocabularies, the block-syntax version, and the **conformance corpus** (golden + negative Fountain files with expected tokens/findings).
- Field schema (field framework, §5.12): authored in the ScriptIt repo, exported as JSON Schema for the engine's block validation, and checked against the engine's Staging IR schema by a CI test (V-26).

---

## 4. Technical decisions for Phase 0

Each is **Proposed**; the owner confirms at review (§11). Criteria are stated so the decision is evidence-based.

| # | Decision | Proposal | Rationale / criteria |
|---|---|---|---|
| TD-01 | Language/runtime | Python (version pinned at start; ≥ the Python bundled by the pinned Blender is *not* required, because Blender runs as a separate process) | Single orchestration language (PRD §12). |
| TD-02 | Environment pinning | `uv` (or `pip-tools`) with a hash-pinned lockfile; clean-env rebuild test | Reproducibility (P-11, R12). |
| TD-03 | Models/schemas | Pydantic v2 (strict) → exported JSON Schema; schema files versioned and committed | Single source for validation and docs. |
| TD-04 | Director-block data language | A **restricted YAML subset** parsed by a strict parser (e.g. StrictYAML-style: all scalars are strings; no implicit typing; duplicate keys are errors; no anchors/aliases/tags). Candidates evaluated in T03 against: lossless spans, duplicate-key detection, no type coercion, determinism | Avoids YAML implicit-typing traps; keeps blocks writer-friendly. If no library meets all criteria, a small purpose-built parser is written. |
| TD-05 | Fountain parsing | Own tokenizer for the Fountain subset used + extensions; existing Python Fountain libraries evaluated for reuse only if lossless/span-preserving | Losslessness and spans are non-negotiable (REQ-CC-06/08). |
| TD-06 | Numbers in IR | **No floats.** Time = integer milliseconds; frame rate = rational (`fps_num`/`fps_den`); lengths/angles = integer millimetres / millidegrees or decimal strings; focal length = integer mm (or decimal string) | Byte-identical serialisation (Level A). |
| TD-07 | Canonical JSON | UTF-8, sorted keys, no insignificant whitespace, `\n` termination, integers only; applies to serialisation only — **source text is never normalised** | Hash stability. |
| TD-08 | Hashing | SHA-256 over canonical bytes | Standard; content-addressed storage. |
| TD-09 | State store | SQLite (WAL), migrations via versioned SQL | D-027. |
| TD-10 | IDs | Human-readable, upper-snake with type prefix, assigned **by the director in blocks** where authored; compiler-assigned only for structural items (e.g. `SC001` by order), and then recorded and frozen in the project ID ledger so they are never reused or renumbered | Stability; no silent renumbering (REQ-S1-04). |
| TD-11 | Testing | pytest; hypothesis for property tests; golden files; mutation-style negative tests | P-15. |
| TD-12 | Quality gates | ruff + type checker (mypy or pyright) in the test run | Maintainability. |
| TD-13 | CI | A local `make verify`/task runner executing the full suite; hosted CI optional (Q-02-dependent) | Keeps Phase 0 independent of hosting choices. |
| TD-14 | Blender for X-00a | Pin a current LTS release (Q-09); invoke via CLI `--background --python`; no bridge | Measures the baseline without Phase 1 dependencies. |
| TD-15 | ScriptIt stack | Tauri v2 + React 18 + TypeScript + Vite; Rust for file I/O, index and sidecar only (D-F) | Existing implementation retained; light on RP-LOCAL-A. |
| TD-16 | ScriptIt storage | **Project folder of canonical JSON files** (one per scene/entity + manifest) is primary; **SQLite FTS5 index is derived** and rebuildable (D-B); atomic write-temp-then-rename; rolling snapshots; no `localStorage` data | Hashable per entity, diff-friendly, recoverable by hand, matches D-012/D-027. |
| TD-17 | Editor | ProseMirror/Tiptap-family editor with a screenplay schema; the project model stays authoritative (D-A) | Cross-element selection, paste, undo, find, autocomplete, pagination. Licence of each package recorded in the registry before adoption (REQ-LIC). *(Status per report: a 15-element editor exists; the implementation technology is to be confirmed in P0-S00 and, if not ProseMirror-based, evaluated against the criteria in P0-S03.)* |
| TD-18 | Pipeline contract | **Fountain + director blocks** is the normative pipeline input; ScriptIt's JSON is not (ADR-S04) | Byte-exact source and spans for provenance. |
| TD-19 | Export determinism | UTF-8 (no BOM), LF, fixed key order, no timestamps in content files (timestamps only in `manifest.json`) | Level A. |
| TD-20 | Engine bridge | JSON-RPC 2.0 over stdio with the same operations as the CLI; version handshake; engine optional | One compiler, no duplicate logic. |
| TD-21 | PDF/FDX | `pdf-lib` with an embedded open-licence monospace font; own pagination; FDX as XML | No `window.print` dependency. |
| TD-22 | Visual design | Tokens from `UI.md`: neutral dark default, light theme, off-white script page; provenance badges always carry a text label | Neutral surround for judging renders in later phases. |

---

## 5. Specifications

### 5.1 Director-block syntax v1 (proposal — Q-10)

**Design rules.** (1) Valid Fountain: other Fountain tools treat blocks as notes. (2) Deterministic parsing. (3) Everything the PRD lists in §8.2 has a home. (4) Free-form prose fields are carried verbatim and are **never interpreted** in the compile path.

**Block form.** A multi-line Fountain note whose first line is `[[@<kind> <ID>`; content is the restricted YAML subset; closes with `]]` on its own line.

```
[[@character CHR_ARJUN
name: Arjun
appearance: Tall, lean, short black hair, trimmed beard.
attire_default: ATT_ARJUN_CASUAL
voice_note: Warm baritone, quick when angry.
]]
```

**Block kinds**

| Kind | Purpose | Required fields |
|---|---|---|
| `@project` (optional; may live in `scripted.project.yaml`) | Title, defaults overrides, reference frame, aspect/fps/resolution (config only). | — |
| `@character` | Identity, appearance, body, face, hair, features, voice note, default attire. | `name` |
| `@attire` | Named clothing variant for a character. | `character`, `description` |
| `@location` | Location identity, description, **anchor declarations**. | `name`, `description`, `anchors` |
| `@object` | Prop/furniture identity, description, owning location. | `name`, `description` |
| `@shot` | Opens a shot (see below). | `scene`, `location`, `storyboard`, `named_anchors`, `camera` |
| `@note` | Director note attached to preceding element. | `text` |

**Location block with anchors (Q-05 proposal)**

```
[[@location LOC_CLASSROOM
name: Classroom
description: Old brick classroom, tall windows, afternoon light.
anchors:
  - name: desk_left
    description: Teacher's desk, left side of the room, near the blackboard.
  - name: window_wall
    description: Centre of the window wall.
  - name: door_main
    description: Main door, rear right.
]]
```
Anchor names: `[a-z][a-z0-9_]*`, unique within a location. Fully qualified form: `LOC_CLASSROOM.desk_left`.

**Shot block**

```
[[@shot SHOT_001
scene: SC001
location: LOC_CLASSROOM
storyboard: Wide establishing view; Arjun at his desk, Ravi in the doorway.
named_anchors:
  CHR_ARJUN: desk_left
  CHR_RAVI: door_main
  OBJ_LAMP_01: window_wall
relations:
  - subject: OBJ_LAMP_01
    relation: behind
    object: CHR_ARJUN
    frame: scene
camera:
  size: wide
  angle: eye_level
  movement: static
  lens_mm: 35
duration_ms: 4000
lighting: Warm late-afternoon, long shadows.
transition_out: cut
]]
```

**Element-to-shot binding rule (deterministic).** Fountain elements (action, dialogue, parentheticals) after a `@shot` block belong to that shot until the next `@shot` block or scene heading. Elements before the first `@shot` in a scene are **unassigned** and reported (never silently attached).

**Dialogue.** Standard Fountain character cue + dialogue + parenthetical. Parentheticals are stored verbatim as `delivery` text (provenance `DIRECTOR`). Phase 0 performs **no mapping** of delivery text to expressions; an emotion vocabulary, if wanted, is declared by the director later (R-4).

**`named_anchors` semantics (proposal — R-1, needs owner confirmation).** A mapping *entity → anchor* means "this entity is placed at this anchor in this shot." This is the form that makes placement deterministic. The list form (`named_anchors: [desk_left, window_wall]`) is accepted as **"anchors visible/relevant in this shot"** with no placement semantics; an entity with no anchor in a shot is `UNRESOLVED` if it appears in that shot's action/dialogue and has no inherited position from the previous shot (inheritance rule, §5.4).

**Reference frame.** `relations[].frame` ∈ {`camera`, `scene`, `character:<ID>`} is **required**; there is no default frame (Q-14).

**Controlled vocabularies (from PRD §8.3).**
- `camera.size`: establishing · wide · medium · close_up · extreme_close_up · over_the_shoulder
- `camera.angle`: eye_level · high · low · top_down · other(+`angle_note`)
- `camera.movement`: static · pan · tilt · dolly · tracking · crane · orbit · handheld · zoom · other(+`movement_note`)
- `transition_out`: cut · dissolve · fade_in · fade_out · wipe · push · slide · zoom · match_cut · other
- `relation`: behind · in_front_of · left_of · right_of · between · facing · near · on · attached_to
Values outside a vocabulary are **errors**, never guessed. Extending a vocabulary is a CR.

### 5.1.1 Additions adopted from the ScriptIt SRS (Appendix C of the SRS), decided at checkpoint C0

These extend §5.1 and are part of syntax v1 once C0 approves them. All are optional; none changes an existing field.

| Addition | Where | Purpose | Class |
|---|---|---|---|
| `blocking:` list of `{entity, from, to, action, timing_note}` | `@shot` | Movement between declared anchors within a shot | Pipeline (`from`/`to` validated as anchors; `action`/`timing_note` carried verbatim) |
| `sound:` `{ambience, sfx, music_cue}` | `@shot`, `@location` | Sound design intent | Informational |
| `intent:` | `@shot`, `@scene` | Creative intent for the dossier | Informational |
| `composition:` | `@shot` | Depth/framing intent | Informational |
| `@scene` block (optional) | scene | `pipeline_id`, display number, intent, notes, status | Mixed |
| `syntax_version:` header line | file | Compatibility check; engine rejects unknown versions | Pipeline |
| Companion `dossier/*.json` | export bundle | Story bible, timeline, continuity, intent ledger outside the compile path | Informational |

Informational fields are carried in the IR as `DIRECTOR` text with spans and are **never interpreted** by the compiler (P-17).

**Constraint verified at C0:** blocks are Fountain notes; Fountain separates elements at blank lines, so **block content must contain no blank lines and must not contain `]]`**. T02 verifies this against the Fountain specification and at least two third-party parsers and records the result in `docs/syntax_spec.md`.

### 5.2 Provenance model (PRD §6.1)

```json
{
  "value": "warm late-afternoon, long shadows",
  "prov": "DIRECTOR",
  "src": {"file": "screenplay.fountain", "start": 2841, "end": 2884, "line": 61, "col": 11}
}
```
- `DIRECTOR`: text from the director's blocks/Fountain elements.
- `DERIVED`: mechanical normalisation (e.g. ID assignment by order, ordering of shots); must cite the rule ID (`rule: "DERIVE-SC-ORDER"`).
- `DEFAULT`: from the defaults table, with `default_id` and `default_table_version`.
- `UNRESOLVED`: value absent; has `reason` and `blocks: [stage list]`.
- `PROPOSAL`: **not produced in Phase 0** (opt-in feature exists only as a stub in the schema).

### 5.3 Screenplay IR (summary of required content — PRD §9.1)

`project`, `source` {file, sha256, byte_length}, `scenes[]`, `locations[]`, `characters[]`, `attires[]`, `objects[]`, `shots[]` (as authored), `dialogue[]` {id, speaker, text (verbatim), delivery, shot_id, span}, `actions[]` {id, text (verbatim), shot_id, span}, `notes[]`, `timing` as authored, `unassigned_elements[]`, `findings[]`.

### 5.4 Staging IR (summary — PRD §9.2)

Adds, deterministically:
- `entities[]` registry (characters, objects, locations, cameras) with stable IDs.
- `shots[]` resolved: `scene_id`, `location_id`, `placements[]` {entity, anchor_qualified, facing?, provenance}, `relations[]` (validated), `camera` (vocab-validated), `timing` {duration_ms | UNRESOLVED}, `dialogue_ids[]`, `action_ids[]`.
- **State inheritance rule:** an entity placed in shot *N−1* of the same scene with no placement in shot *N* is recorded as `inherited_from: SHOT_N-1` (provenance `DERIVED`, rule `INHERIT-PLACEMENT`), so that cuts never reset state (D-011). Inheritance never crosses scene boundaries; entities newly appearing without a placement are `UNRESOLVED`.
- `asset_requirements[]`: derived list of characters/attires/environments/objects/voices needed, with required licence class (commercial-use), no assets chosen.
- `defaults_used[]`, `unresolved[]`, `contradictions[]`.
- `anchor_bindings[]`: **empty by design in Phase 0** — each declared anchor is listed with `geometry: PENDING_STAGE_3`.

### 5.5 Validation rules and error catalogue (initial)

Severity: **E** blocks G1 · **W** reported, requires owner acknowledgement · **I** informational.

| Code | Sev | Rule |
|---|---|---|
| E-SYN-001 | E | Unterminated director block. |
| E-SYN-002 | E | Director-block data not in the restricted subset (type coercion attempt, alias, tag). |
| E-SYN-003 | E | Duplicate key within a block. |
| E-SYN-004 | E | Unknown block kind. |
| E-ID-001 | E | Duplicate ID. |
| E-ID-002 | E | ID violates naming rule or reuses a retired ID. |
| E-REF-001 | E | Reference to an undefined character/object/location/attire/scene. |
| E-ANC-001 | E | `named_anchors` references an anchor not declared for the shot's location. |
| E-ANC-002 | E | Same entity placed at two anchors in one shot. |
| E-ANC-003 | E | Two entities on one anchor where the anchor is declared `exclusive: true` (optional field). |
| E-REL-001 | E | Relation missing a reference frame. |
| E-REL-002 | E | Relation refers to entity not present in the shot. |
| E-CAM-001 | E | Required camera field missing, or value outside vocabulary. |
| E-DLG-001 | E | Dialogue without a defined speaker. |
| E-DLG-002 | E | Dialogue text in IR differs from source span bytes (integrity check). |
| E-PRV-001 | E | Field lacks provenance or source span where required. |
| E-REQ-001 | E | Required field `UNRESOLVED` (blocks G1). |
| E-CTR-001 | E | Contradictory instructions (e.g. attire changes without instruction; entity in two locations in one scene). |
| E-STG-001 | E | Entity appears in shot action/dialogue but has no placement or inheritance. |
| W-UNA-001 | W | Fountain element not assigned to any shot. |
| W-DEF-001 | W | A `DEFAULT` was applied (blocking in strict mode → E-DEF-001). |
| W-TIM-001 | W | Duration absent (to be computed from audio later). |
| I-ANC-001 | I | Anchor declared but never used. |

The full catalogue is a generated document (`docs/error_catalogue.md`) built from the rule registry so it cannot drift.

### 5.6 Defaults table & strict mode (Q-14)

- Stored in `scripted.project.yaml` → `defaults:`; versioned; each entry has an ID, the field it covers, the value, and a rationale.
- **Proposed:** strict mode **ON** by default for V1; the table starts **empty**. Candidate defaults (none enabled until the owner says so): `camera.lens_mm`, `transition_out: cut`, `shot.duration_ms` policy. Everything the owner leaves out stays a blocking `UNRESOLVED`.

### 5.7 Reports

1. **Ambiguity & validation report** — all findings grouped by severity, with code, message, entity, **source span excerpt (verbatim)**, and a link to the field.
2. **Defaults-used report** — every `DEFAULT` with its table entry.
3. **Round-trip report** — generated from the Staging IR only: per scene → per shot → *who stands where (anchor + description), what the camera does, what is said (verbatim), what is done (verbatim), timing, notes*, with provenance badges. The owner approves against this, not against JSON.
4. **Asset requirement list** — what Stages 2–3–4–6 will need.
Formats: Markdown and a single self-contained static HTML file (no network).

### 5.8 Hashing and the build graph (D-012)

- **Node types (Phase 0):** `source`, `project_config`, `schema_version`, `screenplay_ir`, `staging_ir`, `report`, `approval`.
- **Node hash** = SHA-256(canonical JSON of {kind, input hashes (sorted), params, toolchain fingerprint, schema versions}).
- **Staleness:** changing any input hash marks downstream nodes stale; approvals bound to a stale node are marked **void** (never deleted).
- **Granularity:** per-scene and per-shot sub-nodes in the Staging IR, so a one-shot edit stales only that shot, its scene summary, and dependents (supports D-029 later).
- Cache: unchanged nodes are not recomputed; recomputation must give the same hash (test).

### 5.9 State store (SQLite) — core tables

`projects` · `source_versions(id, sha256, bytes, ingested_at)` · `id_ledger(id, kind, status[active|retired], first_seen_version)` · `nodes(hash, kind, schema_version, payload_ref, created_at)` · `node_inputs(node_hash, input_hash)` · `findings(node_hash, code, severity, span, message)` · `approvals(gate, node_hash, status[approved|void], by, at, note)` · `events(seq, ts, kind, payload)` (append-only) · `licence_records` · `assets` · `toolchain_fingerprints`.
Time stamps live only in the store/events — **never inside hashed IR payloads** (keeps Level A).

### 5.10 Licence & asset registry (REQ-LIC)

- Record fields: `asset_id`, `kind`, `source_url`, `author`, `spdx`, `attribution_text`, `retrieved_at`, `sha256`, `restrictions[]` (e.g. `no_redistribution`, `no_ml_training`, `non_commercial`), `commercial_use` (`yes|no|unknown`), `status` (`pending|cleared|blocked`).
- `allowlist.yaml` (version-controlled, owner-approved SPDX list; initial proposal: CC0-1.0, CC-BY-4.0, MIT, Apache-2.0, BSD variants; GPL-family only for tools run as separate processes, not for bundled content).
- Rule: `commercial_use: unknown` ⇒ `blocked` for production use.
- Known-restriction presets recorded now (so they are enforced later): Mixamo (no redistribution of raw files, no ML training), XTTS-v2 weights (non-commercial), Piper (GPL-3.0 code + per-voice model cards).
- Command: `scripted license add|check|attribution`. No downloading in Phase 0.

### 5.11 Toolchain pin & X-00a (Blender determinism baseline)

**Purpose.** Replace assumption with measurement for Level B determinism, and capture hardware for Q-01 and D-018.

**Procedure**
1. `scripted doctor` records: OS, CPU, RAM, GPU model + driver, Python, Blender (version + binary SHA-256), FFmpeg version, locale/timezone.
2. A **procedurally generated test scene** (primitives, area/sun light, camera, a simple shader with a texture generated in code, a few frames of keyframed motion) is created by a script — no external assets.
3. Render **N = 5** repeats of 3 frames at a fixed resolution with each candidate engine/config on the actual machine: Workbench; EEVEE (default settings); Cycles (fixed seed, fixed samples, denoise on/off). Record frame SHA-256s and render time.
4. Compare: identical across repeats? across a clean restart? across CPU-vs-GPU where available? with a changed seed (must differ in Cycles)?
5. Rebuild the Python environment from the lockfile in a clean directory and re-run the Level A suite; compare output hashes.
6. Report: determinism matrix, timings, recommended perceptual tolerance if bit-exactness fails (e.g. image-diff threshold), and recommendations feeding Phase 1 (D-018).

**Pass criteria.** Level A: identical in all repeats and clean environments. Level B: measured and **documented**, whatever the result — Phase 0 passes on having evidence, not on bit-exactness. If bit-exactness fails for a config, the tolerance policy is defined here and approved by the owner.

### 5.12 Field framework and ScriptIt export contract

**Field schema.** Every director input is declared once (versioned JSON Schema + UI metadata). Each field has:

| Property | Purpose |
|---|---|
| `label`, `help` (one sentence), `example` | Tells the director exactly what to enter |
| `type` / `controlled_vocab` | Picker instead of free text where the pipeline needs a closed list |
| `needed_by` (stage ids) and `kind` (`pipeline` \| `informational`) | Shows why the field exists and whether blank blocks anything |
| `required_when` | e.g. camera size is required only when a shot is marked ready for staging |
| `provenance` badge | *entered by you* · *derived* · *default* · *missing* (text label always present) |
| `error_codes` | Links engine codes (e.g. `E-ANC-001`) to the field |
| `guidance_level` | Hint text on first use, collapsible later |

The same schema generates TypeScript types, the engine's block JSON Schema and the field-reference documentation (T-31). A CI check fails if the field schema and the Staging IR schema disagree (V-26).

**Export contract (tier 2).** `exports/<id>/pipeline/`: `screenplay.fountain`, `scripted.project.yaml`, `sourcemap.json` (element `uid` ↔ byte range), and `manifest.json` (hashes, ScriptIt/schema/syntax versions, settings; the only place timestamps appear). Industry profile: `.fountain` (no director data by default), `.pdf`, `.fdx`, `.txt`. Documents: scene breakdown, character dossier, director's book, shot list and camera guide, continuity bible, locations and props, story bible and timeline, creative intent ledger.

### 5.13 ScriptIt ↔ engine interface (JSON-RPC over stdio)

| Method | Input | Output | Notes |
|---|---|---|---|
| `engine.version` | — | engine, schema, syntax versions | Handshake; mismatch → readiness panel explains, standalone features continue |
| `ingest` | export bundle path | SourceVersion id, source hash | Stores bytes + hash |
| `compile` | SourceVersion id | Screenplay IR + Staging IR hashes, findings | Pure function of inputs |
| `validate` | SourceVersion id | findings `{code, severity, message, span}` | Spans map to fields through `sourcemap.json` |
| `report` | SourceVersion id, kind | report path/content | `roundtrip`, `ambiguity`, `defaults`, `requirements` |
| `approve` | Staging IR hash, note | approval record | G1; void when the hash changes |
| `graph.status` | — | node staleness | Drives *stale* badges |
| `licence.check` | — | registry summary | Informational |

Exit semantics match the CLI (non-zero on blocking findings). The bridge never writes into the project folder; the engine writes only to its own store and report folders.

---

## 6. Work breakdown

Sizes: **S** (small) · **M** · **L**. No calendar estimates are given; sequencing is by dependency. "Done" means the acceptance criteria *and* tests pass.

| ID | Task | Depends | Size | Outputs | Acceptance criteria |
|---|---|---|---|---|---|
| **P0-T01** | Project bootstrap: repo layout, pinned environment, lint/type/test tooling, `make verify`, decision log file | — | S | Repo skeleton, lockfile | Clean-env rebuild works; `verify` runs green on an empty suite. |
| **P0-T02** | Syntax spec v1 document (§5.1 turned into `docs/syntax_spec.md`) + examples, incl. a *Writer's Quick Guide* | — | M | Syntax spec, guide | Owner approves; frozen as v1 (changes only via CR). |
| **P0-T03** | Parser: tokenizer for Fountain subset + director blocks; evaluate YAML-subset options (TD-04/05) | T01, T02 | L | `syntax/`, evaluation note | Lossless property test passes on corpus + 10,000 generated inputs; spans verified; unknown/invalid constructs produce E-SYN codes. |
| **P0-T04** | ID system, ID ledger, naming rules, retired-ID handling | T01 | S | `ir/ids.py`, ledger table | Duplicate/reuse tests pass; ledger survives re-ingest. |
| **P0-T05** | Provenance model + Screenplay IR models + JSON Schema export | T03, T04 | M | `ir/`, `schemas/screenplay_ir.v1.json` | Every semantic field is `Prov[T]`; schema committed; schema-roundtrip tests pass. |
| **P0-T06** | Staging IR models + compiler (placements, inheritance, shot list, asset requirements, anchor listing) | T05 | L | `compile/`, `schemas/staging_ir.v1.json` | Golden outputs match; inheritance and `UNRESOLVED` rules proven by tests. |
| **P0-T07** | Validator engine + rule set + generated error catalogue | T05, T06 | M | `validate/`, `docs/error_catalogue.md` | Each rule has ≥1 positive and ≥1 negative test; catalogue autogenerated; E-DLG-002 verifies byte equality to source. |
| **P0-T08** | Project config + defaults table + strict mode | T05 | S | `scripted.project.yaml` spec, loader | Strict mode turns W-DEF into E-DEF; table versioned and hashed into node inputs. |
| **P0-T09** | Reports: ambiguity/validation, defaults-used, round-trip, asset requirement list (MD + static HTML) | T06, T07 | M | `report/` | Round-trip report reviewed by the owner on the sample; contains every dialogue/action line verbatim; no network access required. |
| **P0-T10** | Canonical serialisation, hashing, build-graph skeleton, staleness, caching | T05, T06 | M | `graph/` | Re-run gives identical hashes; editing one shot stales only that shot + dependents; unchanged nodes are cache hits. |
| **P0-T11** | SQLite state store, events, approvals (G1), void-on-stale | T10 | M | `store/` | Approve → edit → approval void; history retained; no timestamps inside hashed payloads. |
| **P0-T12** | Licence & asset registry, allow-list, presets, attribution export | T01 | M | `registry/` | `commercial_use: unknown` blocks; presets enforce Mixamo/XTTS/Piper restrictions; attribution file generated from records. |
| **P0-T13** | Golden corpus + negative corpus (one failing screenplay per error code) + property-based tests | T03–T09 | L | `tests/` | Every error code in the catalogue is triggered by a negative case; corpus approved by the owner. |
| **P0-T14** | Level A determinism suite: repeat runs, clean-env, shuffled-input-order, different working directory, different OS locale/timezone | T10, T13 | M | `tests/determinism/` | Byte-identical outputs in all variants. |
| **P0-T15** | **X-00a**: toolchain `doctor`, fingerprint, Blender headless baseline, report | T01 | M | `toolchain/`, `reports/X-00a.md` | Procedure §5.11 completed; matrix and recommendation delivered. |
| **P0-T16** | CLI + operator guide + Phase 0 report + decision-log update | all | M | `cli.py`, `docs/operator_guide.md`, `reports/phase0_report.md` | Full workflow runs end-to-end from CLI on the sample; report lists results against §7. |

**Critical path (engine):** T02 → T03 → T05 → T06 → T07 → T09 → T13 → T14 → T16. T12 and T15 run in parallel after T01. **T15 should start early** because it feeds Q-01 and Phase 1 planning.

### 6.1 ScriptIt track (parallel; CR-S2)

Status key: **R** = reported implemented, to be verified · **P** = partially reported · **N** = not reported / remaining. "Done" means acceptance criteria and tests pass. Task numbers in brackets are the change-plan tasks (`ScriptIt_Repo_Review_and_Change_Plan.md`).

| ID | Task | Depends | Status | Acceptance criteria |
|---|---|---|---|---|
| **P0-S00** | **Verify and baseline.** Make the refactor visible on the remote, record toolchain versions, install MSVC Build Tools and Windows SDK so `cargo check` and `tauri build` succeed on Windows 11, run `npm run check/test/build`, tag the baseline; archive a backup of the owner's real data before further storage changes [T-00] | — | N | Clean build from lockfiles; native `tauri build` produces an installer; backup stored outside the repo; baseline tag and verification report committed. |
| **P0-S01** | Data safety: schema-validated load with quarantine, no overwrite on parse failure, guarded writes, autosave, crash-safe atomic writes, snapshots, safe restore/import, no credentials [T-01…T-05] | S00 | R | Corruption fixtures (≥ 5) never replace data; scripted kill-during-typing test loses at most one debounce interval; `.scriptit` export → import deep-equals; restore creates a pre-restore snapshot; no password field or `localStorage` data store remains. |
| **P0-S02** | Project model v3, schema, migrations v1/v2 → v3 with migration report; pipeline IDs assigned once and frozen [T-15] | S00 | R | JSON Schema committed; migrations tested on fixtures incl. the owner's real data; reordering never changes a `pipelineId`. |
| **P0-S03** | Screenplay editor: 15 Fountain elements, Enter/Tab flow, visible element label, paste, undo/redo, autocomplete, find/replace, delete/reorder/duplicate for elements and scenes, structured scene heading decoupled from title, navigator, Direction drawer at all window sizes, Write/Direct/Review modes [T-06, T-07, T-16, T-17] | S02 | R | Owner writes a full scene keyboard-only; copy/paste across scenes keeps types; undo survives type changes; drawer reachable at 900 px; editor technology recorded against TD-17. |
| **P0-S04** | **Field framework** and shared field schema (§5.12) applied to all director forms; field reference generated [T-18, T-31] | C0 | N | All forms rendered from schema; adding a field means editing the schema only; V-26 passes. *Starts after C0.* |
| **P0-S05** | Entities and direction: characters (separate fields, appearance, attire, beats), locations with anchors, props, shot planner (`named_anchors` pickers limited to declared anchors, relations with required frame, camera pickers from vocabularies, blocking, lighting, sound, intent), continuity, real links, timeline fixes [T-09, T-10, T-19, T-27, T-28] | S02, C0 | R | The Appendix A sample can be entered entirely through the UI and exports a source that compiles with zero blocking findings (V-22). Shot-planner fields follow the frozen syntax; changes after C0 are applied. |
| **P0-S06** | Exports: industry and pipeline Fountain (+ `sourcemap.json`, `manifest.json`), `pdf-lib` PDF with own pagination, FDX, `.txt`, eight dossiers, bundle layout [T-12, T-29] | S05 | R | Byte-identical re-export (V-21); PDF checked against reference screenplays; Fountain/FDX opened in two third-party tools; no duplicate headings. |
| **P0-S07** | Engine link: JSON-RPC bridge to the real engine, readiness panel, findings with jump-to-field via source map, round-trip report viewer, G1 approval bound to the Staging IR hash and shown *stale* after edits, strict-mode and defaults editor [T-30, T-32] | T03–T11, S06 | P | Every error code in the catalogue has a visible, clickable home; G1 recorded from the UI and voided on edit; standalone features unaffected when the engine is absent (V-24). |
| **P0-S08** | Search: project-wide find and the query syntax (`char:`, `loc:`, `angle:` … full grammar of SRS §11) on the derived FTS5 index; saved queries [T-33] | S02 | P | SRS §11.2 examples return correct results; index rebuilds from files. |
| **P0-S09** | Quality foundation: test suite beyond the 5 smoke tests (model, migrations, Fountain round-trip property tests, export golden files, editor flows), Playwright key flows, ESLint/Prettier, CI on Windows, coverage threshold on core logic [T-22] | S00 | P | ≥ 80% line coverage on `src/model`, `src/export`, `src/editor` logic; CI green on Windows; golden-file and property tests present. |
| **P0-S10** | Hygiene and hardening: remove generated files, root README, licence decision, restrictive CSP, explicit Tauri capabilities, docs rewrite to match reality, accessibility pass, command palette/shortcuts/immersive mode [T-20, T-21, T-23, T-24, T-25] | S00 | N | No generated files tracked; CSP set; docs match behaviour; keyboard-only and screen-reader checklist passes (V-29). |
| **P0-S11** | Extensibility (Should): plugin protocol (out-of-process importers/exporters/templates) and headless `export`, `lint`, `query` commands [T-26] | S06, S08 | N | Example plugin works; headless export is byte-identical to the UI export. |
| **P0-S12** | Conformance and integration: shared conformance corpus (ScriptIt parser vs engine parser), the real screenplay as corpus entry #2, end-to-end test *ScriptIt export → engine compile → report → G1* | T03, T13, S06 | N | Both parsers pass the corpus; end-to-end test runs in CI; negative corpus findings map to fields in ScriptIt. |

**Combined critical path:** S00 → S01 → S02 → (T02/C0) → S04/S05 → S06 → T03…T11 → S07 → S12 → exit gate. S03, S08, S09, S10 run alongside; S11 is Should.

**Checkpoints with the owner**
- **C0:** syntax spec v1 draft (T02) including §5.1.1 additions and the blank-line constraint — approve or amend before T03 and S04/S05 shot-planner changes start.
- **CS0:** ScriptIt verification report (S00) — baseline confirmed before further work.
- **C1:** round-trip report on the sample, viewed in ScriptIt (T09, S07) — "does this say what I wrote?"
- **C2:** X-00a results — hardware and determinism findings.
- **CS1:** end-to-end test on the real screenplay (S12).
- **C3:** Phase 0 gate review.

---

## 7. Validation criteria

| ID | Criterion | Method | Threshold |
|---|---|---|---|
| V-01 | **Lossless parsing**: tokens concatenate to source bytes | Property test + corpus | 100% |
| V-02 | **Dialogue fidelity**: each IR dialogue string byte-equals its source span | E-DLG-002 on every golden file | 100%, zero exceptions |
| V-03 | **No silent omission**: every Fountain element and block is either in the IR or listed as unassigned/unknown | Coverage test: element count in = items in IR + reported | 100% |
| V-04 | **Level A determinism** | T14 suite (repeat, clean env, reordered inputs, other cwd/locale) | Byte-identical |
| V-05 | **Provenance completeness** | Schema + E-PRV-001 | 100% of semantic fields |
| V-06 | **Error catalogue coverage** | Negative corpus triggers every code | 100% of codes |
| V-07 | **Anchor integrity** | E-ANC rules + sample | Undeclared anchors always caught; no placements created without a director anchor |
| V-08 | **Strict-mode behaviour** | Tests | Any `DEFAULT` blocks in strict mode |
| V-09 | **Staleness correctness** | Graph tests (edit one shot) | Only expected nodes stale; approvals void |
| V-10 | **Approval workflow** | Store tests | G1 binds to Staging IR hash; voids on change; history retained |
| V-11 | **Round-trip readability** | Owner review (C1) on the sample | Owner confirms the report reflects the screenplay faithfully |
| V-12 | **Licence gating** | Registry tests | Unknown/blocked licences cannot be marked cleared; presets enforced |
| V-13 | **Toolchain reproducibility** | Clean-env rebuild + doctor fingerprint | Same results; fingerprint recorded |
| V-14 | **X-00a completeness** | Report delivered | Determinism matrix + hardware profile + tolerance recommendation |
| V-15 | **Schema stability** | JSON Schema committed; breaking change detector | No unreviewed schema drift |
| V-16 | **No LLM/network in compile path** | Test with network disabled; import audit | Passes |
| V-17 | **ScriptIt data safety**: no silent replacement of stored data | ≥ 5 corrupt/oversized/hand-edited fixtures; write-failure injection | Data never replaced; error shown |
| V-18 | **Autosave and crash recovery** | Scripted kill during typing (≥ 100 runs) | Loss ≤ one debounce interval; status never claims saved after a failed write |
| V-19 | **Migration fidelity** | v1/v2 fixtures incl. the owner's real data | Zero loss; migration report lists every split/discard |
| V-20 | **Fountain round-trip** (ScriptIt) | Property tests + conformance corpus | Dialogue and action text character-identical |
| V-21 | **Export determinism** | Repeat exports; different locale/timezone/working directory | Byte-identical content files |
| V-22 | **Authoring completeness** | Appendix A sample and the real screenplay entered/imported in ScriptIt, exported, compiled | Zero blocking findings; no director decision lost (every entered field appears in the source, dossier or both) |
| V-23 | **Third-party compatibility** | PDF vs reference screenplays; Fountain/FDX opened in two external tools | Layout and content match; no import errors |
| V-24 | **Standalone operation** | Run with engine absent and network disabled | All SRS standalone features work; clear empty state in readiness/review |
| V-25 | **No stored credentials / no `localStorage` store** | Code and data audit | None present |
| V-26 | **Schema agreement** | CI check field schema ↔ Staging IR schema ↔ error catalogue | No drift |
| V-27 | **Native build** | `tauri build` on Windows 11 (RP-LOCAL-A) | Installer produced; app starts offline |
| V-28 | **Performance** | 120-page screenplay on RP-LOCAL-A | Opens < 3 s; typing latency imperceptible; search < 300 ms |
| V-29 | **Accessibility** | Keyboard-only walkthrough; screen-reader labels; contrast audit of tokens | Checklist passes; AA contrast |
| V-30 | **Review-in-UI** | Owner reviews the round-trip report and records G1 inside ScriptIt (C1) | Owner confirms fidelity |

---

## 8. Completion requirements (exit gate for Phase 0)

Phase 0 is complete only when **all** are true:

1. All tasks P0-T01…T16 and P0-S00…S10 and S12 meet their acceptance criteria (S11 is Should).
2. All validation criteria V-01…V-30 pass (V-11 and V-30 by owner confirmation).
3. **Syntax spec v1** and **IR schemas v1** are frozen and approved by the owner.
4. The sample screenplay **and the owner's real screenplay scene(s)** compile to a **Staging IR with zero blocking findings**, authored and exported through ScriptIt, and the owner has recorded **G1 approval** on the hash from within ScriptIt.
4a. ScriptIt installs and runs offline on RP-LOCAL-A, has no stored credentials, and demonstrates autosave and crash recovery.
5. The negative corpus demonstrates every error code.
6. X-00a report delivered; hardware profile recorded (answers Q-01 for planning) and the Level B tolerance policy approved by the owner.
7. The Phase 0 report is written: results versus criteria, defects, deviations, decisions, open questions, risks status, and recommendations for Phase 1.
8. The PRD is updated by CR if any decision changed (version bump), and the decision log is current.
9. The Phase 1 implementation document is drafted from the PRD + Phase 0 report **only after** this gate.

**Hold conditions:** any V-02, V-04, V-16, V-17 or V-22 failure blocks the gate (they underpin D-008, P-16 and the promise that no creative decision is lost).

---

## 9. Risks specific to Phase 0

| # | Risk | Mitigation |
|---|---|---|
| PR-1 | Syntax too heavy for the director to write comfortably | Writer's Quick Guide; round-trip report; early owner trial at C0; syntax changes allowed *before* freeze. |
| PR-2 | YAML-subset library fails the criteria (hidden type coercion, spans) | T03 evaluation; fallback to purpose-built parser. |
| PR-3 | Ambiguity in `named_anchors` semantics | Decision R-1 before T06. |
| PR-4 | Over-strict validation blocks legitimate screenplays | Severity levels; owner-approved defaults table; warnings acknowledged rather than blocking where appropriate. |
| PR-5 | Bit-exact Blender renders not achievable | Measured in X-00a; perceptual tolerance policy; Level A unaffected. |
| PR-6 | Scope creep (e.g. starting Blender commands early) | Out-of-scope list (§2.2); CR process. |
| PR-7 | Hardware unknown/limited | `doctor` + X-00a gather it; Q-01 answered with data. |
| PR-8 | Sample screenplay unrepresentative | The real screenplay used in the ScriptIt demonstration becomes corpus entry #2 (P0-S12). |
| PR-9 | **Phase 0 size roughly doubles** with the ScriptIt track | Parallel tracks; engine tasks do not wait for UI; ScriptIt scope capped at the SRS "Must" items plus the listed Should items; no new features without CR. |
| PR-10 | Reported ScriptIt work not verifiable or not on the remote | P0-S00 first; nothing counted as done until verified (CS0). |
| PR-11 | Native build blocked (missing MSVC `link.exe`) | Install Visual Studio Build Tools with the C++ workload and Windows SDK; record in toolchain pin; V-27. |
| PR-12 | Two Fountain parsers (TypeScript in ScriptIt, Python in the engine) drift | Shared conformance corpus; engine authoritative; ScriptIt lint advisory; V-20, P0-S12. |
| PR-13 | Python engine sidecar packaging on Windows (bundled interpreter, antivirus, paths) | Spike in P0-S07 early; engine remains usable as a CLI without bundling; ScriptIt works without it. |
| PR-14 | Editor dependency licensing/maintenance | Licence recorded in the registry before adoption; editor isolated behind the model layer (D-A). |
| PR-15 | PDF/pagination fidelity versus industry layout | Reference-script comparison (V-23); layout constants configurable; PDF is a view, never the pipeline input. |

---

## 10. Phase 0 deliverables

1. Syntax spec v1 + Writer's Quick Guide.
2. Parser, IR models, compiler, validator, reports, graph, store, registry, CLI (source code).
3. Versioned JSON Schemas (Screenplay IR v1, Staging IR v1, report schemas).
4. Error catalogue (generated).
5. Golden and negative corpora; test suite; Level A determinism suite.
6. X-00a report and environment fingerprint.
7. Operator guide.
8. Phase 0 report.
9. Updated decision log (and PRD CRs, including CR-S2 merged as PRD v1.2).
10. **ScriptIt** application (installer), source, field schema and reference, shared conformance corpus, export bundles for the sample and the real screenplay, human document set, verification report (CS0) and ScriptIt test/coverage report.
11. Updated ScriptIt documentation (`docs/`) matching the implemented behaviour; `UI.md` design tokens.

---

## 11. Decisions recorded

All items below are **adopted** (recommended defaults, confirmed where the owner replied) and can change only through the change-request process before the relevant freeze (syntax: C0).

### 11.1 Phase 0 review items (from v0.9)
| Ref | Decision | Adopted |
|---|---|---|
| R-1 | `named_anchors` = mapping *entity → anchor* (placement); list form only as "relevant anchors". | Yes |
| R-2 | Anchors declared in `@location` blocks; shots cannot invent anchors. | Yes |
| R-3 | Strict mode on by default; defaults table empty at start. | Yes |
| R-4 | Parentheticals stored verbatim; emotion vocabulary director-declared later. | Yes |
| R-5 | Reference frame required on every relation. | Yes |
| R-6 | Placement inheritance within a scene only, labelled `DERIVED`. | Yes |
| R-7 | Director-authored IDs; compiler assigns only structural IDs and freezes them. | Yes |
| R-8 | Integer milliseconds; no floats in IR. | Yes |
| R-9 | Block syntax `[[@kind ID … ]]` with restricted YAML, trialled at C0 on the real screenplay. | Yes |
| R-10 | Licence allow-list initial content as in §5.10. | Yes; edits via registry file |
| R-11 | Blender: current LTS at the start of T15. | Yes |
| R-12 | Local `make verify` first; hosted CI for ScriptIt (GitHub Actions on Windows) as part of P0-S09. | Yes |

### 11.2 ScriptIt decisions (from the repository review)
| Ref | Decision | Adopted |
|---|---|---|
| D-A | Editor on ProseMirror/Tiptap family with a screenplay schema; model authoritative. | Yes (implementation technology confirmed in P0-S00/S03 against TD-17) |
| D-B | Folder-of-files primary storage; SQLite FTS5 as derived index. | Yes |
| D-C | No login; author profile only. | Yes (reported done) |
| D-D | Authorship email deferred; local authorship record in the export manifest. | Yes |
| D-E | Neutral dark default, light theme, off-white script page (`UI.md`). | Yes (reported done) |
| D-F | Rust for I/O, index, sidecar only. | Yes |
| N-1 | Naming: Scripted = whole production; ScriptIt = this tool/stage. | Yes |
| N-2 | Scheduling: ScriptIt UI and engine tasks run in parallel; field framework and shot-planner changes follow C0. | Yes |

### 11.3 Inputs used when available (not blockers)
- Hardware facts for `doctor`/X-00a (RP-LOCAL-A is the active profile).
- The real screenplay source (as Fountain or ScriptIt project folder) for corpus entry #2.
- The ScriptIt commits on the remote for P0-S00.

---

## Next steps (in order)
1. **P0-S00** — verify and baseline ScriptIt; fix the native build (MSVC Build Tools + Windows SDK); tag the baseline; archive real data.
2. **P0-T01** and **P0-T15 (X-00a)** — engine bootstrap and hardware/determinism baseline, in parallel with step 1.
3. **P0-T02 → C0** — freeze syntax v1 including §5.1.1 and the blank-line constraint, trialled on the real screenplay exported from ScriptIt.
4. **P0-S01…S03, S08, S09, S10** — complete data safety, model, editor, search, tests, hardening while the engine parser is built (**P0-T03…T06**).
5. **P0-S04, S05, S06** — field framework, shot planner to the frozen syntax, final exports.
6. **P0-T07…T14** — validator, reports, graph, store, registry, corpora, determinism suite.
7. **P0-S07, S12** — engine link, review workspace, end-to-end test on the real screenplay (**CS1**), G1 recorded in ScriptIt.
8. **P0-S11** (Should), **P0-T16**, Phase 0 report, **C3** gate review, then the Phase 1 plan (storyboard spine and look-dev; Render Job interface per PRD §7.8) drafted from PRD + Phase 0 report.

---

## Appendix A — Illustrative sample screenplay (golden file #1)

> Illustrative only: invented to exercise the syntax; names follow the examples in your original spec. Replace or extend with your own scene (Q-08).

```
Title: Sample Phase 0 — "The Late Bell"
Author: (project owner)

[[@location LOC_CLASSROOM
name: Classroom
description: Old brick classroom, tall windows, late afternoon light.
anchors:
  - name: desk_left
    description: Teacher's desk, left of the room, near the blackboard.
  - name: window_wall
    description: Centre of the window wall.
  - name: door_main
    description: Main door, rear right.
]]

[[@character CHR_ARJUN
name: Arjun
appearance: Tall, lean, short black hair, trimmed beard.
attire_default: ATT_ARJUN_CASUAL
]]

[[@character CHR_RAVI
name: Ravi
appearance: Shorter, round glasses, loose curly hair.
attire_default: ATT_RAVI_UNIFORM
]]

[[@attire ATT_ARJUN_CASUAL
character: CHR_ARJUN
description: Grey shirt, dark trousers.
]]

[[@attire ATT_RAVI_UNIFORM
character: CHR_RAVI
description: White shirt, navy school tie.
]]

[[@object OBJ_LAMP_01
name: Desk lamp
description: Brass desk lamp with a green shade.
location: LOC_CLASSROOM
]]

INT. CLASSROOM - DAY

[[@shot SHOT_001
scene: SC001
location: LOC_CLASSROOM
storyboard: Wide view. Arjun at the desk, Ravi hesitating at the door.
named_anchors:
  CHR_ARJUN: desk_left
  CHR_RAVI: door_main
  OBJ_LAMP_01: window_wall
relations:
  - subject: OBJ_LAMP_01
    relation: behind
    object: CHR_ARJUN
    frame: scene
camera:
  size: wide
  angle: eye_level
  movement: static
  lens_mm: 35
duration_ms: 4000
transition_out: cut
]]

Arjun grades papers. The bell has already rung. Ravi lingers at the door.

[[@shot SHOT_002
scene: SC001
location: LOC_CLASSROOM
storyboard: Medium shot on Arjun, slight low angle.
named_anchors:
  CHR_ARJUN: desk_left
camera:
  size: medium
  angle: low
  movement: static
  lens_mm: 50
transition_out: cut
]]

ARJUN
(angrily)
You are late again.

[[@shot SHOT_003
scene: SC001
location: LOC_CLASSROOM
storyboard: Medium over-the-shoulder, Ravi facing Arjun.
named_anchors:
  CHR_RAVI: door_main
  CHR_ARJUN: desk_left
camera:
  size: over_the_shoulder
  angle: eye_level
  movement: static
  lens_mm: 50
transition_out: cut
]]

RAVI
(nervously)
The bus broke down, sir.
```

**Expected compile result (for the golden test):**
- Entities: 1 scene, 1 location (3 anchors, all used), 2 characters, 2 attires, 1 object, 3 shots.
- Text: 2 dialogue lines, verbatim, with delivery `"(angrily)"` and `"(nervously)"`; 1 action line, bound to SHOT_001.
- Placements: SHOT_001 has 3 explicit placements. SHOT_002 has Arjun explicit, with Ravi and the lamp carried over by `INHERIT-PLACEMENT` and labelled `DERIVED`. SHOT_003 has Ravi and Arjun explicit. The carry-over behaviour is decision R-6.
- No `DEFAULT`s (strict mode).
- Findings: `W-TIM-001` for SHOT_002 and SHOT_003, which have no duration. Durations are normally absent before audio exists, so I recommend `W-TIM-001` stays a warning and not an error.

## Appendix B — Illustrative Staging IR excerpt (shape, not final)

```json
{
  "schema": "staging_ir.v1",
  "source": {"file": "screenplay.fountain", "sha256": "…", "bytes": 3921},
  "shots": [
    {
      "id": "SHOT_001",
      "scene_id": "SC001",
      "location_id": "LOC_CLASSROOM",
      "placements": [
        {"entity": "CHR_ARJUN", "anchor": "LOC_CLASSROOM.desk_left",
         "prov": "DIRECTOR", "src": {"start": 1204, "end": 1227, "line": 44, "col": 3}},
        {"entity": "CHR_RAVI", "anchor": "LOC_CLASSROOM.door_main", "prov": "DIRECTOR", "src": {"…": "…"}}
      ],
      "relations": [
        {"subject": "OBJ_LAMP_01", "relation": "behind", "object": "CHR_ARJUN",
         "frame": "scene", "prov": "DIRECTOR", "src": {"…": "…"}}
      ],
      "camera": {"size": "wide", "angle": "eye_level", "movement": "static", "lens_mm": 35, "prov": "DIRECTOR"},
      "timing": {"duration_ms": 4000, "prov": "DIRECTOR"},
      "dialogue_ids": [],
      "action_ids": ["ACT_001"]
    }
  ],
  "anchor_bindings": [
    {"anchor": "LOC_CLASSROOM.desk_left", "geometry": "PENDING_STAGE_3"}
  ],
  "defaults_used": [],
  "unresolved": [],
  "contradictions": []
}
```

## Appendix C — CLI sketch

```
scripted doctor                       # environment + hardware fingerprint
scripted ingest <project>             # store source bytes + hash
scripted parse <project>              # tokens + spans (debug)
scripted compile <project>            # Screenplay IR → Staging IR
scripted validate <project> [--strict]
scripted report <project>             # ambiguity, defaults, round-trip, requirements
scripted graph status <project>       # fresh / stale nodes
scripted approve G1 <project>         # binds approval to Staging IR hash
scripted license add|check|attribution
scripted x00a run                     # Blender determinism baseline
```
Exit codes: `0` success · `1` blocking findings · `2` usage/config error · `3` internal error.

---

## Appendix D — PRD amendment record (CR-S2, to be merged as PRD v1.2)

| PRD location | Amendment |
|---|---|
| §0 / naming | Scripted = whole production; ScriptIt = authoring stage and UI foundation. |
| §1 objectives | Add: *a director can enter, review and approve all pipeline inputs through guided UI without editing text files.* |
| §3 principles | P-22 **UI per stage** (every phase ships its workspace and a UI exit criterion) · P-23 **Field transparency** (every director-entered field states what it is, why it is needed and which stage consumes it) · P-24 **Progressive disclosure** (writing is never blocked by pipeline data; readiness is opt-in) · P-25 **Show what will happen** (preview/diff before any expensive or irreversible action). |
| §4 decisions | D-041 Scripted/ScriptIt naming and ScriptIt as UI foundation · D-042 schema-driven fields as single source of truth · D-043 editor on ProseMirror family · D-044 folder-of-files storage with derived SQLite index · D-045 authorship email deferred. |
| §7 | New §7.9 **Scripted UI layer**: shared shell, workspaces per stage, field framework, engine link; no embedded 3D viewport (heavy visuals shown as engine-generated images/video). |
| §8 | Authoring layer restated as the Authoring workspace; director-block syntax remains the pipeline contract. |
| §15 roadmap | Every phase gains a UI deliverable and exit criterion; Phase 0 includes ScriptIt as described here. |
| §17 risks | Add PR-9…PR-15 summary (Phase 0 size, verification, native build, parser drift, sidecar packaging, editor licensing, PDF fidelity). |
| Phase 0 protection (cloud addendum) | Unchanged: cloud rendering still adds nothing to Phase 0. |

## Appendix E — ScriptIt module map (as reported, for P0-S00 verification)

| Path | Role |
|---|---|
| `src/model/types.ts`, `schema.ts`, `migrations.ts` | v3 entities, validation, v1/v2 → v3 migration and report |
| `src/editor/ScreenplayEditor.tsx` | Fountain screenplay editor (15 elements) |
| `src/workspaces/DirectionDrawer.tsx`, `CharactersWorkspace.tsx`, … | Direction and shot planner, characters, locations/anchors/props, bible, timeline, continuity, search, readiness/G1 |
| `src/styles/tokens.css`, `app.css` | `UI.md` tokens and layout |
| `src-tauri/src/main.rs` | Atomic file I/O, FTS5 index, snapshots, engine bridge |
| `exports/` | Export bundle output, including the demonstration PDF |
| Tests | `npm test` — 5 Vitest tests (to be extended in P0-S09) |
