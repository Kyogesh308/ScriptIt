# ScriptIt — Software Requirements Specification (SRS)

**ScriptIt: standalone screenwriting and director-planning application, and the authoring stage of the Scripted pipeline**

| | |
|---|---|
| **Document** | `SCRIPTIT_SRS.md` |
| **Version** | 0.9 — draft for owner review |
| **Date** | 6 December 2026 |
| **Derives from** | *Scripted — Master PRD v1.1* · *Scripted — Phase 0 Foundations Implementation Plan v0.9* · *ScriptIt — Codebase Status, Issues, Output Formats & Fields* (owner-supplied audit) |
| **PRD IDs implemented** | OBJ-02/03/04, D-001–D-004, D-008, D-012, D-015, D-019, D-025–D-027, D-029, P-01–P-03, P-11, P-16–P-19, REQ-AU-01…03, REQ-CC-01…08, REQ-IR-01…03, REQ-S1-01…08 |
| **Status of this SRS** | Requirements are **proposed** until the owner approves them. Items marked *Provisional* interact with decisions in the PRD/Phase 0 plan that are still open (see §0.3, §16). |

---

## 0. Document control

### 0.1 Naming
**Scripted** is the overall pipeline project. **ScriptIt** is the existing authoring application, which becomes (a) Scripted's *authoring layer* (PRD §8) and (b) a complete standalone screenwriting tool. This SRS uses "ScriptIt" for the application and "the engine" for the Phase 0 deterministic core (parser, compiler, validator, state store — Python, per Phase 0 TD-01).

### 0.2 Conventions
- **Requirement IDs:** `SR-<AREA>-nn`. Priority: **M**ust / **S**hould / **C**ould (MoSCoW).
- **Status tags:** **[EXISTING]** implemented in the current prototype per the audit · **[FIX]** exists but defective · **[NEW]** proposed addition.
- **Pipeline tags:** **(P)** data consumed by the pipeline engine · **(I)** informational — kept, exported and packaged but never interpreted by the compile path (PRD §6.4).
- **Audit IDs:** `BUG-nn` refer to the defect register in §3.3 (named distinctly from PRD decision IDs `D-nnn`).
- **Architecture decisions:** `ADR-S01…` in §4.4.

### 0.3 Relationship to the Phase 0 documents — change required
The Phase 0 plan (v0.9, §1 *Non-objectives*, §2.2) states that Phase 0 builds **no UI beyond CLI and a static HTML report**. Making ScriptIt part of Phase 0 is therefore a **scope extension** that needs the owner's approval through the PRD change process (§0.3 of the PRD):

- **CR-S1 (proposed):** Add *ScriptIt* as a Phase 0 component: the authoring tool that produces the Phase 0 source artefact (`screenplay.fountain` + project config) and hosts the G1 review. Amend Phase 0 plan §1 (non-objectives) and §2 (scope), add the ScriptIt milestones of §15 as a parallel track, and add the completion criteria of §15.3 to the Phase 0 exit gate. PRD → v1.2; Phase 0 plan → v1.0.
- Nothing in this SRS changes any **Decided** PRD decision. Where this SRS proposes an addition to the Phase 0 director-block syntax (not yet frozen — Phase 0 task P0-T02), it is listed in **Appendix C** as input to checkpoint C0, not as a change.

---

## 1. Purpose, vision and principles

### 1.1 Purpose
Define the complete requirements for evolving the ScriptIt prototype into a professional, local-first screenwriting and director-planning tool whose output is both (1) industry-standard screenplay deliverables and (2) the deterministic, structured source consumed by the Scripted pipeline.

### 1.2 The core problem it solves
A conventional screenplay export keeps dialogue and action but loses the writer-director's intent: why a scene exists, how it should look and sound, where people stand, what the camera does, what must stay consistent. ScriptIt makes **every creative, visual and technical decision capturable at the moment it is made**, in structured form, so none is lost when writing ends and directing begins.

### 1.3 Two roles, one product
| Role | Needs | Without the pipeline? |
|---|---|---|
| **Standalone tool** | Fast, correct screenplay writing; Fountain/PDF/FDX export; character, scene and production dossiers. | **Fully functional** (§12). |
| **Pipeline authoring stage** | Deterministic Fountain + director-block output; named anchors; Staging IR review; G1 approval. | Requires the engine; degrades gracefully when it is absent. |

### 1.4 Design principles
| ID | Principle | Consequence |
|---|---|---|
| SP-1 | **Writing first, direction on demand.** The default view is a clean screenplay. Director data is added through progressive disclosure. | No director field is ever *required* to write. |
| SP-2 | **Director-first.** The writer's decisions are the only creative authority. | ScriptIt never invents, auto-fills or "improves" creative content (PRD P-02, P-17, D-026). |
| SP-3 | **Nothing is lost.** Every field the writer enters is stored, exported somewhere human-readable, and round-trips. | Complete dossier outputs (§8). |
| SP-4 | **Local-first, plain-text friendly.** Data lives in files the writer owns. | No accounts, no cloud, no opaque store (ADR-S02). |
| SP-5 | **Deterministic output.** Same project state → byte-identical exports. | Required by PRD §6.3 Level A. |
| SP-6 | **Pipeline-ready by construction.** Structured entry makes invalid pipeline data hard to enter. | e.g. anchors chosen from a declared list, not typed. |
| SP-7 | **Small surface.** Every feature must earn its place by serving writing or retaining direction. | Anti-feature list, §13.5. |

### 1.5 Non-goals
Cloud accounts or sync; real-time multi-user editing (architecture is *ready*, feature is not built); AI writing assistance; budgeting/scheduling/call sheets; 3D previsualisation (that is the pipeline); social or publishing features; automatic creation of director data.

---

## 2. Users and scenarios

| Actor | Description |
|---|---|
| **Writer-director (primary)** | Writes detailed screenplays scene by scene, supplies director intent, camera, lighting, sound and `named_anchors` per shot. Windows 11 laptop (RP-LOCAL-A today). |
| **Future collaborator** | Reads, comments, suggests (architecture-ready only). |
| **The engine (system actor)** | Ingests the exported source; returns findings, reports and approvals. |
| **Downstream pipeline stages** | Consume the compiled IR (PRD §10). |

**Key scenarios**
1. *Write a scene* in a clean editor with keyboard-driven element flow, then add direction in a side panel.
2. *Plan shots*: insert shot markers in the script flow, write the storyboard description, pick `named_anchors` for each entity from the location's declared anchors, set camera/lighting/sound.
3. *Check readiness*: see what the pipeline would still need, without leaving the writing flow.
4. *Review and approve* the interpreted structure (round-trip report) and record G1.
5. *Export* an industry screenplay and a full director's book for a human crew.
6. *Find anything*: all scenes where a prop appears, all lines by a character, all scenes with low-angle shots.

---

## 3. Audit of the current implementation

> **Verification caveat.** I have the owner's *Codebase Status* document, not the source tree. The findings below are taken from that document; each must be **confirmed against the code in milestone SM0** before a fix is scheduled.

### 3.1 Current status (as reported)
- **Stack:** React 18.3.1, TypeScript 5.5.4, Vite 5.4.2, Tauri v2 (`@tauri-apps/api` ^2.0.0), `rusqlite` 0.32.
- **Frontend:** single-file prototype (`src/App.tsx`, 92 lines) + `src/style.css`.
- **Backend:** `src-tauri/src/main.rs` creates `scriptit.sqlite3` (`app_metadata`, `profiles`, `projects`) and exposes one command (`database_status`).
- **Persistence disconnect:** the UI does **not** use Tauri/SQLite; all data is in browser `localStorage` (`scriptit.workspace.v2`, migrating from `v1`).
- `node_modules` not installed in the cloned workspace.

### 3.2 Capability inventory — existing vs. gaps

| Area | Existing [EXISTING] | Gap against this SRS |
|---|---|---|
| Accounts | Local profiles (name, email, password ≥ 4 chars), login/signup | Plaintext passwords (BUG-11); to be reconsidered (ADR-S10) |
| Project metadata | Title, author, genre, logline | No format/pipeline settings |
| Screenplay | Scenes → blocks; 6 types (scene heading, action, character, dialogue, parenthetical, transition); free textarea per block; word count | No Fountain model; no dual dialogue, centered, lyrics, page break, notes, sections/synopses, title page; no real pagination; no Enter-to-add; no delete/reorder |
| Story | One prose textarea | — |
| Characters | name, role, traits, goals/fears, backstory/arc, voice/relationships/motifs/notes, archived | Field-mapping bugs (BUG-01/02); no appearance/attire, relationships structure, per-scene beats, stable ID |
| Story bible | category, title, body, tags, related scenes (text) | Related scenes not linked to real scene objects |
| Timeline | order, label, date/time, detail, related scenes (text) | Order bug (BUG-05); not linked |
| Director notes | 7 per-scene text fields: tone, pacing, direction, camera, lighting, music, production — in a right-hand inspector | Hidden on narrow windows (BUG-09); no shots, anchors, blocking, sound beyond "music", intent |
| Settings | Font, size, high-contrast | Page layout, paper size, export profiles |
| Export | `.txt`, print-to-PDF, `.scriptit` project JSON, full backup JSON | No Fountain, real PDF, FDX, breakdowns, dossiers; `.scriptit` not importable (BUG-06) |
| Persistence | `localStorage`; manual **Save changes** | Silent data loss (BUG-03); SQLite unused |
| Search / navigation | Scene selection | No find, no scene outline/jump |

