# ScriptIt — Repository Review and Prioritised Change Plan

| | |
|---|---|
| **Repository reviewed** | `github.com/Kyogesh308/ScriptIt`, default branch, HEAD `c8f4141` ("Fix documentation links in README"), shallow clone, 6 Dec 2026 |
| **Status** | Recommendations only — nothing implemented. Each task (`T-xx`) is written so it can be handed to a coding agent once approved. |
| **Supersedes** | Parts of `SCRIPTIT_SRS.md` v0.9 (see §1.3). The SRS remains the requirements baseline; this document corrects its framing and adds code-verified findings. |
| **Evidence rule** | Every finding below was read in the code or docs. Where I infer, I say so. I did not build or run the app (no Rust toolchain or Windows in this session). |

---

## 1. What I found, and what changes in our plan

### 1.1 The repository in one paragraph
ScriptIt today is a **small, working prototype**: `src/App.tsx` is 92 physical lines but ~37 KB (very long lines, every component in one file), `src/style.css` is a single minified line, and the Rust side only creates a SQLite file and exposes one command (`database_status`) that the UI never calls (verified: no `invoke` in `src/`). All user data lives in browser `localStorage`. There are **no tests, no linting, no CI, no root README, no keyboard shortcuts, no autosave**. In contrast, the nine documents in `docs/` describe a much more mature product (SQLite as source of truth, Tiptap/ProseMirror editor, autosave, immersive mode, spell check, PDF from a controlled layout, command palette). **The docs and the code have drifted far apart**, so the docs cannot be trusted as a description of what exists.

### 1.2 Your clarification, and what it implies for the whole pipeline
You said two things that change my earlier framing:
1. **The pipeline needs its own UI and interaction design at every stage**, with clearly defined fields, contextual guidance and intuitive workflows.
2. **ScriptIt is the foundation of the pipeline, not a Phase 0 add-on.** It defines how directors enter information and how that information is structured for later stages.

I agree, and it is the right call: the director's inputs are the product. The consequences:

| Area | Consequence | Where |
|---|---|---|
| Naming | **Scripted** is the whole production; **ScriptIt** is this tool/stage (decided). ScriptIt supplies the app shell, field framework and Authoring workspace; later stages (storyboard, look-dev, animation, render, edit) add workspaces on that foundation. | §3.1 |
| Phase 0 | The Phase 0 non-objective "no UI beyond CLI and static HTML report" must be **replaced**, not merely excepted. Phase 0 delivers the studio shell, the field/guidance framework and the Authoring workspace; the deterministic engine stays CLI/RPC-first. | §6 |
| Every later phase | Gets a **UI deliverable and a UI exit criterion** (new principle, proposed P-22). | §6 |
| Forms | All director inputs are generated from **one schema** that also drives validation, help text, export and the Python engine, so UI, data and compiler cannot drift. | §3.2, T-31 |
| CR-S1 in the SRS | Wording "ScriptIt as a Phase 0 component" is wrong and is withdrawn. Replace by **CR-S2** in §6. | §6 |

### 1.3 Corrections to what I wrote before
- **SRS §3.3 BUG-07** said the block-type selector is hidden until hover. Verified: it is `opacity:0` and positioned off-canvas at −112 px until the block is hovered or focused, and static/visible only at ≤1050 px. Behaviour is slightly better than described but still undiscoverable and unusable by touch/keyboard-first users.
- **SRS ADR-S03/S05** (custom model-first editor, own lenient Fountain parser) did not account for your repository's own architecture doc, which chooses **Tiptap/ProseMirror**. I now recommend adopting it (§4, D-A). I also had not seen that your docs make **SQLite the source of truth**; I flag the disagreement openly in §4, D-B rather than overriding it silently.
- **SRS §3.1** said `App.tsx` was a "92-line prototype"; accurate by line count but misleading — see §1.1.

---

## 2. Findings

Severity: **S1** data loss/security/blocker · **S2** major defect or major gap · **S3** moderate · **S4** minor. "(NEW)" = not in your earlier audit list.

### 2.1 Bugs and defects