### 3.3 Defect register

| ID | Severity | Defect (as reported) | Required fix | Req. |
|---|---|---|---|---|
| BUG-01 | **High** | Character "Voice, relationships, motifs and notes" box displays a merge of four fields but writes only to `notes`, duplicating the others on every keystroke. | Four separate fields. | SR-CH-02 |
| BUG-02 | **High** | "Goals and fears" and "Backstory / arc" split on the first newline; pressing Enter moves text between fields. | Separate fields. | SR-CH-02 |
| BUG-03 | **High** | Edits live only in memory until **Save changes**; Log out discards without prompting; new project not persisted until saved. | Autosave, no manual save, crash-safe journal. | SR-PRJ-04 |
| BUG-04 | Medium | Settings text claims exports use the last saved version, but exports read in-memory state. | Autosave makes state and disk identical; correct the text. | SR-PRJ-04, SR-IO-05 |
| BUG-05 | Medium | Timeline `order` re-sorts after each keystroke (typing `12` moves the row at `1`). | Commit on blur/Enter; drag reorder. | SR-SB-05 |
| BUG-06 | **High** | `.scriptit` project archive exports but cannot be imported (restore accepts only full store backups). | Import for project archives. | SR-IO-10 |
| BUG-07 | Medium | Block-type selector is `opacity:0` off-canvas until hover. | Visible element-type indicator + keyboard control. | SR-ED-03 |
| BUG-08 | **High** | Enter inserts a newline instead of a new block; no delete or reorder for scenes, blocks, characters, bible entries, timeline events. | Element flow, delete, reorder everywhere. | SR-ED-02, SR-SC-03 |
| BUG-09 | Medium | Director inspector hidden at ≤ 1050 px but the page still points to it. | Responsive drawer. | SR-DR-01 |
| BUG-10 | Low | Clicking an account on Home always opens Login with the first profile. | Pre-select (or remove login, ADR-S10). | SR-PRJ-09 |
| BUG-11 | **High (privacy)** | Passwords stored in plaintext; full backup exports all accounts and passwords. | Remove or hash; backups per project, never credentials. | SR-PRJ-09, SR-IO-11 |
| BUG-12 | Medium | PDF via `window.open` + `window.print()` can be blocked/inconsistent in Tauri WebView2. | Real PDF generation. | SR-IO-04 |

**Additional observations to verify in SM0:** `scene.title` is coupled to the first block's text (a rename or edit of the first block silently changes the scene title); the whole workspace is one JSON blob (poor for autosave, diffing, recovery); no automated tests are mentioned; no undo/redo is mentioned.

---

## 4. Architecture

### 4.1 Context

```
┌──────────────────────────── ScriptIt (Tauri v2 desktop app, Windows 11 baseline) ────────────────────────────┐
│  UI (React + TypeScript)                                                                                      │
│   ├─ Writing view · Direction panel · Shot/Anchor planner · Dossier views · Readiness · Find                  │
│  @scriptit/core (TypeScript library, runs in WebView, no I/O)                                                 │
│   ├─ Working model & schemas · Fountain parse/serialise (lossless) · pagination · query · document generators │
│  Tauri backend (Rust)                                                                                         │
│   ├─ Project-folder I/O (atomic) · journal/autosave · SQLite index (FTS5) · engine sidecar manager            │
└───────────────┬──────────────────────────────────────────────────────────────────────────────────────────────┘
                │ file contract (primary)          │ JSON-RPC over stdio (optional sidecar)
                ▼                                  ▼
   Export bundle (Fountain+blocks, docs)     Engine (Python, Phase 0): ingest · compile · validate · report · approve
                                                         ▼
                                           Screenplay IR · Staging IR · state store (SQLite) · build graph
```

### 4.2 Layers and responsibilities
| Layer | Responsibility | Must not |
|---|---|---|
| **UI** | Editing, navigation, direction, review. | Hold the only copy of data; contain pipeline logic. |
| **@scriptit/core** | Pure, deterministic logic shared by UI, exporters and (later) a headless CLI. | Do I/O or depend on the DOM. |
| **Tauri backend** | Files, journal, index, process management. | Interpret screenplay content. |
| **Engine (sidecar)** | Authoritative parse/compile/validate/approve (Phase 0). | Be required for writing or standalone exports. |

### 4.3 Three artefact tiers (why not "just JSON")
| Tier | Artefact | Role | Authoritative for |
|---|---|---|---|
| **1. Working model** | ScriptIt project folder (canonical JSON, §6) | What the editor reads/writes | The writer's work in progress |
| **2. Pipeline source** | `screenplay.fountain` (Fountain + director blocks) + `scripted.project.yaml` + `sourcemap.json` | The immutable, hashed input to the engine (PRD REQ-CC-08) | What the director *approved to produce* |
| **3. Compiled IR** | Screenplay IR + Staging IR (engine output, PRD §9) | Scene-centric machine-readable data for downstream stages | Production data |

Tier 1 → 2 is a **deterministic export** (ScriptIt). Tier 2 → 3 is the **deterministic compile** (engine). The compiler never reads Tier 1.

### 4.4 Architecture decision records

| ID | Decision | Alternatives considered | Rationale | Status |
|---|---|---|---|---|
| **ADR-S01** | **Keep Tauri v2 + React + TypeScript + Vite** and the existing Rust/SQLite scaffold; refactor the single-file UI into modules. | Rewrite in another stack; Electron; web-only. | The prototype works; Tauri is light on RP-LOCAL-A (4 GB VRAM / 16 GB RAM) and gives native file access; the brief says build on the existing implementation. | Proposed |
| **ADR-S02** | **Project = a folder of canonical JSON files** (one file per scene, character, location, object, plus a manifest), with a **derived SQLite index** (FTS5) rebuilt on demand. Retire `localStorage` as storage. | (a) SQLite as primary store; (b) one big JSON file; (c) text-only `.fountain` as the only file. | Files are diff-able, Git/DVC-friendly, recoverable, hashable per node (PRD D-012, D-027), collaboration-ready, and cannot lock the writer into an opaque DB. One-file-per-entity limits write size for autosave and merge conflicts. SQLite remains the right tool for search and fast lookups, as a *cache*. A single-file `.scriptit` zip remains an *export* format. | Proposed |
| **ADR-S03** | **Model-first editing; Fountain is a deterministic serialisation.** The editor edits the structured working model; the exporter writes Fountain + director blocks; an importer reads them back losslessly. | **Text-first** (edit `.fountain` directly; forms edit blocks as text). | The director data (anchors, relations, camera, lighting) is *structured*; forms with pickers prevent invalid pipeline data (SP-6) and avoid asking a writer to hand-write YAML. Text-first is better for pure screenwriting purists — so the editor accepts Fountain typing shortcuts, and import/export are lossless. | Proposed |
| **ADR-S04** | **Fountain + director blocks is the normative pipeline input; ScriptIt's JSON is not.** | JSON as the pipeline contract. | PRD D-015 (Accepted) and the Phase 0 design depend on **byte-exact source text with source spans** for provenance (REQ-CC-06/08) and hash-checked dialogue. A JSON contract would need different traceability and would change the Phase 0 parser and IR tasks. Keeping Fountain as the contract also keeps the *industry* file and the *pipeline* file the same document. | Proposed (consistent with PRD) |
| **ADR-S05** | **The engine is a sidecar, not a re-implementation.** ScriptIt calls the Python engine through JSON-RPC over stdio (same operations as the engine CLI). | Re-implement parser/compiler in TypeScript/Rust; WebAssembly. | A second compiler would duplicate determinism-critical logic and drift. The editor still needs its own *lenient* Fountain parser (for round-trip editing); the two parsers are bound by a **shared conformance corpus** (Phase 0 golden + negative files) that both must pass. | Proposed |
| **ADR-S06** | **Pagination and PDF generation in `@scriptit/core`** (one layout engine for preview, PDF and page counts); PDF drawn with a library such as `pdf-lib` and an embedded open-licence monospace screenplay font (e.g. Courier Prime, SIL OFL). | `window.print()`; HTML→PDF via WebView; Rust PDF crate. | One layout algorithm gives a faithful preview, deterministic page breaks, and a real page count (feeds the page≈minute *planning* heuristic). Removes the WebView print dependency (BUG-12). | Proposed |
| **ADR-S07** | **IDs:** every entity has an internal immutable `uid` (ULID) and, where the pipeline needs it, a **human-readable pipeline ID** (`SC001`, `LOC_CLASSROOM`, `CHR_ARJUN`, `OBJ_LAMP_01`, `SHOT_001`) that is **written explicitly into the source** and frozen once exported. Reordering never renumbers; display scene numbers are separate. | Compiler-assigned IDs; numbering by position. | Matches Phase 0 TD-10 and R-7 (director-authored IDs; compiler assigns only structural IDs it then freezes in the ledger). | Provisional (pending R-7) |
| **ADR-S08** | **Everything the engine returns is mapped back to the writer's UI via a `sourcemap.json`** generated at export (element `uid` ↔ byte range in `screenplay.fountain`). | Show raw engine messages with line numbers. | Findings like `E-ANC-001` must jump to the exact field in the form the writer is using. | Proposed |
| **ADR-S09** | **Exports are canonical:** UTF-8 (no BOM), LF newlines, sorted/fixed key order, no timestamps in content files (timestamps only in `manifest.json`). | OS-default newlines. | Level A determinism; avoids Windows CRLF drift when files meet Git or the Linux-based remote environments of PRD §7.8. | Proposed |
| **ADR-S10** | **Remove login/signup**; keep a lightweight *author profile* (name, email, default credit). Optional app-lock, if wanted, uses a salted slow hash (Argon2id), never plaintext, and is documented honestly as *not* encryption. | Keep accounts with hashed passwords. | Local files protect nothing a password could; accounts add friction, a bug class (BUG-10/11) and a privacy risk. Pipeline provenance only needs an author name. **Owner decision (OD-1).** | Provisional |
| **ADR-S11** | **Extensibility through out-of-process plugins** (JSON over stdin/stdout, manifest-declared) for importers, exporters and document templates; document templates are data (text templates), not code. | In-process JS plugins; no plugins. | Safe in a desktop app; language-agnostic; deterministic when templates are pure data. UI-panel plugins are deferred (Future). | Proposed |
| **ADR-S12** | **Collaboration-ready, not collaborative:** stable UIDs, per-element revision metadata, append-only operation log, canonical diff-friendly files, comment/suggestion schema reserved. No network features in v1. | Build real-time sync now. | Keeps the core small (SP-7) while avoiding a rewrite later; Git can already provide asynchronous collaboration on a folder project. | Proposed |
| **ADR-S13** | **Two lint tiers:** a fast local *advisory* lint in `@scriptit/core` (e.g. undeclared anchor, missing speaker) and the **authoritative** engine validation. Messages share the engine's error codes. | Only engine validation; only local lint. | Writers get instant feedback offline (standalone mode) while the pipeline keeps one source of truth. | Proposed |