| ID | Sev | Finding (evidence) | Fix → task |
|---|---|---|---|
| F-01 | S1 | **Silent data loss on load failure (NEW).** `loadStore()` catches any parse error and returns `sampleStore()`. The next change/save then **overwrites the real (possibly just corrupt) data** in `localStorage`. | T-01 |
| F-02 | S1 | **Manual save + loss on exit.** Edits live in React state until "Save changes"; Log out, "home", new project and window close discard unsaved work without a prompt. Docs promise autosave and "never show a false saved status". | T-03 |
| F-03 | S1 | **Restore is destructive and unvalidated (NEW).** `restore()` replaces the **entire workspace** (all accounts/projects) with the file contents after checking only `version === 2` and that two keys are arrays; no confirmation, no automatic pre-restore backup, no schema validation. | T-04 |
| F-04 | S1 | **Plaintext passwords** stored in `localStorage`; the "full backup" exports **every account and password**. The PRD itself says profiles are not remote accounts; passwords were added beyond the spec. Provides no real protection (data is readable in `localStorage`). | T-02 |
| F-05 | S2 | **Character fields corrupt each other.** "Goals and fears" and "Backstory / arc" split a textarea on the first `\n`; "Voice, relationships, motifs and notes" **displays four fields joined but writes only `notes`**, so every keystroke duplicates content into `notes`. Existing user data may already contain duplicated text. | T-05 |
| F-06 | S2 | **`.scriptit` project archive can be exported but not imported.** `restore()` expects a full store (`version: 2`, `profiles`, `projects`); an archive is `{format, project}`. | T-04 |
| F-07 | S2 | **No Enter-to-add, no delete, no reorder** for blocks, scenes, characters, bible entries or timeline events. The only way to add a block is a button at the bottom of the page. Docs promise reorderable scenes. | T-06 |
| F-08 | S2 | **Scene title coupled to first block (NEW detail).** `updateBlock` sets `scene.title` only when the *first block's text* is edited, regardless of its type; changing that block's type to Action still drives the scene title; the sidebar list shows `scene.title`. | T-07 |
| F-09 | S2 | **Heading duplicated in exports (NEW).** `screenplayText()` and the print view emit `"1. <scene.title>"` and then all blocks, **including the scene-heading block that has the same text**. Word count also counts every heading twice-ish. | T-12 |
| F-10 | S2 | **PDF = pop-up + `window.print()`** with a hand-written `document.write`; blocked by pop-up policy, not paginated by screenplay rules, no page numbers, no title page layout beyond a cover div, no (MORE)/(CONT'D). | T-12 |
| F-11 | S2 | **Director inspector unreachable.** It renders only in the "Director Notes" section, and `@media(max-width:1050px)` sets `.inspector{display:none}` — below 1050 px the Director Notes page tells the user to use a panel that does not exist. App `min-width` is 800 px; the Tauri window minimum is 900 px, so this triggers on ordinary laptop windows. | T-08 |
| F-12 | S3 | **Timeline order jumps.** `update()` re-sorts by `order` on every keystroke; typing "12" moves the row after "1" is entered. Also `Number("")` = 0. | T-09 |
| F-13 | S3 | **Settings text is false.** It says exports use "the last saved version"; exports read in-memory state. The status bar permanently says "Click Save changes when ready". | T-03 |
| F-14 | S3 | **Account cards don't pre-select.** Every card calls `login()`, which always selects `profiles[0]`. | T-02 (moot once login is removed) |
| F-15 | S3 | **Archived characters are not hidden or filterable (NEW)** — the flag has no effect on the list. | T-05 |
| F-16 | S3 | **Free-text "related scenes"** ("1, 4") in bible and timeline: not linked to real scenes, break on reorder. | T-10 |
| F-17 | S3 | **`localStorage` write is unguarded (NEW).** `setItem` can throw on quota/privacy errors; no try/catch, no user message. A screenplay plus long notes can approach browser limits. | T-01 |
| F-18 | S3 | **Back button is a navigation-history stack (NEW)** that grows without bound and does not restore the scene; "back" semantics are not what writers expect. | T-20 |
| F-19 | S4 | Seed data: a first-run profile "Writer / writer@scriptit.local" and a sample project are created silently. | T-02 |
| F-20 | S4 | Every character edit triggers two state updates for split fields (fine functionally, but symptomatic of the model). | T-05 |

### 2.2 Repository, build and security hygiene

| ID | Sev | Finding | Task |
|---|---|---|---|
| F-21 | S2 | **No tests, linter, formatter or CI.** `package.json` has only `dev`, `build`, `tauri`, `check`. | T-22 |
| F-22 | S3 | **Generated files committed:** `tsconfig.*.tsbuildinfo`, `vite.config.js`, `vite.config.d.ts` (compiled copies of `vite.config.ts` — two configs exist and can diverge). | T-21 |
| F-23 | S3 | **`tauri.conf.json` sets `"csp": null`** (no Content-Security-Policy) and there is no `src-tauri/capabilities/` directory; `tauri-plugin-opener` is registered but unused. | T-23 |
| F-24 | S3 | Root has **no README** (only `docs/README.md` with Windows-only `npm.cmd` commands); no licence file; `version 0.1.0`. | T-21 |
| F-25 | S3 | **Docs vs code drift:** Tiptap, SQLite-as-truth, autosave, Ctrl+S/P/F/E, immersive mode, spell check, email authorship, `director_notes.metaphors` field (code has no `metaphors`), accounts-without-passwords — none match the code. | T-24 |
| F-26 | S4 | Single 37 KB component file with inline everything; hard for any agent or human to modify safely. | T-14 |

### 2.3 Missing capabilities relevant to a director-first pipeline

None of the following exist: Fountain import/export, scene reordering, element keyboard flow, real pagination, title page, character-cue autocomplete, stable IDs for pipeline use, locations/anchors, props, shots, camera/lighting/sound fields beyond free-text scene notes, continuity, search, undo/redo, versioning, validation, the engine link, and any guidance in the UI about *what the pipeline will need*.

### 2.4 What is good and should be kept
Local-first intent; Tauri (small footprint on RP-LOCAL-A); the module-based navigation (Screenplay / Story / Characters / Story Bible / Timeline / Director Notes / Exports); plain-language module descriptions in headings; accessible semantics in places (`aria-label`s, `role="status"`); the design tokens in `docs/05_DESIGN_SYSTEM.md`; the document principle "ScriptIt must never take authorship away from the writer", which matches our D-008/D-026.

---

## 3. Recommended architecture changes

### 3.1 From "writing app" to the foundation of Scripted's UI
```
Scripted desktop app (built on ScriptIt's Tauri shell; ScriptIt = the authoring/director-input stage)
 ├─ Shell: project open/save, navigation, command palette, status/readiness bar, settings, help
 ├─ Design system + Field framework (one component set, one schema → forms, help, validation)
 ├─ Workspaces  (each = a pipeline stage's human interface)
 │    1 Authoring   (Phase 0)  screenplay · characters · locations · props · direction · shots
 │    2 Staging review (Phase 0/1) round-trip report, anchors, G1 approval
 │    3 Storyboard & look-dev (Phase 1)   4 Casting/assets (Phase 2)
 │    5 Animation (Phase 3)   6 Render & edit (Phase 4)   7 Release (Phase 4/5)
 └─ Engine link (Python sidecar, JSON-RPC) + job/render status (backend-neutral, PRD §7.8)
```
Rules: **stages never reach into each other's UI state**; each workspace reads/writes through the project model and the engine; the shell shows pipeline status (what is approved, stale, blocked) at all times. Heavy visual work (3D preview, render) is **shown as engine-generated images/videos**, not by embedding a 3D viewport in the WebView — keeps RP-LOCAL-A resources free for Blender.

### 3.2 The field and guidance framework (answers your "directors should know exactly what they're entering")
Every director input is declared once in a **field schema** (a versioned JSON Schema plus UI metadata) and rendered by one component family. Each field definition carries:

| Property | Purpose |
|---|---|
| `label`, `help` (one sentence), `example` | Tells the director exactly what to enter |
| `type` / `controlled_vocab` | Dropdown/picker instead of free text where the pipeline needs a closed list |
| `needed_by` (stage ids, e.g. `S5 storyboard`) and `kind` (`pipeline` \| `informational`) | Shows **why** the field exists and whether leaving it blank blocks anything |
| `required_when` | e.g. camera size required only when a shot is marked "ready for staging" |
| `provenance` display | A small badge: *you entered this* / *derived from earlier shot* / *default* / *missing* — implements PRD §6 provenance in the UI |
| `error_codes` | Links engine error codes (e.g. `E-ANC-001`) to the field |
| `guidance_level` | Beginner hint text on first use, collapsible later |

The same schema generates TypeScript types, JSON Schema for the Python engine and the field-reference documentation. **One source of truth removes the UI/data/compiler drift that already exists in this repo.**

### 3.3 Interaction principles for all stages (proposed P-22…P-25)
- **P-22 UI per stage:** every phase ships its workspace and a UI exit criterion.
- **P-23 Field transparency:** every director-entered field states what it is, why it is needed and which stage consumes it.
- **P-24 Progressive disclosure:** writing is never blocked by pipeline data; readiness is opt-in and shown as information, not errors, until the director marks a scene "ready".
- **P-25 Show what will happen:** before any expensive or irreversible action (render, approve, overwrite), show a human-readable preview/diff (the round-trip report pattern, generalised).

---

## 4. Decisions (approved 6 Dec 2026: recommendations adopted as written)

| ID | Decision | Adopted | Why / trade-off |
|---|---|---|---|
| **D-A** | **Editor technology.** Keep one `<textarea>` per block, or adopt a ProseMirror-family editor (Tiptap, as your own `03_ARCHITECTURE.md` specifies)? | **Adopt ProseMirror/Tiptap** with a screenplay schema; the structured project model remains the source of truth and the editor is its view. | Per-block textareas cannot do cross-element selection, paste, find/replace, undo, autocomplete or pagination. ProseMirror is the standard answer. Cost: new dependency and learning curve. *Check licence of each Tiptap package at adoption (core is MIT as far as I know).* |
| **D-B** | **Storage.** Your docs: SQLite is the source of truth. My SRS: project folder of JSON files with a derived SQLite index. | **Hybrid, choose one primary.** My recommendation stays the **folder-of-files primary** (hashable per entity for the build graph, Git/diff-friendly, recoverable by hand, matches PRD D-012/D-027). If you prefer your original design, SQLite primary is workable **provided** exports to a canonical folder are lossless and deterministic. | Adopted: folder-of-files primary, derived SQLite index. Your docs (`03_ARCHITECTURE.md`, `04_DATABASE.md`) are to be updated accordingly (T-24). |
| **D-C** | **Accounts.** Keep login, or single local "author profile"? | **Remove login**; keep name/email as author credit. | Protects nothing, creates F-04/F-14, not in your PRD. |
| **D-D** | **Authorship email (Resend).** Keep for V1? | **Defer**; replace with a **local authorship record** (project hash + timestamp in the export manifest). | Needs a server and secrets (your own docs call it risky); unrelated to the pipeline; conflicts with offline-first. |
| **D-E** | **Theme.** Green-on-black terminal look as the studio-wide theme? | Keep as default; add a standard light/dark pair and the existing high-contrast mode; define tokens once for all stages. | The pipeline will show images/video; a neutral theme avoids colour bias when judging renders. |
| **D-F** | **Language of the Rust layer.** Keep Rust for file I/O/index/sidecar only. | Yes. | Keeps the Python engine as the single authority for compilation. |

---

## 5. Prioritised task list

Priority: **P0** do first (data safety; blocks everything) · **P1** the director-first foundation · **P2** pipeline link and outputs · **P3** polish/extensibility. Sizes: S ≈ ≤1 day, M ≈ 2–4 days, L ≈ 1–2 weeks of agent-plus-review effort (rough, for ordering only).

### P0 — Safety and stabilisation (do before any feature)

| ID | Task | Acceptance criteria | Size |
|---|---|---|---|
| **T-00** | **Baseline.** Install deps, build (`npm run check`, `npm run build`, `tauri build`) on Windows 11; record exact toolchain versions; add `.nvmrc`/`rust-toolchain.toml`; tag `v0.1.0-prototype`. Export your real data from the current build **before** touching storage. | Clean build from lockfile on your machine; a JSON backup of your real data stored outside the repo. | S |
| **T-01** | Stop data-loss on load (F-01, F-17). Parse with schema validation; on failure **never overwrite** — keep the raw string under a quarantine key, show a recovery screen with "export raw data". Wrap all writes in try/catch with a visible error. | Corrupted/hand-edited storage never results in silent replacement; test with 5 corrupt fixtures. | S |
| **T-02** | Remove login/signup (F-04, F-14, F-19), keep an author profile (name, email, default credit). Migration discards passwords; backups never contain credentials. | No password field in code or data; migration test on a v2 store with passwords. | S |
| **T-03** | **Autosave + durable storage** (F-02, F-13, D-B). Debounced writes, atomic file replace (write temp → fsync → rename), rolling local snapshots (last N), "Saved HH:MM" derived from the *last successful write*, crash recovery. Remove the Save button, dirty flag and false texts. | Kill the process mid-typing 100 times (scripted): no more than the last debounce interval lost; status never claims saved when a write failed. | M–L |
| **T-04** | **Import/restore done safely** (F-03, F-06). Validate with schema; import a `.scriptit` archive as a **new project**; restore only after an automatic pre-restore snapshot and a confirmation naming what will be replaced. | Round-trip: export → import yields an identical project (deep-equal); invalid files rejected with a specific message. | M |
| **T-05** | **Character model fix** (F-05, F-15, F-20). Separate fields for goals, fears, backstory, arc, speech, relationships, motifs, notes; hide archived in lists with a filter. One-time migration produces a **migration report** listing text it split or detected as duplicated, never silently altering notes. | No field shares storage with another; migration report reviewed by you on your own data. | S–M |

### P1 — Director-first foundation (the real "ScriptIt as foundation" work)

| ID | Task | Acceptance criteria | Size |
|---|---|---|---|
| **T-14** | **Refactor the monolith.** Split `App.tsx` into modules (`shell/`, `workspaces/`, `components/`, `model/`, `storage/`, `export/`), real CSS files using the design tokens, no behaviour change. | `npm run check` passes; screenshots of every screen identical before/after. | M |
| **T-15** | **Project model v3** with stable `uid`s, entity types (Scene, Element, Character, Location, Anchor, Object, Shot, Note, Intent), `schema_version`, and migrations from v1/v2 (maps in SRS §6.3). Pipeline IDs (`SC001`, `CHR_ARJUN`…) assigned once and frozen (SRS ADR-S07). | JSON Schema committed; migrations tested on fixtures; reordering never changes a pipeline ID. | L |
| **T-16** | **Screenplay editor on ProseMirror/Tiptap** (D-A): element schema (scene heading, action, character, dialogue, parenthetical, transition, dual dialogue, centred, notes, page break, shot marker), Enter/Tab flow, visible element label, paste handling, undo/redo, find/replace, character/location autocomplete. | Owner writes a full scene keyboard-only; copy/paste across scenes keeps types; undo/redo survives element-type changes. | L |
| **T-07** | **Decouple scene heading from title** (F-08): structured heading (INT/EXT, linked location, time of day) with free-text fallback; navigator title is derived. | Editing the first block never changes the scene identity; the sidebar always shows the heading. | S |
| **T-06** | **Delete / reorder / duplicate everywhere** (F-07): elements, scenes (drag + keyboard), characters, bible entries, timeline events; deletes are undoable. | Every list supports all three with keyboard access. | M |
| **T-17** | **Navigator + layout.** Left outline (scenes with status, characters present, page count); persistent right **Direction drawer** that works at all window sizes (F-11); three modes — Write / Direct / Review — that only change visibility, never data. | Drawer reachable at 900 px; no screen tells the user to use a control that is hidden. | M |
| **T-18** | **Field framework** (§3.2): schema-driven field components with label, help, example, vocabulary, `needed_by`, provenance badge; applied first to existing fields (characters, scene notes, project metadata). | All current forms rendered from schema; adding a field = editing the schema only. | M–L |
| **T-19** | **Direction data per scene** (SRS §5.6): intent, creative notes (existing tone/pacing/direction/camera/lighting/music/production kept), character beats, continuity records. Add the missing `metaphors` field promised in the PRD. | Existing notes migrate unchanged; new fields optional. | M |
| **T-27** | **Locations, anchors and props** (SRS §5.5): location records with declared anchors (descriptions), object records, "create from the editor" shortcuts; used-in cross-references. | Anchors can be added from a shot without leaving it. | M |
| **T-28** | **Shot planner** (SRS §5.6): inline shot markers, shot cards with storyboard text, camera pickers from controlled lists, `named_anchors` pickers limited to declared anchors, relations with mandatory reference frame, placement inheritance shown (not hidden). | Phase 0 sample scene (Arjun/Ravi) can be entered entirely through the UI. | L |
| **T-10** | **Real links** (F-16): bible/timeline/continuity link to scene/character/location objects, not free-text numbers. | Reordering scenes keeps links; deleting a linked scene warns. | S–M |
| **T-09** | **Timeline fixes** (F-12): commit order on blur/Enter; drag reorder; story-time vs script-order view. | No row jumps during typing. | S |

### P2 — Pipeline link and outputs

| ID | Task | Acceptance criteria | Size |
|---|---|---|---|
| **T-12** | **Exports** (F-09, F-10): deterministic Fountain (industry and pipeline profiles), real PDF with own pagination and title page (no `window.print`), `.txt` fix (no duplicate headings), FDX (Should). Export bundle with manifest of hashes. | Byte-identical re-export; PDF verified against reference scripts; opens in two third-party Fountain apps. | L |
| **T-29** | **Document set** (SRS §8.3): scene breakdown, character dossier, director's book, shot list/camera guide, continuity bible, locations/props, intent ledger — PDF/Markdown/CSV from the model. | Generated for the sample project and one real scene; reviewed by you. | L |
| **T-30** | **Engine sidecar** (Python, JSON-RPC over stdio): `ingest`, `compile`, `validate`, `report`, `approve`; version handshake; clean "engine not installed" state. | Standalone features unaffected when absent; round-trip with Phase 0 engine tasks T03–T11. | M (UI side) |
| **T-31** | **Shared schema package**: field schema → TypeScript types, JSON Schema for the engine, field reference doc (§3.2); CI fails if the three drift. | Single edit changes UI, validation and docs. | M |
| **T-32** | **Readiness and review UI:** opt-in readiness panel, engine findings with jump-to-field via source map, round-trip report viewer, G1 approval bound to the Staging IR hash and shown as *stale* after edits. | Each Phase 0 error code in the catalogue has a visible, clickable home. | L |
| **T-33** | **Search** (F: find): project-wide find, then the small query syntax (SRS §11) on SQLite FTS5. | Query examples in SRS §11.2 return correct results. | M |

### P3 — Quality, hygiene, extensibility

| ID | Task | Size |
|---|---|---|
| **T-20** | Replace the history-stack back button with predictable navigation (F-18); add command palette (Ctrl+P), Ctrl+F / Ctrl+Shift+F, shortcut sheet (Ctrl+/), immersive mode (F11) as already specified in your docs. | M |
| **T-21** | Repo hygiene (F-22, F-24): remove generated files from git, delete `vite.config.js`/`.d.ts`, extend `.gitignore`, add root README (Windows and general commands), licence decision, CONTRIBUTING with the agent workflow. | S |
| **T-22** | Test and CI foundation (F-21): Vitest unit tests for model/migrations/exports; Playwright for key flows; Rust tests for storage; GitHub Actions on Windows; ESLint + Prettier; coverage threshold on core logic. | M |
| **T-23** | Tauri hardening (F-23): set a restrictive CSP, add explicit capability files, remove the unused opener plugin or scope it, pin permissions. | S |
| **T-24** | Rewrite `docs/` to match reality after each milestone; mark unimplemented items as planned; resolve conflicts with Scripted PRD (storage, email, accounts). | S |
| **T-25** | Accessibility pass: keyboard-only operation, screen reader labels, focus order, reduced motion, text scaling, contrast audit of the green theme (design doc says AA; verify). | M |
| **T-26** | Plugin protocol and headless commands (SRS §10.3): out-of-process plugins; `scriptit export/lint/query` CLI. | M–L |

### Suggested order
`T-00 → T-01/T-02 → T-05 → T-03/T-04 (after D-B) → T-14 → T-15 → T-16/T-07/T-06/T-17 → T-18/T-19/T-27/T-28/T-10/T-09 → T-12/T-31 → T-29 → T-30/T-32 → T-33 → P3 items interleaved (T-21/T-22/T-23 early, ideally right after T-00).`

Practical rule for your coding agent: **one task per branch, tests first for T-01…T-05, screenshots before/after for UI tasks, no task may change data formats without a migration and a migration test.**

---

## 6. What must change in the pipeline documents (proposed change requests)

These are proposals for your approval; I have not edited the PRD or Phase 0 plan.

| CR | Document | Change |
|---|---|---|
| **CR-S2** (replaces CR-S1) | PRD v1.2 | Add §7.9 **Scripted UI layer**: ScriptIt is the director-input stage and supplies the shared shell; workspaces per stage; field framework (§3.2 above); engine link; no embedded 3D viewport. |
| | PRD §1 / objectives | Add objective: *a director can enter, review and approve all pipeline inputs through guided UI without editing text files.* |
| | PRD §3 | Add principles P-22…P-25 (§3.3). |
| | PRD §4 | New decisions: D-041 ScriptIt = studio shell/foundation; D-042 schema-driven fields as single source of truth; D-043 editor on ProseMirror (pending D-A); D-044 storage model (pending D-B); D-045 authorship email deferred (pending D-D). |
| | PRD §8 (Authoring layer) | Re-state as the Authoring *workspace* of the studio; the director-block syntax remains the **pipeline contract**, the UI is its guided front end. |
| | PRD §15 roadmap | Every phase gets "UI deliverable" and "UI exit criterion"; add Phase 0 UI scope (shell, field framework, Authoring workspace, readiness/review). |
| | Phase 0 plan §1/§2 | **Delete** the non-objective "no UI beyond CLI and static HTML report"; add work packages for T-14…T-19, T-27, T-28, T-30…T-32 (the P1/P2 items above) alongside P0-T01…T16; add UI criteria to the exit gate. |
| | Phase 0 plan risk | **Schedule risk is real:** this roughly doubles Phase 0. Mitigation: engine tasks (P0-T03…T11) run in parallel with studio P0/P1 work; Phase 0 exit remains "sample + one real scene authored in the UI, compiled, approved". |
| | SRS | v1.0: reframe §0.3/§1.3 from "Phase 0 component" to "foundation of the studio"; add ADR for ProseMirror (D-A); add references to this document. |

---

## 7. Where each task lands in the pipeline

| Stage (PRD) | UI dependency created by this plan |
|---|---|
| S1 Screenplay & staging prep | Authoring workspace (T-16…T-19, T-27, T-28), readiness/review (T-32) |
| S2 Characters, S6 Voice | Character appearance/attire/voice fields (T-18, T-19) become the casting workspace inputs in Phase 2 |
| S3 Environment | Locations + anchors (T-27) are the data the environment build binds to |
| S5 Storyboard / camera | Shot planner (T-28) is the same screen later shows engine-rendered storyboard frames (Phase 1) |
| S9 Edit | Duration/transition fields (T-28) feed the timeline view (Phase 4) |
| All stages | Field framework (T-18/T-31), shell status bar, approvals and stale-state display (T-32) |

---

## 8. Decisions recorded
1. D-A to D-F approved as recommended (§4), including folder-of-files storage with a derived SQLite index.
2. Naming: **Scripted** = the whole production; **ScriptIt** = this tool/stage.
3. Scheduling: UI work and Phase 0 engine tasks run **in parallel**; the field framework (T-18) and shot planner (T-28) start after the director-block syntax is frozen (P0-T02, checkpoint C0), everything else proceeds immediately.
4. Authorship email is deferred (D-D). Real data in the current build is handled by T-00 (export a backup first) and T-05 (migration report).