---

## 5. Functional requirements

### 5.1 Project and workspace (`PRJ`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-PRJ-01 | A project is a **folder**; the app creates, opens, renames, duplicates and archives projects; recent projects list. | M | NEW (replaces localStorage workspace) |
| SR-PRJ-02 | Project metadata: title, author credit, genre, logline, plus title-page fields (draft, date, contact, copyright) and default paper size. | M | EXISTING (title/author/genre/logline) + NEW |
| SR-PRJ-03 | Project settings: screenplay font/size, high-contrast, page layout (Letter/A4), export defaults, **reference frame default** for spatial relations (required by pipeline). | M | EXISTING (font/size/contrast) + NEW |
| SR-PRJ-04 | **Autosave** every change (debounced) with an atomic-write journal; no manual **Save**; crash recovery restores the last consistent state; a subtle "saved" indicator replaces the dirty flag. | M | FIX (BUG-03/04) |
| SR-PRJ-05 | **Undo/redo** across editing sessions within a scene and for structural operations (move/delete scene, shot, character). | M | NEW |
| SR-PRJ-06 | **Named snapshots** (versions) with notes; compare any snapshot to current (scene-level diff). | S | NEW (supports PRD D-029) |
| SR-PRJ-07 | **Legacy import:** read `scriptit.workspace.v1/v2` full backups and `.scriptit` archives into project folders, without data loss. | M | NEW |
| SR-PRJ-08 | Project integrity check (broken references, orphan files) with repair suggestions. | S | NEW |
| SR-PRJ-09 | Author profile only (see ADR-S10); no plaintext credentials anywhere. | M | FIX (BUG-10/11) |

### 5.2 Screenplay editor (`ED`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-ED-01 | Supports the full Fountain element set (Appendix A): scene heading, action, character (+ extensions V.O./O.S./CONT'D), dialogue, parenthetical, dual dialogue, transition, centered, lyrics, page break, section, synopsis, notes, boneyard, scene numbers, emphasis (bold/italic/underline), title page. | M | EXISTING (6 types) + NEW |
| SR-ED-02 | **Element flow:** Enter creates the next logical element (character→dialogue→action…); Tab/Shift+Tab change element type; Shift+Enter inserts a line break inside an element; Backspace on an empty element removes it. | M | FIX (BUG-08) |
| SR-ED-03 | The **current element type is always visible** (margin label) and changeable by keyboard or menu; typing Fountain syntax (`INT.`, all-caps cue, `>` transition, `!` forced action, etc.) auto-detects type. | M | FIX (BUG-07) |
| SR-ED-04 | Real screenplay layout in the editor: indents and widths per Appendix A; **page breaks shown**; live page count; page ≈ minute shown as a *planning estimate* only (PRD §8.5). | M | NEW |
| SR-ED-05 | **Autocomplete** for character cues, locations (in scene headings), time-of-day, transitions, and extensions, sourced from the project's entities; creating a new character/location from the editor is one keystroke. | M | NEW |
| SR-ED-06 | **Scene heading is structured:** INT./EXT. (and I/E), a **linked location**, time of day; displayed in standard text. Free-text headings stay allowed; unlinked locations get a soft indicator. | M | NEW (replaces `scene.title` coupling) |
| SR-ED-07 | Insert, delete, move (drag) and duplicate any element or scene; multi-select; cut/copy/paste preserving element types; paste of plain Fountain text is parsed into elements. | M | FIX (BUG-08) |
| SR-ED-08 | **Shot markers** can be inserted in the flow (`/shot` or toolbar); elements after a marker belong to that shot until the next marker or scene heading (matches Phase 0 binding rule). Elements before the first marker are shown as *unassigned*. | M | NEW |
| SR-ED-09 | Spell check (system), find/replace in the script, smart punctuation toggle, emphasis shortcuts. | S | NEW |
| SR-ED-10 | Notes (`[[…]]`) and synopses are first-class, can be hidden in a clean reading view and are excluded from industry exports by default. | S | NEW |
| SR-ED-11 | Focus mode (distraction-free) and split view (script + direction panel). | C | NEW |
| SR-ED-12 | Dual dialogue and parenthetical/extension handling follow standard behaviour (including (MORE)/(CONT'D) at page breaks in layout and PDF). | S | NEW |

### 5.3 Scenes and navigation (`SC`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-SC-01 | **Scene is the organising unit.** Each scene has an ID, heading, order, synopsis, status (draft / ready / locked), tags, and owns its elements, shots, director data and continuity. | M | EXISTING (scenes) + NEW |
| SR-SC-02 | **Navigator** (left): outline of acts/sections/scenes with status, characters, page count; click to jump; collapsible. | M | NEW |
| SR-SC-03 | Create, rename, delete (with undo), duplicate, **reorder** scenes. Reordering changes display scene numbers only; pipeline IDs are never renumbered (ADR-S07). | M | FIX (BUG-08) |
| SR-SC-04 | Optional **scene numbering** with locking (locked numbers get A/B insertions). | S | NEW |
| SR-SC-05 | Optional **index-card view** of scenes (synopsis, status, characters, intent) with drag reorder. | C | NEW |
| SR-SC-06 | Scene summary shows *derived* data: characters present, props, location, estimated page length, shot count — never hand-entered duplicates. | M | NEW |

### 5.4 Characters (`CH`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-CH-01 | Character profile with a stable ID (`CHR_…`), name, cue names/aliases, role, one-line description. | M | EXISTING + NEW |
| SR-CH-02 | **Separate fields** for: traits, goals, fears, backstory, arc, voice/speech, relationships, motifs, notes. (No field shares storage with another.) | M | FIX (BUG-01/02) |
| SR-CH-03 | **Appearance (P):** summary, body type, face, hair/facial hair, distinguishing features. **Attire variants (P):** named variants (`ATT_…`) with description and the scenes they apply to; default attire. | M | NEW |
| SR-CH-04 | **Voice identity:** speaking style, accent notes, vocal quality, language (English fixed in V1), per-character delivery notes (P as `voice_note`; the rest I). | S | NEW |
| SR-CH-05 | **Structured relationships:** other character, nature, notes, evolution by scene; viewable as a table (a visual graph is Could). | S | NEW |
| SR-CH-06 | **Character beats:** per scene, per character: what they want, what happens to them, what changes (one line each), entered in the scene's Direction panel and aggregated into the profile as an **arc timeline**. | M | NEW |
| SR-CH-07 | Derived facts per character: first/last appearance, scene count, dialogue line/word counts, locations, props handled. | S | NEW |
| SR-CH-08 | Archive (hide) instead of delete when referenced; delete only when unreferenced. | M | EXISTING (archive) |

### 5.5 Locations, anchors, props (`LP`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-LP-01 | **Locations** (`LOC_…`): name, INT/EXT, description (P), lighting character, ambient sound, notes, reference links/images (local files). | M | NEW |
| SR-LP-02 | **Anchor declarations (P):** each location lists named anchors (`[a-z][a-z0-9_]*`, unique per location) with a plain-language description and optional exclusivity. Anchors can be added from the shot planner without leaving the shot. | M | NEW (implements Phase 0 §5.1 / Q-05) |
| SR-LP-03 | **Objects/props** (`OBJ_…`): name, description (P), owning location, who handles it, significance (hero prop / background), per-scene state notes. | M | NEW |
| SR-LP-04 | Foreground/background/furniture categorisation of objects for the environment stage. | S | NEW |
| SR-LP-05 | Used-in cross-references (scenes, shots) for every location, object and anchor; unused-anchor and unused-prop indicators. | S | NEW |

### 5.6 Director layer (`DR`) — the heart of the director-first workflow
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-DR-01 | **Direction panel** per scene, as a right-hand drawer that is *always reachable* (docked ≥ 1050 px; slide-over below). | M | FIX (BUG-09) |
| SR-DR-02 | **Existing scene notes retained:** tone, pacing, direction, camera, lighting, music, production (I). | M | EXISTING |
| SR-DR-03 | **Creative intent (I):** scene purpose, what changes (value shift), intended audience feeling, subtext, motifs in play, "must keep" constraints. | M | NEW |
| SR-DR-04 | **Shot list per scene:** shot ID (`SHOT_001…`, frozen), storyboard description (P), location, camera, `named_anchors` placements, relations, blocking, lighting, sound, duration, transition-out, intent note, status. Shots are inserted from the script flow (SR-ED-08) or the panel; reorderable. | M | NEW |
| SR-DR-05 | **`named_anchors` picker (P):** for each entity in the shot (characters, objects) choose an anchor from the shot location's declared anchors; the UI can only offer declared anchors, preventing `E-ANC-001`. Placement inheritance from the previous shot (Phase 0 R-6) is **shown** and can be overridden. | M | NEW |
| SR-DR-06 | **Spatial relations (P):** subject–relation–object with relation from the controlled list (behind, in front of, left of, right of, between, facing, near, on, attached to) and a **mandatory reference frame** (camera / scene / character). | M | NEW |
| SR-DR-07 | **Camera (P):** size, angle, movement (controlled lists from Phase 0 §5.1), lens (mm), plus free-text position, orientation and framing/composition notes. Absent required values are shown as *unresolved*, never defaulted. | M | NEW |
| SR-DR-08 | **Blocking (P, Provisional):** an ordered list of movements within the shot (entity, from-anchor → to-anchor, action description, timing note) — see Appendix C. | S | NEW |
| SR-DR-09 | **Lighting (P/I):** mood and light-source notes per shot and per scene. **Sound (I, P for dialogue only):** ambience, effects, music cues with intent (in/out points by element). | M | EXISTING (lighting, music as scene notes) + NEW |
| SR-DR-10 | **Composition notes (I):** foreground/midground/background intent, depth cues, eyelines, screen direction — supports the PRD's *cinematic environmental depth* goal (D-007). | S | NEW |
| SR-DR-11 | **Production notes (I):** per scene and per shot (stunts, effects, constraints, references). | M | EXISTING (production) |
| SR-DR-12 | **Decision log (I):** any director field can carry a short *why* note; the project keeps an append-only **Creative Intent Ledger** (what was decided, when, why) feeding §8's dossier. | S | NEW |
| SR-DR-13 | **Pipeline readiness indicator** per scene/shot (§5.11) — opt-in, never blocks writing. | S | NEW |
| SR-DR-14 | No director field is auto-filled; "suggestions" are not generated (SP-2). An optional, off-by-default assistant for drafting blocks from prose is a **Future** item, outputs labelled `PROPOSAL` (PRD §6.1). | M | NEW (constraint) |

### 5.7 Story bible and timeline (`SB`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-SB-01 | **Story** prose document retained, supports sections and linked scene references. | M | EXISTING |
| SR-SB-02 | **Story bible** entries: category (Plot, World, Theme, Symbolism, Research, General + user categories), title, body, tags, **linked** scenes/characters/locations (real references, not free text). | M | EXISTING + FIX |
| SR-SB-03 | **Timeline events** with order, label, story date/time, detail, **linked** scenes. | M | EXISTING + FIX |
| SR-SB-04 | Timeline view shows story chronology vs. screenplay order and flags inconsistencies (e.g. scene order contradicts dated events) — advisory only. | C | NEW |
| SR-SB-05 | Reorder by drag; numeric ordering commits on blur/Enter only. | M | FIX (BUG-05) |
| SR-SB-06 | Delete/reorder available for every list (bible, timeline, characters). | M | FIX (BUG-08) |

### 5.8 Continuity (`CT`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-CT-01 | **Continuity records** keyed by entity and scene: costume/attire, injuries/makeup, prop possession/position, time of day, weather, damage/state of set. Entered where the change happens; carried forward by default and shown as *derived* in later scenes. | M | NEW |
| SR-CT-02 | **Continuity board:** per character/prop, a scene-by-scene state strip; breaks (state changes without a recorded cause) are flagged as *advisory*. | S | NEW |
| SR-CT-03 | Location continuity: set dressing changes per scene. | S | NEW |
| SR-CT-04 | Continuity data exports to the *Continuity Bible* (§8) and informs pipeline attire/prop requirements (attire selection is P; the rest I). | M | NEW |

### 5.9 Search and query (`QS`) — see §11
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-QS-01 | Global **Find** (Ctrl+F in editor, Ctrl+Shift+F project-wide) over script text, notes and fields. | M | NEW |
| SR-QS-02 | **Field-qualified query syntax** (§11) over scenes, characters, dialogue, actions, locations, props, camera, lighting, sound, tags, status, readiness. | S | NEW |
| SR-QS-03 | Results list with context, jump-to, and **saved queries**. | S | NEW |
| SR-QS-04 | Same query engine exposed via a headless command (`scriptit query … --json`) for the pipeline/agent. | C | NEW |

### 5.10 Revisions and collaboration-readiness (`RV`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-RV-01 | Every entity/element has `uid`, `rev`, `updated_at`, `updated_by`; an append-only **operation log** records edits. | M | NEW (architecture) |
| SR-RV-02 | Comments/annotations attached to any element or field (stored, hidden by default). | C | NEW |
| SR-RV-03 | Revision marking (draft colours, changed-line marks) in the editor and PDF. | C | NEW |
| SR-RV-04 | Project folder remains valid under Git (canonical, diff-friendly files; documented merge guidance). | S | NEW |
| SR-RV-05 | Scene-level lock to prevent accidental editing of approved material. | S | NEW |

### 5.11 Pipeline link (`PL`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-PL-01 | **Export Pipeline Source** produces `screenplay.fountain` (with director blocks), `scripted.project.yaml`, `sourcemap.json`, `manifest.json` (hashes) — deterministic (ADR-S09). | M | NEW |
| SR-PL-02 | **Readiness panel** (opt-in): runs engine ingest/compile/validate and lists findings grouped by severity with code, message, and a **jump-to-field** link via `sourcemap.json`. | M | NEW |
| SR-PL-03 | **Local advisory lint** works without the engine and uses the same error codes where applicable (ADR-S13). | S | NEW |
| SR-PL-04 | **Round-trip report viewer** embedded: the director reads who-stands-where / camera / dialogue / action per shot (generated by the engine from the Staging IR) and can jump back to the field. | M | NEW |
| SR-PL-05 | **G1 approval** recorded from ScriptIt on the Staging IR hash; later edits visibly void it (shown as *stale*, not silently). | M | NEW |
| SR-PL-06 | **Strict mode / defaults table** editor (`scripted.project.yaml`); `DEFAULT`s are always visible where applied. | M | NEW |
| SR-PL-07 | Asset requirement list view (what characters, attires, environments, props, voices the production will need). | S | NEW |
| SR-PL-08 | Engine absence is non-fatal: all panels explain "engine not installed" and every standalone feature still works. | M | NEW |

### 5.12 Import and export (`IO`) — detail in §8
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-IO-01 | **Fountain export, industry profile:** clean `.fountain` with title page; director data omitted (or as `[[note]]`s by option). | M | NEW |
| SR-IO-02 | **Fountain export, pipeline profile:** Fountain + director blocks (SR-PL-01). | M | NEW |
| SR-IO-03 | **Fountain import** (with or without blocks), lossless for the supported subset; unrecognised constructs preserved as opaque elements and reported. | M | NEW |
| SR-IO-04 | **Standards-conforming PDF** (title page, scene numbers optional, page numbers, (MORE)/(CONT'D), A4/Letter, watermark option) generated without `window.print()`. | M | FIX (BUG-12) |
| SR-IO-05 | Exports always reflect the current autosaved project state; a manifest records source hash and settings. | M | FIX (BUG-04) |
| SR-IO-06 | **Final Draft `.fdx` export** (XML); import is a Could. | S | NEW |
| SR-IO-07 | Plain text export (`.txt`) retained, with improved formatting. | S | EXISTING |
| SR-IO-08 | Dossier/breakdown documents (§8.3) in PDF, Markdown/HTML and CSV where tabular. | M | NEW |
| SR-IO-09 | **Project archive** (`.scriptit`, a zip of the project folder) export **and import**. | M | FIX (BUG-06) |
| SR-IO-10 | Backups are per project; **credentials never included**. | M | FIX (BUG-11) |
| SR-IO-11 | Export profiles saved per project (what to include, paper size, numbering, watermark). | S | NEW |

### 5.13 Settings and accessibility (`ST`)
| ID | Requirement | Pri | Status |
|---|---|---|---|
| SR-ST-01 | Screenplay font (Courier Prime default plus existing choices), size 14–23 px, high-contrast. | M | EXISTING |
| SR-ST-02 | Keyboard-complete operation, screen-reader labels on all controls, visible focus, scalable text, reduced-motion respect. | M | NEW |
| SR-ST-03 | Light/dark theme. | C | NEW |

---

## 6. Scene-centric data model (working model, Tier 1)

### 6.1 Entity overview

```
Project ─┬─ Scene ─┬─ Element[]            (screenplay text, in order; includes shot markers)
         │         ├─ Shot[]               (director plan: camera, placements, relations, blocking…)
         │         ├─ DirectorNotes        (tone, pacing, direction, camera, lighting, music, production)
         │         ├─ Intent               (purpose, value shift, audience feeling, subtext, must-keep)
         │         ├─ CharacterBeat[]      (per character in scene)
         │         └─ ContinuityState[]    (entity states entering/leaving)
         ├─ Character ─┬─ Attire[] · Relationship[] · (derived arc, appearances)
         ├─ Location ──┴─ Anchor[]
         ├─ Object (prop/furniture)
         ├─ BibleEntry · TimelineEvent · Decision (ledger)
         └─ ProjectConfig (pipeline defaults, strict mode, reference frame, paper size)
```

### 6.2 Fields
(P) = consumed by pipeline · (I) = informational · **bold** = required *for the pipeline*, never for writing.

| Entity | Fields |
|---|---|
| **Project** | `uid`, title, author, genre, logline, title-page fields, `config` {paper, reference_frame (P), strict_mode (P), defaults (P)} |
| **Scene** | `uid`, **`pipeline_id`** (SC###, frozen, P), `number_display`, heading {int_ext, `location_ref`, time_of_day, raw}, order, synopsis, status, tags, `elements[]`, `shots[]`, `director_notes` (I), `intent` (I), `beats[]` (I), `continuity[]` (I), derived {characters, props, pages, duration_estimate} |
| **Element** | `uid`, type, text (verbatim, P), `speaker_ref` (resolved from cue), extension, delivery text (P, from parenthetical), dual-dialogue group id, shot assignment (derived from marker position), emphasis spans |
| **Shot** | `uid`, **`pipeline_id`** (SHOT_###, frozen), **`storyboard`** (P), `location_ref`, **`camera`** {size, angle, movement, lens_mm, position_note, orientation_note, framing_note}, **`named_anchors`** {entity→anchor} (P), `relations[]` {subject, relation, object, frame} (P), `blocking[]` (P, Provisional), `lighting`, `sound` {ambience, sfx, music_cue}, `composition_note` (I), `duration_ms` (P, optional), `transition_out` (P), `intent_note` (I), `status` |
| **Character** | `uid`, **`pipeline_id`** (CHR_…), name, cue_names, role, summary, traits, goals, fears, backstory, arc, voice {style, notes, `voice_note` (P)}, appearance (P) {summary, body, face, hair, features}, `attires[]` (P), relationships[], motifs, notes, archived, derived {appearances, line counts} |
| **Attire** | `uid`, `pipeline_id` (ATT_…, P), character_ref, description (P), scenes[] |
| **Location** | `uid`, **`pipeline_id`** (LOC_…), name, int_ext, **description** (P), **`anchors[]`** {name, description, exclusive}, lighting_character, ambient_sound, notes, references[] |
| **Object** | `uid`, `pipeline_id` (OBJ_…), name, description (P), location_ref, handled_by[], category (furniture / prop / set dressing), significance, state_notes |
| **BibleEntry** | `uid`, category, title, body, tags, links[] (scene/character/location refs) |
| **TimelineEvent** | `uid`, order, label, story_time, detail, scene_refs[] |
| **ContinuityState** | entity_ref, scene_ref, kind (attire, injury, prop, time, weather, set), state, cause_note, flags |
| **Decision** | `uid`, target_ref, what, why, at, by |
| **Provenance (on every pipeline field)** | `prov` is implicit at export: anything the writer entered = `DIRECTOR`; inheritance and numbering rules are applied by the engine (`DERIVED`), never by ScriptIt |

### 6.3 Mapping existing fields → new model
| Existing field | New location | Notes |
|---|---|---|
| `scene.title` | derived from `heading` | Decoupled from first block (observation §3.3) |
| `scene.blocks[]` (type, text) | `Scene.elements[]` | Types map 1:1; new types added |
| `scene.notes.{tone,pacing,direction,camera,lighting,music,production}` | `Scene.director_notes` (I) | Kept as-is; `camera`/`lighting` gain structured per-shot counterparts |
| `character.{name,role,traits}` | same | |
| `goals`, `fears` (split on first line) | separate `goals`, `fears` | One-time migration splits the stored text with a review report, never silently |
| `backstory`, `arc` (split) | separate | as above |
| `speech`, `relationships`, `motifs`, `notes` (merged display) | separate `voice.style`, `relationships[]`, `motifs`, `notes` | Migration inspects each; where `notes` contains duplicated text from the BUG-01 behaviour, the report lists candidate duplicates for the owner |
| `character.archived` | `archived` | |
| `story` | `Story` document | |
| `bible.{category,title,body,tags,related}` | `BibleEntry` | `related` free text → links where it matches a scene; unmatched text kept verbatim |
| `timeline.{order,label,date,detail,related}` | `TimelineEvent` | as above |
| `profiles` (name, email, password) | author profile only | Passwords discarded on migration (ADR-S10) |

### 6.4 Relationship to the Phase 0 director-block syntax
| ScriptIt entity | Phase 0 block / output |
|---|---|
| Character (+ appearance, voice_note, default attire) | `@character` |
| Attire | `@attire` |
| Location + anchors | `@location` (with `anchors:`) |
| Object | `@object` |
| Shot (storyboard, named_anchors, relations, camera, duration, lighting, transition) | `@shot` |
| Director notes, intent, composition, production, sound (non-executable) | `@note` and/or companion dossier files (I) |
| Screenplay elements | Fountain body; dialogue/action text carried verbatim |

Appendix D shows a complete example from model to Fountain.

---

## 7. Input specification

### 7.1 Screenplay elements
| Element | How entered | Rules |
|---|---|---|
| Scene heading | Typing `INT.`/`EXT.`/`I/E`, or structured pickers | Linked location optional but recommended; time of day |
| Action | Default; `!` forces | Blank-line behaviour per Fountain |
| Character cue | ALL CAPS or `@` forced; autocomplete | Extensions `(V.O.)`, `(O.S.)`, `(CONT'D)` |
| Dialogue / Parenthetical | After a cue | Stored verbatim; parenthetical becomes `delivery` text for the pipeline (no interpretation) |
| Dual dialogue | `^` on the second cue | Group id |
| Transition | `>` or `…TO:` | |
| Centered, Lyrics, Page break, Section, Synopsis, Notes, Boneyard, Scene number | Fountain syntax / menu | |
| **Shot marker** | `/shot` | ScriptIt-specific; exported as an `@shot` block |

### 7.2 Entity fields
All fields in §6.2. Validation levels: **Writer** (what ScriptIt itself enforces: unique IDs, valid references, controlled lists, no duplicate anchors, name format) and **Pipeline** (what the engine enforces in addition; shown on demand in the Readiness panel — missing items are *information*, not errors, during writing).

### 7.3 Controlled vocabularies (from Phase 0 §5.1; extending requires a PRD change request)
- `camera.size`: establishing · wide · medium · close_up · extreme_close_up · over_the_shoulder
- `camera.angle`: eye_level · high · low · top_down · other(+note)
- `camera.movement`: static · pan · tilt · dolly · tracking · crane · orbit · handheld · zoom · other(+note)
- `transition_out`: cut · dissolve · fade_in · fade_out · wipe · push · slide · zoom · match_cut · other
- `relation`: behind · in_front_of · left_of · right_of · between · facing · near · on · attached_to
- `frame`: camera · scene · character:`<ID>`
- Free-text companions are always available (e.g. `framing_note`) and are carried verbatim as informational.

### 7.4 Identifier rules
Upper-snake with type prefix (`SC001`, `SHOT_001`, `CHR_ARJUN`, `LOC_CLASSROOM`, `OBJ_LAMP_01`, `ATT_ARJUN_CASUAL`); anchors lower-snake; unique; never reused; never renumbered on reorder; suggested automatically from names, always editable **before first export**, frozen after (retired IDs remain reserved).

---

## 8. Output specification

### 8.1 Output matrix
| Output | Format(s) | Audience | Source | Notes |
|---|---|---|---|---|
| **Screenplay (industry)** | `.fountain`, `.pdf`, `.fdx`, `.txt` | Readers, producers, other tools | Elements + title page | No director data by default |
| **Pipeline source** | `.fountain` + blocks, `scripted.project.yaml`, `sourcemap.json`, `manifest.json` | The engine | Whole model | Tier 2; hashed on ingest |
| **Scene breakdown** | PDF / Markdown / CSV | Director, AD, production | Scenes, characters, props, locations | One row per scene |
| **Character dossier** | PDF / Markdown | Director, actors | Characters, beats, relationships, attire | One chapter per character |
| **Director's book** | PDF / Markdown | Director | Scene notes, intent, composition | Scene-by-scene |
| **Shot list & camera guide** | PDF / CSV / Markdown | Director, DP | Shots, camera, placements, blocking | Table + per-shot cards |
| **Continuity bible** | PDF / Markdown / CSV | Script supervisor | Continuity records | Per entity strips |
| **Locations & props** | PDF / CSV | Production design | Locations, anchors, objects | |
| **Story bible & timeline** | PDF / Markdown | Writer, director | Bible, timeline | |
| **Creative intent ledger** | Markdown / PDF | Director | Decisions, intent | What was decided and why |
| **Project archive** | `.scriptit` (zip) | Backup/transfer | Project folder | Importable |
| **Compiled IR (not produced by ScriptIt)** | JSON | Pipeline stages | Engine | Screenplay IR, Staging IR |

### 8.2 Export bundle layout
```
<project>/exports/<export-id>/
  industry/     <title>.fountain  <title>.pdf  <title>.fdx  <title>.txt
  pipeline/     screenplay.fountain  scripted.project.yaml  sourcemap.json
  documents/    01_scene_breakdown.{pdf,md,csv}
                02_character_dossier.{pdf,md}
                03_directors_book.{pdf,md}
                04_shot_list_camera_guide.{pdf,md,csv}
                05_continuity_bible.{pdf,md,csv}
                06_locations_and_props.{pdf,csv}
                07_story_bible_and_timeline.{pdf,md}
                08_creative_intent_ledger.{pdf,md}
  manifest.json  (source hashes, ScriptIt version, settings, timestamps — the only place timestamps appear)
```

### 8.3 Document contents (standalone deliverables)
| Document | Contents |
|---|---|
| **Scene breakdown** | Scene number/ID, heading, location, time of day, page length (eighths), characters (speaking/non-speaking), props, attire used, sound/music, special notes, status. |
| **Character dossier** | Identity, appearance, attire by scene, voice, goals/fears/backstory/arc, relationships, **per-scene beats**, first/last appearance, dialogue stats. |
| **Director's book** | Per scene: synopsis, intent (purpose, value shift, audience feeling, subtext), tone, pacing, direction, performance notes, composition, lighting, sound/music, production notes, decisions with reasons. |
| **Shot list & camera guide** | Per shot: ID, scene, location, storyboard description, camera size/angle/movement/lens, positions/orientation/framing notes, **who stands where (anchor + description)**, relations, blocking, lighting, duration, transition, the dialogue and action covered. Plus camera-movement summary by scene. |
| **Continuity bible** | Per character/prop/set: state by scene, cause of change, flagged breaks. |
| **Locations & props** | Each location with description, anchors (with descriptions), lighting/sound character; each prop with owner, scenes, state notes. |
| **Creative intent ledger** | Chronological decisions with rationale, linked to scene/shot/character, so no direction is lost. |

### 8.4 Determinism and fidelity rules
- Same project state + same ScriptIt version + same settings → byte-identical content files (ADR-S09).
- Dialogue and action text is exported exactly as entered (hash-checked on import round-trip).
- Every pipeline field exported is traceable to its element through `sourcemap.json`.
- Industry exports never leak director blocks unless the writer chooses to include them as notes.

### 8.5 Screenplay page layout defaults
Defaults for the layout engine and PDF (configurable; to be validated against reference scripts in SM3). *These are conventional values I am proposing, not a verified standard.* Page: US Letter or **A4** (setting); monospace screenplay font 12 pt (10 characters per inch, 6 lines per inch); top/bottom margins ≈ 1 in; left margin ≈ 1.5 in, right ≈ 1 in; action and scene headings at the left margin; dialogue block ≈ 3.5 in wide, indented ≈ 1 in from the left margin; parentheticals indented a little further; character cues indented further again; transitions right-aligned; page numbers top right from page 2; ≈ 55 lines per page; widow/orphan control; (MORE) and (CONT'D) when dialogue splits across pages.

---

## 9. Output architecture recommendation

### 9.1 Recommendation
Use a **three-tier hybrid**, with **one** authoritative pipeline input:

1. **Author in the structured working model** (Tier 1, JSON files) — best for editing, forms, validation, search, collaboration.
2. **Hand the pipeline a Fountain + director-blocks source** (Tier 2) — a single, byte-exact, human-readable document that the writer can read, the engine can hash, and any Fountain app can open.
3. **Let the engine produce the scene-centric JSON** (Tier 3: Screenplay IR + Staging IR) — authoritative machine-readable data for later stages, with provenance and source spans back into Tier 2.
4. **Generate human documents** (PDF/Markdown/CSV) from Tier 1 for the standalone deliverables.

### 9.2 Why not the alternatives
| Option | Verdict | Reason |
|---|---|---|
| JSON as the *only* output | Rejected as the pipeline contract | Loses industry interoperability; changes Phase 0's span-based provenance and hash-checked dialogue; the same JSON would still need a human-readable form for the director to approve. |
| Fountain only | Rejected | Cannot hold story bible, continuity, intent and dossier data without overloading screenplay syntax. |
| PDF as an interchange | Rejected | Presentation, not data. |
| Separate documents only | Rejected | Not machine-readable; no determinism guarantees. |
| **Hybrid (recommended)** | **Adopted** | Each artefact does the one job it is best at, with a deterministic path between tiers. |

### 9.3 How ScriptIt data feeds later phases
| ScriptIt data | Consumed by | PRD stage / phase |
|---|---|---|
| Screenplay text, speakers, delivery | Staging IR → Dialogue & voice; animation (lip-sync, expressions) | S1, S6, S7 (Phases 1–2) |
| Characters, appearance, attire, `voice_note` | Character library, voice assignment | S2, S6 (Phase 2) |
| Locations, anchors, objects | Environment build; **anchor binding to transforms** | S3 (Phase 1) |
| `named_anchors`, relations, blocking | Storyboard placement; animation targets and motion selection | S5 (Phase 1), S4/S7 (Phase 3) |
| Camera per shot | Camera shot-preset library; framing checks | S5, S7 (Phase 1) |
| Lighting notes, composition, mood | Look-dev presets; lighting setup | S3/S5/S8 (Phase 1, 4) |
| Sound/music notes | Sound design and mix | S9 (Phase 4) |
| Duration, transitions | Edit timeline (OTIO) | S9 (Phase 4) |
| Intent, continuity, story bible, timeline (I) | Packaged with the project for human review, QA checklists and later agent assistance; **never interpreted in compile** | All |
| Source hash, sourcemap | Build graph, approvals, review jumps | All (Phase 0 onward) |

---

## 10. Integration and extensibility

### 10.1 Interfaces
| Interface | Direction | Purpose | Status |
|---|---|---|---|
| **File contract** (Tier 2 bundle) | ScriptIt → engine | The primary, always-available integration | Required |
| **Engine JSON-RPC (stdio)** | ScriptIt ↔ engine | `engine.version`, `ingest`, `compile`, `validate`, `report`, `approve`, `graph.status`, `licence.check`; same operations and exit semantics as the engine CLI | Required for pipeline mode |
| **Engine CLI** | User/agent ↔ engine | Phase 0 deliverable (`scripted …`) | Phase 0 |
| **Headless ScriptIt commands** | Agent/CI ↔ ScriptIt core | `export`, `lint`, `query`, `import` without the UI | Could (SM5) |
| **Plugin protocol** | ScriptIt ↔ plugin process | Importers, exporters, document templates | Should (SM5) |
| **Local HTTP API** | external tools ↔ ScriptIt | Loopback only, off by default | Future |

### 10.2 Versioning and compatibility
- Working-model schema version (`scriptit.project/N`) with migrations; export manifests carry ScriptIt, schema and block-syntax versions.
- Block syntax version is declared in the exported file header; the engine rejects unknown versions rather than guessing.
- Engine and ScriptIt negotiate a protocol version at startup; mismatch → readiness panel explains and standalone features continue.

### 10.3 Plugin model (ADR-S11)
A plugin is a folder with `plugin.json` (name, version, kind, entry executable, schema version, declared inputs/outputs). Kinds in v1: **importer** (file → model patch, reviewed before applying), **exporter** (model → files), **document template** (pure text templates over a documented, versioned data context). Plugins run out of process with no network by default and cannot write outside an output folder.

### 10.4 Collaboration-ready design (ADR-S12)
Stable UIDs · per-element revision metadata · append-only operation log · canonical diff-friendly storage · comment/suggestion schema reserved · scene-level locks. Merge strategy for v1: Git on the project folder; the app flags conflicting files and offers a read-only compare — it does not attempt automatic merges of screenplay text.

### 10.5 Security and privacy
No telemetry; no network access in the application by default; no credentials stored; project data stays on disk; the sidecar runs with the user's permissions and no network access; exports contain only what the profile includes.

---

## 11. Syntax-based search and query

### 11.1 Evaluation
**Is it valuable?** Yes, if kept small. A writer-director needs to answer questions the outline cannot: *Where does the lamp appear? Every line Ravi says in the classroom? Which shots are low-angle? Which scenes still lack camera data?* These matter for continuity, revision and director prep, and the same engine lets the pipeline agent retrieve scenes precisely instead of re-reading everything. **Risk:** a full query language would complicate a writing tool (SP-7). **Therefore:** a single search box with a *tiny*, forgiving grammar; no visual query builder; no regex in v1.

### 11.2 Grammar (proposed)
```
query   := term { [AND | OR] term }          # implicit AND; parentheses allowed
term    := [ "-" | NOT ] ( field ":" value | text )
value   := word | "quoted phrase" | word* (prefix)
field   := scene | char | dialogue | action | loc | prop | anchor | shot
         | camera | angle | move | light | sound | note | intent | tag
         | status | attire | ready
```
Examples: `char:ARJUN loc:CLASSROOM` · `dialogue:"late again"` · `prop:lamp -scene:SC003` · `angle:low AND camera:medium` · `ready:unresolved` · `note:lighting warm` · `char:RAVI dialogue:bus`.

### 11.3 Implementation
- Index: SQLite **FTS5** (already available through `rusqlite`) built from the working model into the derived index (ADR-S02) with one row per element/field and structured columns for the filters.
- Query parser in `@scriptit/core` (pure, tested); autocomplete for field names and entity values; results show context and jump to the element.
- Saved queries stored in the project. Same engine reused by the optional headless `query` command (JSON output).
- Priority: basic find in SM1; query syntax and saved queries in SM5.

---

## 12. Standalone application requirements

ScriptIt MUST be a complete screenwriting application with **no engine, no internet and no pipeline**.

| Requirement | Detail |
|---|---|
| SR-SA-01 | Every feature in §5.1–5.10, §5.12 and §5.13 works without the engine. |
| SR-SA-02 | Industry exports (Fountain, PDF, FDX, TXT) and all dossiers (§8.3) are generated by `@scriptit/core` — not by the engine. |
| SR-SA-03 | Director data is optional; a pure-writing project exports a clean industry script with no residue. |
| SR-SA-04 | The Readiness panel and G1 approval show an explanatory empty state when the engine is not installed; no feature is disabled silently. |
| SR-SA-05 | The standalone **directing deliverables** — scene-wise director notes, camera and shot-planning guide, continuity, props and locations, production notes, creative intent ledger — are complete without any pipeline stage. |
| SR-SA-06 | An exported documents set plus the PDF screenplay is sufficient for a human crew to understand every creative, visual and technical decision recorded during writing. |

---

## 13. User experience requirements

### 13.1 Workspace layout
- **Left:** Navigator (scenes, characters, locations, props, story bible, timeline).
- **Centre:** the screenplay (page-like), with shot markers inline.
- **Right:** Direction drawer for the current scene (Notes · Intent · Beats · Shots · Continuity).
- **Top bar:** project, saved indicator, Find, Export, Readiness (opt-in).
- Modes: **Write** (clean script only), **Direct** (script + drawer), **Review** (dossiers and reports). Switching modes never changes data.

### 13.2 Key flows
1. **Write** a scene entirely with the keyboard, new characters/locations created inline.
2. **Add direction** from the drawer; fields appear progressively (intent → notes → shots).
3. **Plan a shot:** insert marker → choose location (defaults to scene location) → pick anchors per entity → camera → lighting/sound → done. Missing items show a gentle "not yet specified" marker, never a modal error.
4. **Check readiness** (optional) → findings link to the exact field.
5. **Export** with a profile (industry / pipeline / documents).

### 13.3 Fixing the confusing workflows (from the audit)
Autosave replaces Save/dirty/log-out confirmation; visible element type; Enter-to-add and Tab-to-change; drawer instead of hidden inspector; delete/reorder everywhere; commit-on-blur for numeric order; linked references instead of free-text scene numbers; separate fields for each character attribute; no login.

### 13.4 Accessibility and ergonomics
Full keyboard operation; high-contrast; scalable type; low-motion; works on a 1366×768 laptop display; all colour use has a non-colour cue.

### 13.5 Deliberately not built (anti-features)
Accounts, cloud sync, chat, AI writing assistance, budgeting/scheduling, call sheets, stock-asset browsing, in-app 3D, gamified goals, complex query builders, beat boards, automatic "fixing" of director data.

---

## 14. Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | 120-page screenplay (≈ 600 scenes/shots combined) opens in < 3 s on RP-LOCAL-A; typing latency imperceptible; autosave never blocks typing; project-wide search < 300 ms. |
| NFR-02 | Reliability | No data loss on crash or power loss (journal + atomic writes); recovery on next launch; every destructive action is undoable or snapshotted. |
| NFR-03 | Determinism | Exports are byte-identical for identical state (§8.4); import → export is stable on the conformance corpus. |
| NFR-04 | Fidelity | Dialogue/action round-trip is character-identical (hash-checked). |
| NFR-05 | Portability | Windows 11 is the baseline; no POSIX-only assumptions; project folders are portable across OSes (case-insensitive-safe names, LF newlines in content). |
| NFR-06 | Resource use | Idle memory modest on 16 GB RAM; no GPU dependence; the app must not compete with Blender/engine work for resources. |
| NFR-07 | Privacy | No network use by default; no credentials; no telemetry. |
| NFR-08 | Maintainability | Modular TypeScript package structure; schema-first; ≥ 80% unit coverage of `@scriptit/core` logic; end-to-end tests for core flows. |
| NFR-09 | Compatibility | Fountain import/export verified against sample files from other Fountain tools; PDF reviewed against reference screenplays; FDX opened in a third-party reader. |
| NFR-10 | Licensing | Every bundled font, library and template has a recorded licence (consistent with PRD REQ-LIC). |
| NFR-11 | Accessibility | Meets the SR-ST-02 checklist. |

### Acceptance and testing strategy
Unit tests (core logic); property tests (Fountain parse/serialise round-trip); golden-file tests (exports); the Phase 0 conformance corpus shared with the engine; migration tests on real legacy backups; UI end-to-end tests of the key flows; manual usability review by the owner at each milestone.

---

## 15. Implementation roadmap (ScriptIt track inside Phase 0)

### 15.1 Milestones
| Milestone | Goal | Key requirements | Exit criteria |
|---|---|---|---|
| **SM0 — Stabilise & migrate** | Confirm the audit against code; install/build; fix data-loss and field bugs; move storage to project folders; autosave; legacy import. | BUG-01…06, 10, 11; SR-PRJ-01/04/07/09; SR-IO-09/10 | All BUG items verified and fixed; legacy backup imports with zero loss on the owner's data; no `localStorage` dependence; build reproducible from lockfile on Windows 11. |
| **SM1 — Real screenplay editor** | Full Fountain element model, element flow, layout, navigator, undo/redo. | SR-ED-01…07, 09, 12; SR-SC-01…03, 06; SR-PRJ-05; SR-QS-01; SR-ST-01/02 | Owner writes a full scene using only the keyboard; Fountain import→export round-trip is lossless on the corpus. |
| **SM2 — Entities and director layer** | Characters (separate fields, appearance, attire, beats), locations with anchors, objects, shots, `named_anchors`, relations, camera, lighting, sound, intent. | SR-CH-*, SR-LP-*, SR-DR-*, SR-ED-08, SR-SB-*, SR-CT-01 | Owner models the Phase 0 sample scene (Appendix D) entirely in the UI. |
| **SM3 — Outputs** | Fountain (both profiles), PDF with true pagination, FDX, documents set, export bundle. | SR-IO-01…11, SR-PL-01, SR-SA-* | PDF/Fountain/FDX verified against third-party tools; documents generated for the sample project; exports byte-stable. |
| **SM4 — Pipeline link** | Engine sidecar, readiness panel, jump-to-field, round-trip report, G1, strict-mode editor. | SR-PL-02…08 | Exported sample compiles in the engine with zero blocking findings; findings jump to the right field; G1 recorded and voided on edit. *(Depends on engine tasks P0-T03…T11.)* |
| **SM5 — Extensibility and search** | Query syntax, saved queries, plugin protocol, headless commands, snapshot compare, continuity board. | SR-QS-02…04, SR-RV-*, SR-CT-02/03, §10.3 | Plugin example works; query examples in §11 return correct results; headless export reproduces UI export byte-for-byte. |

### 15.2 Dependencies on Phase 0 engine tasks
| ScriptIt need | Phase 0 task |
|---|---|
| Block syntax v1 frozen (and Appendix C proposals decided) | **P0-T02** (checkpoint C0) |
| Parser and conformance corpus | P0-T03, P0-T13 |
| IDs/ledger rules | P0-T04 |
| Error catalogue and codes | P0-T07 |
| Reports (round-trip) | P0-T09 |
| Hashing/approvals | P0-T10, P0-T11 |
| CLI / JSON-RPC surface | P0-T16 (RPC wrapper proposed as part of this task) |

### 15.3 Completion criteria for "ScriptIt is done for Phase 0"
1. All **M** requirements implemented and the audit defects fixed (BUG-01…12), verified by tests.
2. The Phase 0 sample screenplay (and one real scene from the owner, Q-08) can be authored entirely in ScriptIt, exported as pipeline source, and **compiles with zero blocking findings** in the engine.
3. Fountain round-trip lossless on the conformance corpus; PDF/FDX/Fountain validated against third-party readers.
4. All standalone documents (§8.3) generated and reviewed by the owner.
5. G1 recordable from ScriptIt (when the engine is present); fully functional without it.
6. No plaintext credentials; no `localStorage` data store; autosave and crash recovery demonstrated.
7. Owner sign-off on usability of the director-first workflow.

---

## 16. Next steps in Phase 0 (after ScriptIt)

### 16.1 Decisions and approvals needed first
1. **Approve this SRS** and the scope extension **CR-S1** (§0.3) → PRD v1.2 and Phase 0 plan v1.0.
2. Answer the **owner decisions** below (OD-1…OD-8).
3. Settle the still-open Phase 0 review items **R-1…R-12** (Phase 0 plan §11). This SRS assumes the Phase 0 recommendations (named_anchors as *entity → anchor* mapping; strict mode on; required reference frame; placement inheritance; director-authored IDs; integer milliseconds; `[[@kind ID … ]]` block form).

### 16.2 Sequenced plan
| Step | Work | Result |
|---|---|---|
| **1** | CR-S1 approved; SRS signed off | Scope and requirements baseline |
| **2** | **SM0** Stabilise & migrate ScriptIt | Trusted foundation; your existing data safe in project folders |
| **3 (parallel with 2–4)** | **P0-T01** engine bootstrap and **X-00a** (toolchain + Blender determinism baseline; RP-LOCAL-A measured) | Reproducible environment; hardware facts |
| **4** | **P0-T02** Syntax spec v1 using the SRS fields and **Appendix C** → **checkpoint C0** (owner approves syntax) | Frozen director-block syntax |
| **5** | **SM1 → SM2** Editor and director layer | You can author a complete directed scene |
| **6** | **SM3** Outputs; export the Phase 0 sample and one of your real scenes (**Q-08**) | Golden corpus entries produced by your own tool |
| **7** | Engine tasks **P0-T03 … T11** (parser, IR, compiler, validator, reports, graph, store) against the ScriptIt-produced corpus; **P0-T12** licence registry; **P0-T13/14** golden, negative and determinism suites | Deterministic core, proven on real output |
| **8** | **SM4** Pipeline link (readiness, jump-to-field, round-trip, G1) | Staging IR established and approved during screenplay preparation (D-003) |
| **9** | **SM5** Query, plugins, headless | Extensibility |
| **10** | **P0-T15** X-00a report finalised; **P0-T16** CLI/operator guide/Phase 0 report; **Phase 0 gate review** | Phase 0 complete |
| **11** | Draft **Phase 1 plan** (storyboard spine and look-dev; Render Job interface per PRD §7.8) from PRD + Phase 0 report | Next phase |

### 16.3 Decisions adopted
| Ref | Decision | Status |
|---|---|---|
| OD-1 | Remove login/signup; author profile only (ADR-S10). | Approved (D-C) |
| OD-2 | Keep Tauri + React + TypeScript; refactor into modules (ADR-S01). | Adopted |
| OD-3 | Model-first editing with deterministic Fountain serialisation (ADR-S03); editor built on ProseMirror/Tiptap per the repository review (D-A). | Approved |
| OD-4 | Project-folder storage with SQLite as a derived index (ADR-S02, D-B). | Approved |
| OD-5 | Shots as inline markers plus a shot list in the drawer (SR-ED-08). | Adopted |
| OD-6 | Blocking and sound fields proposed as block-syntax additions (Appendix C), settled at checkpoint C0. | Adopted for C0 |
| OD-7 | FDX priority Should; index cards Could. | Adopted |
| OD-8 | Default paper size A4, switchable to Letter. | Adopted |

Naming: **Scripted** is the whole production; **ScriptIt** is this tool/stage. Scheduling: ScriptIt UI work and Phase 0 engine tasks run in parallel. The prioritised implementation tasks are in `ScriptIt_Repo_Review_and_Change_Plan.md`.

### 16.4 Inputs to be supplied later (no action required now)
ScriptIt source (now reviewed from the repository), a real scene for the conformance corpus (Q-08), and any existing Fountain files.

---

## Appendix A — Fountain element support and layout matrix

| Element | Fountain form | Editor | Industry export | Pipeline |
|---|---|---|---|---|
| Title page | `Key: value` block at top | Yes | Yes | Metadata only |
| Scene heading | `INT.`/`EXT.`/`I/E`, or `.` forced | Yes | Yes | Yes |
| Action | default; `!` forced | Yes | Yes | Yes (verbatim) |
| Character | caps; `@` forced | Yes | Yes | Yes |
| Dialogue | after character | Yes | Yes | Yes (verbatim) |
| Parenthetical | `(…)` after character | Yes | Yes | Delivery text (verbatim) |
| Dual dialogue | `^` on second cue | Yes | Yes | Group id |
| Transition | `>`/`TO:` | Yes | Yes | `transition_out` source |
| Centered | `> text <` | Yes | Yes | Passed as action text |
| Lyrics | `~` | Yes | Yes | Passed as action text |
| Page break | `===` | Yes | Yes | Ignored |
| Section / synopsis | `#` / `=` | Yes | Hidden by default | Ignored |
| Notes | `[[…]]` | Yes | Hidden by default | **Director blocks use this carrier**; plain notes are informational |
| Boneyard | `/* … */` | Yes | Hidden | Ignored |
| Scene numbers | `#1#` | Yes | Yes | Display only |
| Emphasis | `*`, `**`, `_` | Yes | Yes | Text preserved |
| **Shot marker** | `[[@shot …]]` block | Yes | Removed | Yes |

*Design constraint for T02:* director blocks sit inside Fountain notes, which are hidden from industry output by convention. Fountain parsers treat blank lines as element separators, so **director-block content must contain no blank lines** and must not contain `]]`; this must be verified against the Fountain specification and sample parsers when the syntax is frozen.

## Appendix B — Existing field migration checklist
See §6.3. Migration report (produced during SM0) lists: fields split, duplicates detected from BUG-01, text unmatched to scenes/characters, discarded credentials.

## Appendix C — Proposed additions to the Phase 0 block syntax (input to checkpoint C0; **not** a change)
| Addition | Where | Purpose |
|---|---|---|
| `blocking:` list `{entity, from, to, action, timing_note}` | `@shot` | Movement between anchors within a shot (feeds motion/animation planning) |
| `sound:` `{ambience, sfx, music_cue}` | `@shot`, `@location` | Sound design intent (informational) |
| `intent:` | `@shot`, scene-level `@scene` block | Creative intent carried to the dossier (informational) |
| `composition:` | `@shot` | Depth/framing notes (informational) |
| `@scene` block (optional) | scene | Scene-level data: `pipeline_id`, number, intent, notes, status |
| `exclusive: true` on anchors | `@location` | Already in Phase 0 (E-ANC-003) |
| `version:` header line | file | Block-syntax version for compatibility checks |
| Companion files `dossier/*.json` | bundle | Carries informational data (bible, timeline, continuity) outside the compile path |

## Appendix D — Worked example (abridged): model → Fountain with director blocks

**Working model (Tier 1) — shot**
```json
{
  "uid": "01J…",
  "pipeline_id": "SHOT_002",
  "scene_ref": "SC001",
  "storyboard": "Medium shot on Arjun, slight low angle.",
  "location_ref": "LOC_CLASSROOM",
  "named_anchors": { "CHR_ARJUN": "desk_left" },
  "camera": { "size": "medium", "angle": "low", "movement": "static", "lens_mm": 50 },
  "transition_out": "cut",
  "intent_note": "Arjun's authority; the audience should feel Ravi's smallness."
}
```

**Exported pipeline source (Tier 2) — corresponding fragment**
```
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
```
The `intent_note` is **not** in the block; it goes to the Creative Intent Ledger and Director's Book (informational), and appears in the engine's package as a companion file — never interpreted by the compiler.

**Engine output (Tier 3)** — the Staging IR shot with provenance, as in Phase 0 Appendix B.

## Appendix E — Traceability
| SRS area | PRD / Phase 0 reference |
|---|---|
| Fountain + blocks, IDs, anchors | D-015, D-004, D-003; Phase 0 §5.1, TD-10, R-1/R-2/R-7 |
| No invention, strict mode, readiness | D-008, D-026, §6; Phase 0 §5.6, R-3 |
| Source map, round-trip, G1 | REQ-CC-06, REQ-S1-08, D-012; Phase 0 §5.7, T09, T11 |
| Determinism of exports | P-16, §6.3 Level A; Phase 0 TD-06/07 |
| Standalone documents | PRD §14 Deliverable 1, §8.6; owner brief |
| Extensibility / plugins / collaboration-ready | P-14, P-21; PRD §7.5 |
| Windows 11 / RP-LOCAL-A | PRD §1.6, D-038 |

## Appendix F — Glossary
**Working model** — ScriptIt's editable project data (Tier 1). **Pipeline source** — Fountain + director blocks export hashed by the engine (Tier 2). **Compiled IR** — Screenplay IR and Staging IR from the engine (Tier 3). **Director block** — structured note carrying director data. **Anchor** — a named position in a location. **Shot marker** — an inline divider that opens a shot. **Sourcemap** — mapping from model elements to byte ranges in the exported source. **Readiness** — an opt-in view of what the pipeline would still need. **Sidecar** — a helper process launched by the app.
