# Scripted — Phase 2: Hero Character and Dialogue Performance (Implementation Plan)

| | |
|---|---|
| **Document** | Phase 2 — Hero Character and Dialogue Performance: Implementation Plan |
| **Version** | 1.0 (baseline for implementation after the Phase 1 gate) |
| **Date** | 14 December 2026 |
| **Status** | Derived from the PRD, the Phase 0 plan v1.0 and the Phase 1 plan v1.0. Work begins when the Phase 1 exit gate (`C1-6_gate_review.yaml`) is signed. Experiments marked *early* (voice, alignment, licence review) have no dependency on Phase 1 outputs and may start before the gate on a separate branch. |

## Derivation (PRD §0.2)

| | |
|---|---|
| **Derives from** | *Scripted — Master PRD v1.1* plus **CR-S2** (PRD v1.2 record); *Phase 0 — Foundations v1.0*; *Phase 1 — Storyboard Spine and Look-Dev v1.0* (its outputs are this phase's inputs) |
| **Decisions implemented** | D-005, D-007, D-008, D-011, D-012, D-016, D-019, D-021, D-022, D-023, D-026, D-027, D-037, D-038; proposed D-041…D-045 (CR-S2) |
| **Principles served** | P-01…P-03, P-10, P-11, P-15…P-19, P-21; proposed P-22…P-25 |
| **Requirements implemented** | S2 (full, for the hero character), S6 (dialogue and voice), S7.3 lip-sync and S7.4 expressions (face only, for talking shots), REQ-Q-CC, REQ-Q-AC (the lip-sync and expression parts), REQ-Q-HA (G2 final, G5, G6 for talking shots), REQ-LIC (voices, models, aligners), §13.2 lip-sync and audio criteria |
| **PRD roadmap outcomes (§15)** | Rig + face rig + viseme contract; English voice selection experiment (audio quality first); alignment; lip-sync backends compared on measurable criteria; first talking shots rendered |
| **Experiments** | X-02a, X-02b, X-02c, X-02d; X-04a continued (rendering of talking shots) |
| **Open items it resolves** | Q-06 (voice route), Q-02 (GPL handling for Piper/espeak-ng: process isolation adopted), Q-03 (local-only for dialogue audio adopted), the viseme inventory validation (D-016), lip-sync backend choice, aligner choice |
| **Conflicts with PRD** | None. Adopted defaults for items the PRD leaves open are listed in §13. |

---

## 0. Entry criteria and inputs

| Input | Source | Used for |
|---|---|---|
| Phase 1 gate signed: visual contract, D-018 engine decision, command API v1, Render Job interface/manifest v1, review gallery, QA engine | Phase 1 | Rendering talking shots in the approved look; extending the command API and review flows |
| Phase 0 gate signed: frozen syntax v1, IR schemas, build graph, state store, licence registry, field framework | Phase 0 | Dialogue extraction with spans and hashes, approvals, licences, forms |
| Approved Phase 1 character (static, posed), attire variants, pose library, proxies | P1-T07 | Starting point for the hero character |
| Approved environment and anchor bindings (classroom) | P1-T06 | Talking shots are staged on approved anchors |
| Approved benchmark frames and render budgets on RP-LOCAL-A | P1-T11 | Render budgets for talking shots; engine policy |
| Resource profile | PRD §1.6 | **RP-LOCAL-A** (RTX 3050 Laptop 4 GB / 16 GB DDR4 / Windows 11) until RP-LOCAL-B is announced |

**Reported state used for planning (owner report, 14 December 2026):** Phase 0 automated criteria passing; Phase 1 gate 23/24 criteria passing with P1-V-16 and checkpoints C1-0…C1-6 pending the owner's sign-off; Phase 1 measurement evidence recorded with headless Blender (determinism evidence for Workbench renders). **Entry conditions arising from this:** (1) all Phase 0 and Phase 1 manual sign-offs are recorded against current artefact hashes; (2) the D-018 decision record includes measurements for the engine(s) that Phase 2 final renders will use, not only the storyboard engine (if only Workbench evidence exists, P2-T01 adds the missing EEVEE/Cycles measurements on the talking-shot benchmark before any talking-shot final render); (3) Phase 2's gate runner embeds the Phase 1 gate (P2-V-25).

**Entry gate:** Phase 1 exit criteria met and signed; PRD v1.2 merged; toolchain pin includes FFmpeg (version and hash recorded by `doctor`).

---

## 1. Objectives

| ID | Objective | PRD link |
|---|---|---|
| O-2.1 | A **hero character** (the Phase 1 character, rigged) with stable identity, approved appearance and attire variants, **body rig** and **facial rig with reusable controls**, approved at **G2 (final)**. | S2, D-023, G2 |
| O-2.2 | The **standard viseme contract** (D-016) is defined, implemented on the hero's face rig and **validated by test**; the same contract will be implemented by every later character. | D-016 |
| O-2.3 | **English voice production**: a voice route selected by experiment (generated TTS, recorded human audio, or hybrid), with licence-clean voice profiles, per-line audio assets, pronunciation control and measured audio quality; approved at **G5**. | S6, D-005, D-021 |
| O-2.4 | **Alignment**: the exact screenplay transcript is aligned to the audio, yielding word and phoneme timings with stable IDs. | S6, S7.3 |
| O-2.5 | **Dialogue-driven lip-sync** through a backend-independent interface; backends **compared on measurable criteria** and a default chosen. | S7.3, D-016 |
| O-2.6 | **Expressions** are driven only by director-declared delivery mappings; lip-sync and expression layers stay separable. | S7.4, D-008, R-4 |
| O-2.7 | **First talking shots** are rendered in the approved look, with synchronised audio, and approved at **G6** (animation preview) for talking shots. | §15, G6 |
| O-2.8 | **Level C** is honoured: approved generated audio is frozen, content-addressed and never silently regenerated; recorded audio is first-class. | §6.3, D-021 |
| O-2.9 | **Dialogue fidelity**: dialogue text is byte-identical to the screenplay at every stage (hash-checked) and no mouth motion, pause or delivery is invented. | D-008, V-02 |
| O-2.10 | The **UI** exposes voice, audition, pronunciation, viseme/expression sheets, timing strips and talking-shot review, all through the field framework. | P-22…P-25 |

**Non-objectives (Phase 2 does not):** body locomotion, interactions, motion retargeting, owned motion kit (Phase 3); multi-shot continuity validation of animated scenes (Phase 3); OTIO editing, grading, music, ambience, SFX, final mix, final MP4 (Phase 4; Phase 2 uses FFmpeg only for audio processing, measurement and preview muxing); remote rendering adapters (Phase 4/5; X-RC remains conditional per D-040); languages other than English; photorealistic humans (D-023); automatic emotion inference, automatic pauses or gestures the director did not specify (D-008, D-026); any LLM in the audio, alignment or animation path.

---

## 2. Scope

### 2.1 In scope
1. Hero character completion: stylised base (reuse or build), face/body proportions, materials, hair and facial hair in the approved look, attire variants required by the screenplay, **body rig** (posing-grade), **facial rig** (viseme and expression controls), identity spec, preview sheets, G2.
2. **Viseme contract v1**: inventory, phoneme→viseme mapping, control channel naming, ARKit-52 optional mapping, validation tests (X-02b).
3. Second character (**Should**): a second speaker built from the same base and rig by parameter sheet, so a two-person exchange can be performed; if not completed, the other speaker remains a Phase 1 proxy and the shot is labelled "speaker is a proxy".
4. **Voice production (S6)**: voice route experiment (X-02c); voice profiles; generated and ingested audio; pronunciation overrides; dialogue line extraction with IDs and hashes; per-line audio with loudness/noise/clipping measurements; timing and pauses from director-authored mappings only; Level C freeze; G5.
5. **Alignment**: aligner selection, transcript normalisation rules, word/phoneme timings, out-of-vocabulary handling, confidence checks.
6. **Lip-sync**: `LipSyncBackend` interface; backend comparison (X-02d); deterministic default pipeline (alignment → phonemes → visemes → blended track); coarticulation, jaw, pauses and silence rules as versioned parameters.
7. **Expressions**: director-declared emotion vocabulary and delivery mapping table in project configuration; expression track generation; separable layers and deterministic mixing rules.
8. **Command API v2** (additive): audio attachment, viseme and expression tracks, face rig application; plan generator extension; scene-digest extension (face control channels, audio references).
9. **Timing resolution**: shot duration versus dialogue duration; `DERIVED` durations labelled; conflicts reported, never silently altered.
10. **Talking-shot build and render**: preview (proxy resolution) with audio muxed for review; final render through the Render Job interface in the engine decided in Phase 1; per-shot render profile.
11. **QA catalogue extension**: lip-sync, audio, pronunciation, rig and timing checks (§5.12).
12. **Review**: G2 final, G5, G6; blind rating tool for backend/voice comparisons.
13. **UI workspaces** (§5.13).
14. Licence exercise for voices, models, aligners, ASR checker and lexicons; GPL/espeak-ng process isolation; attribution output.
15. Phase 2 test suite and gate runner (§9); Phase 2 report; Phase 3 plan draft after the gate.

### 2.2 Out of scope (deferred, with phase)
Walk/turn/sit/pick-up and the motion kit (Phase 3) · animated camera moves (Phase 3) · multi-shot animated continuity (Phase 3) · transitions, grading, music, ambience, SFX, final mix, subtitles (Phase 4) · remote backends (Phase 4/5) · packaging (Phase 5) · additional languages (post-V1) · generative performance of body language, gaze or blinks beyond what the director specifies or enables through the defaults table (§5.8).

---

## 3. Architecture

### 3.1 Data flow (Phase 2 slice of PRD §7.1)

```
Screenplay IR (G1-approved)  ──►  Dialogue line records (line_id, speaker, text, delivery, source span, text hash)
        │
        ├─► Voice assignment (project config, DIRECTOR) ─► Audio production ─► Audio asset (generated or recorded)
        │        pronunciation overrides (config)          │   QA: loudness, noise floor, clipping, duration
        │                                                   ▼
        │                                         G5 review ──► frozen (Level C) audio, content-addressed
        │                                                   ▼
        │                          Alignment (exact transcript + audio) ─► words + phones (integer ms)
        │                                                   ▼
        │                    LipSyncBackend (default: phone → viseme profile) ─► viseme track (ppm weights, ms)
        │   delivery_map (config) ───────────────────► expression track
        ▼
Timing resolution (shot duration vs dialogue, pauses from director mappings) ─► shot timeline
        ▼
Command Plan v2 (Phase 1 plan + audio.attach + face tracks) ─► Blender runner ─► scene digest verification
        ▼
Preview render (+ FFmpeg mux of audio) ─► G6 ──► Final render (Render Job, decided engine) ─► frames + audio reference
```

All steps before audio *generation* and before Blender/rendering are pure functions of their inputs (Level A). TTS/model inference is **Level C**: output is frozen on approval and the approved file's hash is the input to everything downstream. Alignment and lip-sync tracks are deterministic functions of (audio hash, transcript hash, aligner version/model hash, profile version) and are cached by those hashes (Level A for the mapping steps; Level B measured for aligners that use ML).

### 3.2 Component design

| Component | Responsibility | Key design points |
|---|---|---|
| `dialogue` | Extract lines from the Screenplay IR | `line_id` stable via the ID ledger; text byte-equal to the source span; parentheticals stored verbatim as `delivery`; hash per line. |
| `voice` | Voice profiles, TTS/recorded ingestion, pronunciation | Profiles are versioned records with licence IDs; engines run as **separate processes** (GPL isolation); recorded audio is a first-class route; Level C freeze. |
| `audio_qa` | Objective audio measurements | Loudness (integrated, LUFS), true peak, noise floor in silences, clipping, sample rate/format, duration; optional ASR round-trip (advisory). |
| `align` | Forced alignment | Exact transcript; tokenisation maps back to source character spans; word/phone timings in integer ms; OOV handling; confidence. |
| `lipsync` | Backend interface, default pipeline, profiles | `LipSyncBackend.generate(audio, transcript, alignment?) → VisemeTrack`; versioned `lipsync_profile`; deterministic mapping/blending. |
| `expression` | Delivery → expression track | Only through the director's `delivery_map`; layered, separable, deterministic mixing. |
| `timing` | Shot/dialogue timeline resolution | Rational fps; integer-ms to frame conversion rule; conflicts reported. |
| `rig` | Body and face rig definitions, contract tests | Control channel registry (viseme, expression, jaw, head); rig version recorded; viseme chart renderer. |
| `character` (extends Phase 1) | Hero and second character builds | Identity spec, parameter sheet, attire variants, G2 data. |
| `command_api` v2 | New commands | Additive; same validation, idempotency and error-code conventions. |
| `review` (extends Phase 1) | G2 final, G5, G6, blind ratings | Hash-bound approvals; rating sessions with seeded randomisation. |
| UI | Voice, Character, Performance workspaces (§5.13) | Built on the field framework; plays engine-generated audio/video files; no 3D viewport. |

### 3.3 Repository layout additions (engine repository `scripted`)

```
src/scripted/
├─ dialogue/    (extract.py, lines.py)
├─ voice/       (profiles.py, engines/<name>.py (separate-process wrappers), recorded.py, pronunciation.py, freeze.py)
├─ audio_qa/    (measure.py, loudness.py, asr_check.py (advisory), report.py)
├─ align/       (interface.py, <selected>.py, normalise.py)
├─ lipsync/     (interface.py, default_profile.py, backends/<name>.py, profile.v1.json, coarticulation.py)
├─ expression/  (delivery_map.py, mixer.py)
├─ timing/      (resolve.py, frames.py)
├─ rig/         (contract.py, channels.py, viseme_chart.py, rigs/*.blend (assets))
└─ command_api/ (commands/audio.py, commands/face.py)   # v2 additions
assets/voices/      (content-addressed audio, profiles; recorded takes with provenance)
assets/characters/  (hero, second character: .blend, parameter sheets)
look_dev/           (unchanged; extended with face-lighting test frames)
tests/phase2_tests/ (§9)
```

---

## 4. Technical decisions for Phase 2

All are **adopted defaults**; items marked *(experiment)* are confirmed or replaced by the named experiment, with criteria.

| # | Decision | Adopted default | Rationale / criteria |
|---|---|---|---|
| TD-P2-01 | Voice route *(X-02c)* | Evaluate all three routes (recorded human, generated TTS, hybrid); **recorded audio is supported as first-class regardless of the winner**; selection by blind listening + objective measures + licence. | D-021, Q-06. |
| TD-P2-02 | TTS candidates *(X-02c)* | Permissive-weights models evaluated first (e.g. Kokoro-82M, Apache-2.0); Piper (GPL-3.0, per-voice licences, espeak-ng) evaluated subject to licence review and **process isolation**; any other model enters as *Candidate* and passes documentation, licence, compatibility and quality checks. **XTTS-v2 weights excluded.** | PRD §12, D-021. |
| TD-P2-03 | GPL handling (Q-02) | GPL tools run only as separate executables invoked through a CLI/stdio wrapper; no linking; outputs' licence recorded per voice; the decision is revisited if Scripted's own licence changes. | Keeps options open. |
| TD-P2-04 | Audio format | Intermediates as **WAV, 48 kHz, 24-bit PCM, mono per line** (final choice confirmed in X-02c; resampling documented and deterministic); loudness measured per line and per shot. | PRD §7.6 (WAV intermediates). |
| TD-P2-05 | Alignment *(X-02c)* | Montreal Forced Aligner (Candidate) evaluated against alternatives (e.g. CTC-based forced aligners); choose on timing accuracy vs a small hand-annotated gold set, determinism, licence, CPU/VRAM cost, English acoustic model availability. | PRD §12. |
| TD-P2-06 | Time representation | Integer milliseconds for all timings; frames derived by a **documented integer rule**: `frame = floor((ms × fps_num + 500 × fps_den) / (1000 × fps_den))` (round half up); weights as integer ppm. | Extends Phase 0 TD-06 / Phase 1 TD-P1-03. |
| TD-P2-07 | Viseme set *(X-02b)* | Candidate inventory of **15 visemes** plus an explicit silence/neutral state (Appendix A), with an ARPAbet→viseme table; Rhubarb's 9 shapes and ARKit-52 provided as **mappings onto** the contract, never replacing it. | D-016; validated by test. |
| TD-P2-08 | Lip-sync default *(X-02d)* | Deterministic **alignment-driven pipeline** (phones → visemes → blended track by a versioned profile) is the default candidate; Rhubarb and Audio2Face-3D evaluated as alternative backends behind the same interface. | Determinism and control; measured on criteria. |
| TD-P2-09 | Expression source | Only the director's `delivery_map` and emotion vocabulary (project config); no inference from text. | D-008, D-026, R-4. |
| TD-P2-10 | Where director voice/delivery data lives | **Project configuration** (`scripted.project.yaml`: `voices`, `pronunciations`, `emotions`, `delivery_map`, `lipsync_profile`) — versioned, hashed, edited through ScriptIt forms; **no change to screenplay syntax v1**. | Avoids a syntax CR; config is already a hashed build input. |
| TD-P2-11 | Pauses | Only from `delivery_map` entries (e.g. a parenthetical `(beat)` mapped by the director to a duration) or explicit `pause_ms` in the config; unmapped parentheticals produce **no** pause and an informational finding. | D-008. |
| TD-P2-12 | Shot duration with dialogue | If the shot declares `duration_ms` and dialogue + pauses exceed it → **error** (`E-TIM-001`); if the shot declares no duration → derived duration = Σ line durations + director pauses, labelled `DERIVED` (rule `DERIVE-SHOT-DUR`) and shown for approval at G6. | Never silently alter director timing. |
| TD-P2-13 | Level C freeze | Approved generated audio is stored content-addressed and referenced by hash; regeneration only by explicit action that creates a new version and voids G5 for that line. | PRD §6.3. |
| TD-P2-14 | GPU scheduling on RP-LOCAL-A | The Production Manager runs **one GPU-heavy job at a time** (Blender render, ML TTS on GPU, Audio2Face, ASR on GPU); CPU-capable alternatives preferred. | 4 GB VRAM. |
| TD-P2-15 | Rig technology *(X-02a)* | Candidates: Rigify-generated body rig and a custom face rig (shape keys + drivers); choose on deformation quality, deterministic generation, control clarity, effort, licence. | PRD §12. |
| TD-P2-16 | Face control channels | Face rig exposes **named channels**: 15 viseme channels, expression channels, jaw-open, and optional head-turn limited to director-specified data; channel registry versioned in `rig/channels.py`. | Contract (D-016). |
| TD-P2-17 | Viewer ratings | Blind rating sessions with seeded randomised order; ratings stored anonymously with session metadata; target ≥ 5 raters, fewer marks results "indicative". | PRD §7.3 acceptance. |
| TD-P2-18 | Objective intelligibility | Optional local ASR round trip (word error rate against the script) as an **advisory** measure; humans decide. Model/licence recorded; CPU-capable model preferred. | Objective check without a gate. |

---

## 5. Specifications

### 5.1 Dialogue line records
```json
{
  "line_id": "LN_SC001_SHOT002_001",
  "speaker": "CHR_ARJUN",
  "text": "You are late again.",
  "text_sha256": "…",
  "delivery": "(angrily)",
  "src": {"file": "screenplay.fountain", "start": 2890, "end": 2909, "line": 63, "col": 1},
  "shot": "SHOT_002",
  "ordinal": 1
}
```
`line_id` follows ID rules (ledger, never renumbered). The text is byte-equal to its source span (E-DLG-002 continues to apply). Lines without a shot assignment are reported (unassigned) and cannot be produced.

### 5.2 Voice profile (S6) and assignment
- **Profile record:** `id`, `kind` (`tts` | `recorded`), engine/model id + version + hash (TTS), voice id, language `en`, style/config parameters, seed, sample rate, **licence record id**, `commercial_use` flag, status (`candidate` | `approved` | `frozen`), approval hash.
- **Recorded kind:** speaker identity (owner or named performer), consent/release note, recording notes; takes are ingested per line.
- **Assignment** (`scripted.project.yaml: voices:`): `CHR_ARJUN: VOICE_ARJUN_V1` etc. — a DIRECTOR decision with provenance; one profile per character; changing it voids G5 for that character's lines.
- **Pronunciation** (`pronunciations:`): word → director-supplied phoneme string or respelling; applied to TTS input and to alignment dictionaries; words not in the lexicon and without an override are listed (`W-PRN-001`), never guessed silently by the pipeline's own rules beyond the engine's lexicon.

### 5.3 Audio production
1. Extract lines; check assignment and licence (VOI gates).
2. **Generated:** run the TTS engine as an isolated process with the exact line text (after documented, engine-specific tokenisation that does not alter the screenplay text; the mapping is recorded) and the profile parameters; write WAV; record engine version/hash, seed, parameters.
3. **Recorded:** ingest files by line ID; verify format; the **transcript is the screenplay text** — alignment checks that the spoken words match (§5.4); mismatch is reported (`E-AUD-004`), never "fixed" by editing the text.
4. **Measure** (`audio_qa`): integrated loudness, true peak, noise floor in silent segments, clipping count, sample rate/bit depth, duration (integer ms), leading/trailing silence.
5. **Review (G5):** director listens in the Voice workspace; may add pronunciation overrides, request regeneration, or ingest a recorded take; each decision is recorded.
6. **Freeze (Level C):** on approval the audio file is content-addressed and referenced by hash by all downstream nodes.

### 5.4 Alignment
- Inputs: audio hash, transcript (screenplay text), pronunciation overrides, aligner id/version/model hash, dictionary version.
- **Normalisation** (for the aligner only): lowercase, punctuation handling, numerals and abbreviations expanded by a **documented, deterministic rule set**; every aligner token keeps a mapping back to source character spans so reports and the UI show the *original* text.
- Outputs: `words[] {text_span, start_ms, end_ms}`, `phones[] {arpabet, start_ms, end_ms, word_index}`, aligner confidence, OOV words, alignment cost/score.
- **Checks:** transcript hash equals line text hash (`E-ALN-001`); alignment cost above threshold → `W-ALN-002` (likely mismatch between audio and script); timings monotonic and inside the audio duration; phone durations plausible (minimum duration rule from the profile).
- Results are cached by (audio hash, transcript hash, aligner version/model hash, dictionary hash, overrides hash).

### 5.5 Viseme contract v1 (D-016)
- **Inventory:** 15 viseme channels plus `VIS_SIL` (neutral/rest) — see Appendix A; names and mapping are a *candidate* validated in X-02b (distinctness of rendered shapes, coverage of English phones, bilabial closure, rig determinism).
- **Contract requirements for every character rig:** all 16 states exist as controls; weight range 0…1 000 000 ppm; neutral rest pose defined; each channel has a reference render in the character's look; rig version recorded; the **viseme chart** (all states rendered at a fixed camera and lighting) is generated by the engine and reviewed at G2.
- **Mappings onto the contract:** ARPAbet → viseme (Appendix A); Rhubarb shapes A–H/X → viseme (table in `docs/viseme_contract.md`); ARKit-52 channels → contract channels (optional; one-way mapping).
- **Validation tests (X-02b):** each viseme render differs from rest and from every other viseme by at least a metric threshold (image-difference between close-up mouth crops, threshold fixed in the experiment); bilabial viseme (`PP`) achieves full lip closure geometry (measured on rig landmarks) at weight 1 000 000; rig evaluation is deterministic (same control values → same digest).

### 5.6 Lip-sync pipeline and backend interface
**Interface:** `LipSyncBackend.generate(audio_ref, transcript, alignment|None, profile) → VisemeTrack`, with `capabilities()` (needs alignment? GPU? determinism level, licence, language) and `version()`.

**VisemeTrack:** ordered segments `{start_ms, end_ms, viseme, weight_ppm}` plus optional per-frame samples produced by the blender-side applier; no floats.

**Default deterministic pipeline (candidate for the default backend):**
1. Phones → visemes via the ARPAbet table; diphthongs become two segments with a fixed time split from the profile; `HH` inherits the following vowel's viseme.
2. Merge adjacent identical visemes; enforce a **minimum viseme duration** (profile) by borrowing time from neighbours deterministically.
3. **Pauses and silence:** gaps longer than the profile's silence threshold go to `VIS_SIL` (mouth at rest) — no mouth motion in silences.
4. **Coarticulation and blending:** attack/release curves from the profile (integer ms, fixed ease tables); lookahead so that a viseme begins slightly before its phone onset by an amount set in the profile; neighbouring visemes blend by a documented rule (overlap, max-weight, no summation overflow).
5. **Hard constraints:** `PP` (bilabial closure) reaches full weight at its onset frame; `FF` and `TH` reach at least the profile's minimum weight so they are visible; jaw-open derived from vowel openness by a fixed table.
6. Convert ms to frames with the TD-P2-06 rule at the project's rational fps.
7. Emit the track and its hash; the Command Plan references the hash.

**Profile (`lipsync_profile.v1.json`)** holds all numbers above, versioned and hashed; changing it stales dependent tracks via the build graph.

### 5.7 Backend comparison (X-02d)
Candidates behind the interface: (a) **alignment-driven deterministic** (default candidate); (b) **Rhubarb** (English-capable; audio and optional dialogue text → mouth shapes; mapped to the contract); (c) **Audio2Face-3D** (open-sourced; model licence to verify; GPU-heavy — feasibility on 4 GB VRAM measured, may be impractical locally). Each is run on the same set of lines; results are scored by the measurable criteria in §5.12 (onset timing vs gold annotations, silence handling, bilabial closure, AV offset) and by **blind viewer ratings** on rendered clips; determinism level, licence, resource use and control (ability to enforce the hard constraints) are recorded. The chosen default and any retained alternates are recorded as a decision; non-default backends remain optional.

### 5.8 Expressions (S7.4)
- **Emotion vocabulary** (`emotions:` in project config): names the director declares (e.g. `angry`, `quiet`), each mapped to a set of expression channel weights (ppm) and an optional jaw/brow profile; nothing is predefined.
- **`delivery_map`:** maps normalised parenthetical text to (a) an emotion name and weight, and/or (b) a pause duration, and/or (c) nothing (recognised but inert). A parenthetical that is not in the map yields `W-DLV-001` and **no** expression.
- **Layers:** `viseme layer` and `expression layer` are separate channel groups; the mixer applies deterministic priority (lip shapes of the viseme layer win on mouth-region channels; expression layer controls brows, eyes, cheeks, and non-conflicting mouth corner channels); mixing rule table versioned with the rig.
- **Defaults table (optional, disabled by default):** idle blink or micro-movement may be enabled only by an owner-approved entry in the defaults table (`DFLT-FACE-BLINK`, etc.); in strict mode (default) a `DEFAULT` blocks unless approved; labelled in the plan and the gallery.
- The agent never infers emotion from the dialogue text.

### 5.9 Timing resolution
- Per line: `duration_ms` = audio duration (frozen asset) + leading/trailing director pauses.
- Per shot: dialogue lines in order, separated only by director-specified pauses; the shot timeline = max(declared `duration_ms`, required) — if the declared duration is shorter than required → `E-TIM-001`; if absent → `DERIVE-SHOT-DUR` (labelled).
- Overlapping speech (dual dialogue) is **not** supported in Phase 2 (reported as `E-TIM-003`); the screenplay element is preserved in the IR for later phases.
- Frame ranges computed with the TD-P2-06 rule; one frame is the minimum shot duration unit; rounding is documented and tested.

### 5.10 Command API v2 (additive)

| Command | Purpose | Key parameters | Error codes |
|---|---|---|---|
| `audio.attach` | Attach a frozen line audio asset to a shot timeline | `shot_id`, `line_id`, `audio_asset_id`, `start_ms` | C-AUD-001/002 |
| `face.apply_viseme_track` | Apply a viseme track to the entity's face rig | `entity_id`, `track_hash`, `fps` | C-FAC-001/002 |
| `face.apply_expression_track` | Apply an expression track | `entity_id`, `track_hash` | C-FAC-003 |
| `face.set_rest` | Set the neutral face state | `entity_id` | C-FAC-004 |
| `rig.verify` | Verify rig version and channel registry | `entity_id`, `rig_version` | C-RIG-001 |

Rules unchanged: schema-validated, idempotent, no clock/randomness, no floats (tracks are referenced by hash; weights are ppm). The scene digest is extended to include face channel keyframes (quantised) and audio references; the build is verified against the plan (`C-VER-001`).

### 5.11 Character and rig (S2)
1. **Base and identity:** start from the Phase 1 character; identity (proportions, face, hair, features) fixed by the `@character` description via the approved parameter sheet; unmappable text stays `UNRESOLVED`.
2. **Materials/hair/details** in the approved Look-Dev language; checked in lighting test frames for the face.
3. **Body rig:** posing-grade rig sufficient for the static/talking poses used in Phase 2 (full locomotion rig quality is Phase 3's concern; the rig must not block it — retargeting-ready bone naming and orientation conventions are documented).
4. **Face rig:** shape keys driven by control channels; jaw; separable viseme and expression groups; reference renders per channel.
5. **Attire variants:** as required by the screenplay, on the same rig.
6. **Preview sheets:** turntable, expression sheet, **viseme chart**, deformation test poses; licence summary.
7. **G2 (final):** the director approves appearance, variants, rig sheets; approval binds to the asset hash.
8. **Second character (Should):** built from the same base and rig by parameter sheet; same contract; separate G2.

### 5.12 QA catalogue extension (deterministic unless stated)

| Code | Check | Severity |
|---|---|---|
| E-DLG-002 (existing) | Dialogue text byte-equals source at every stage (line records, audio request, alignment transcript) | Error |
| E-AUD-001 | Audio missing or hash mismatch for an approved line | Error |
| E-AUD-002 | Sample rate / format / channel mismatch | Error |
| E-AUD-003 | Clipping above the profile limit | Error |
| E-AUD-004 | Recorded audio does not match the transcript (alignment cost above threshold) | Error |
| W-AUD-005 | Integrated loudness outside the target band for dialogue | Warning |
| W-AUD-006 | Noise floor in silence above limit | Warning |
| E-ALN-001 | Alignment transcript hash differs from line text hash | Error |
| W-ALN-002 | Alignment score below threshold | Warning |
| W-PRN-001 | Word not in lexicon and no pronunciation override | Warning |
| LS-001 | Viseme onset error vs reference (gold set) outside tolerance | Error (experiment/gold files) |
| LS-002 | Mouth motion during silence longer than the threshold | Error |
| LS-003 | Audio-to-video offset outside the sync limit | Error |
| LS-004 | Bilabial closure not reached at onset | Error |
| LS-005 | Viseme track does not cover every word of the line | Error |
| E-TIM-001 | Dialogue + pauses exceed declared shot duration | Error |
| E-TIM-003 | Overlapping speech not supported in this phase | Error |
| W-DLV-001 | Parenthetical not in `delivery_map` (no expression applied) | Warning |
| RIG-001 | Rig version/channel registry mismatch | Error |
| RIG-002 | Viseme chart distinctness below threshold | Error |
| VOI-001 | Voice profile or model without a cleared licence record | Error (blocks) |
| VOI-002 | Voice assigned to a character that has no approved profile | Error |
| QA-PRX-001 (existing) | Speaker is a proxy | Info |

Provisional numeric tolerances (fixed in X-02d and recorded before use as gate values): onset error median ≤ 1 frame and 95th percentile ≤ 2 frames at 24 fps; silence threshold 120 ms for rest; AV offset within one frame of zero (video not later than audio by more than the limit); dialogue loudness band around the project target (decided at export design in Phase 4; Phase 2 measures and reports); blind rating mean target set in X-02d. These replace the v0.1 "≈80% acceptable" target and are raised for V1 per the PRD quality priority.

### 5.13 UI deliverables (P-22)

All workspaces use the field framework and tokens from `UI.md`; they play engine-generated audio and video files; no 3D viewport.

| Workspace | Purpose | Key elements |
|---|---|---|
| **Voice (G5)** | Select, audition and approve voices; manage lines | Voice profiles with licence badges; **audition** the same line across candidates (optionally blind A/B/C with randomised order); per-line audio status (missing / generated / recorded / approved / stale); waveform, loudness/peak/noise values; pronunciation overrides form; ingest recorded take; regenerate (with "show what will happen" preview: voids G5, stales alignment/lip-sync, P-25); approve/reject/comment |
| **Character (G2 final)** | Review rig and face contract | Turntable, expression sheet, **viseme chart**, deformation poses, rig version, licence summary, `UNRESOLVED` parameter items |
| **Performance (G6)** | Review talking shots | Per-shot strip: waveform, words, phonemes, visemes, expressions, playhead; preview video with audio; lip-sync QA metrics (LS-001…005); timing resolution table (declared vs required vs derived); approve/reject/comment |
| **Compare (X-02c/X-02d)** | Blind comparisons | Randomised blind playback of voice candidates or lip-sync backends; rating form; results summary with sample size and "indicative" flag |
| **Delivery mapping** | Director-declared emotions and parenthetical map | Forms for `emotions`, `delivery_map`, pauses; unmapped parentheticals listed with counts; field help explains that nothing is inferred |
| **Status bar / readiness** | Pipeline status | G1…G6 per scene/shot, stale approvals, blocking findings, licence flags |

### 5.14 Licensing in Phase 2
Every voice, model, aligner, acoustic model, lexicon, ASR checker, Rhubarb/Audio2Face component and rig/add-on has a complete registry record (REQ-LIC-01) before use. `commercial_use: unknown` blocks. XTTS-v2 weights are not used. Piper/espeak-ng are used only after the licence review and only as isolated processes. Recorded audio carries speaker consent/release notes. Attribution is generated from the registry.

---

## 6. Experiments

| ID | Objective | Procedure (summary) | Acceptance / decision |
|---|---|---|---|
| **X-02a** Character, rig and approval | Complete the hero character and choose the rig approach | Build the rigged hero (and second character if in scope) via the parameter sheet; evaluate Rigify-generated body rig and custom face rig on deformation tests, control clarity, deterministic generation, effort, licence; render sheets in the approved look | Rig approach recorded; G2 (final) approved; sheets generated by the engine |
| **X-02b** Facial rig and viseme contract | Validate the viseme contract and the dialogue-driven mouth movement | Render all viseme states and expressions; compute distinctness metrics and landmark-based bilabial closure; run canned phoneme sequences (covering all English phones and minimal pairs) through the default pipeline; verify determinism of rig evaluation | Contract v1 frozen (or amended); distinctness and closure tests pass; thresholds recorded |
| **X-02c** Voice quality and alignment | Choose the voice route and aligner | Build an evaluation set (real dialogue lines from the owner's screenplay + a phonetically balanced set whose licence is recorded); produce candidates: recorded human audio (owner or performer), permissive-weights TTS, Piper voices (if licence review passes), others; measure objective values (loudness, noise floor, clipping, real-time factor and VRAM/CPU on RP-LOCAL-A, ASR round-trip WER as advisory); run **blind listening** with the owner and any additional listeners; record pronunciation issues; align each with candidate aligners and compare timings against a **hand-annotated gold set** (≥ 50 word boundaries and a phone subset, annotation procedure documented) and against each other | Voice route and per-character profiles proposed; aligner chosen; documented ratings and measurements; licence review outcomes; G5 for the chosen lines |
| **X-02d** Lip-sync backends | Compare backends on measurable criteria | Run the same lines through the default pipeline, Rhubarb and (if feasible) Audio2Face-3D; compute LS-001…LS-005 against the gold annotations; render clips with identical lighting/camera; blind viewer rating session (TD-P2-17); record determinism, resource use, licence, controllability | Default backend and optional alternates chosen; thresholds frozen; report with sample sizes |
| **X-04a** (continued) | Render talking shots with resume | Render talking-shot ranges through the Render Job interface; interrupt/resume; validate frames; mux preview audio | As Phase 1 criteria, plus audio reference present in the manifest |
| **X-RC** (conditional) | Unchanged from Phase 1 | Only if the Phase 1 trigger fired or the owner announces it | Decision report only |

Evaluation-set rule: the real dialogue lines are the owner's IP; all candidate audio is generated and stored **locally** (Q-03 default), and cloud services are not used for dialogue in this phase.

---

## 7. Work breakdown

Sizes: **S** · **M** · **L**. No calendar estimates; sequencing by dependency. "Done" means acceptance criteria **and** mapped tests pass.

| ID | Task | Depends | Size | Outputs | Acceptance criteria |
|---|---|---|---|---|---|
| **P2-T01** | Bootstrap: `tests/phase2_tests/` skeleton and gate runner; pin FFmpeg and audio/alignment toolchain in `toolchain.lock`; add EEVEE/Cycles measurements for the talking-shot benchmark if missing; licence-registry records for every candidate component | Phase 1 gate | M | Layout, pins, records | Gate runner works; `doctor` records FFmpeg; D-018 record covers final-render engine; all candidates have registry entries. |
| **P2-T02** | **Early:** voice evaluation set + audition tooling + objective audio measurements (X-02c part 1) | — | M | `voice/`, `audio_qa/`, set | Candidates produce measurable outputs; measurements reproducible; blind-playback data prepared. |
| **P2-T03** | **Early:** aligner evaluation + gold-set annotation procedure (X-02c part 2) | T02 | M | `align/`, gold set | Aligner decision recorded with timing error statistics. |
| **P2-T04** | Dialogue line extraction, IDs, hashing, unassigned detection | Phase 0 | S | `dialogue/` | Every dialogue line has a record; text hash equals source hash (V-02 continues). |
| **P2-T05** | Voice profiles, assignment config, pronunciation overrides, recorded-audio ingestion, Level C freeze | T02, T04 | L | `voice/` | Profiles validate; recorded takes ingest with provenance; frozen audio referenced by hash; regeneration voids approval for that line only. |
| **P2-T06** | Audio QA (loudness, peak, noise floor, clipping, format) and reports | T02 | M | `audio_qa/` | All W/E-AUD codes triggered by fixtures; measurements deterministic. |
| **P2-T07** | Alignment module: normalisation with span mapping, caching, checks | T03, T04 | L | `align/` | E-ALN-001 and W-ALN-002 demonstrated; timings monotonic and bounded; cache keys correct. |
| **P2-T08** | Rig and face contract: channel registry, viseme chart renderer, contract tests (X-02b) | Phase 1 character | L | `rig/` | Contract v1 frozen; distinctness, closure and determinism tests pass. |
| **P2-T09** | Hero character completion: parameter sheet, rig (X-02a), attire variants, sheets, G2 final | T08 | L | `character/`, assets | Approved hero; sheets generated; licence records complete. |
| **P2-T10** | Second character (Should) | T09 | M | assets | Same contract; separate G2; or recorded as not done with proxy labelling retained. |
| **P2-T11** | `LipSyncBackend` interface, default deterministic pipeline, profile v1, coarticulation, hard constraints | T07, T08 | L | `lipsync/` | Deterministic tracks; LS-002/004/005 pass on canned sets; profile hashed. |
| **P2-T12** | Backend comparison (X-02d): Rhubarb adapter, Audio2Face-3D feasibility, scoring harness, blind rating tool | T11, T09 | L | adapters, report | Decision recorded with sample sizes; thresholds frozen. |
| **P2-T13** | Expressions: emotion vocabulary, `delivery_map`, mixer, defaults-table hooks | T08 | M | `expression/` | W-DLV-001 behaviour correct; separable layers; no inference path exists (static check). |
| **P2-T14** | Timing resolution and shot duration rules | T05, T07 | M | `timing/` | E-TIM-001/003 and `DERIVE-SHOT-DUR` tested; frame conversion rule proven by property tests. |
| **P2-T15** | Command API v2, plan generator and digest extensions | T11, T13, T14 | L | `command_api/`, `plan/` | Plans deterministic; digest verifies face channels and audio references. |
| **P2-T16** | Talking-shot build, preview render with FFmpeg mux, final render via Render Job, G6 | T15 | L | pipeline | Talking shots for the sample and the real scene render with synchronised audio; manifests record audio references. |
| **P2-T17** | QA catalogue extension, gold-set based lip-sync metrics (LS-001/003) | T11, T12 | M | `qa/` | Every code has a triggering test and a control. |
| **P2-T18** | **UI:** Voice, Character (extended), Performance, Compare, Delivery mapping workspaces (§5.13) | T05…T16, shell | L | app workspaces | All gate actions possible from the UI; accessibility checks pass. |
| **P2-T19** | Review extensions: G2 final, G5, G6, blind rating sessions, stale handling | T16 | M | `review/` | Approvals hash-bound; ratings stored anonymously; sessions reproducible by seed. |
| **P2-T20** | Determinism and regression: Level A tests for all mapping steps; Level B measurement for aligners and renders; audio and image regression thresholds | T11, T16 | M | tests, report | Level A byte-identical; Level B documented; thresholds frozen. |
| **P2-T21** | Licensing exercise: registry complete for all used components; attribution output; GPL isolation test | T05 | S | records, file | Zero components used without a complete record; isolation verified. |
| **P2-T22** | Phase 2 test suite completion, gate runner, Phase 2 report, Phase 3 plan draft | all | M | `tests/phase2_tests/`, report | §8–§10 satisfied. |

**Critical path:** T01 → (T02 → T03) → T04 → T05/T07 → T08 → T09 → T11 → T12 → T13/T14 → T15 → T16 → T18/T19 → T22. T02/T03 run early because X-02c decides the voice route and aligner; T08 can start as soon as the Phase 1 character is approved.

**Checkpoints with the owner**
- **C2-0:** voice route and aligner decision (X-02c) — listening session.
- **C2-1:** viseme contract v1 and rig approach (X-02a/X-02b).
- **C2-2 (G2 final):** hero character (and second character if done).
- **C2-3 (G5):** dialogue/voice approval for the test lines.
- **C2-4:** lip-sync backend decision (X-02d) and frozen thresholds.
- **C2-5 (G6):** talking-shot animation preview approval.
- **C2-6:** Phase 2 gate review.

---

## 8. Validation criteria

| ID | Criterion | Method | Threshold |
|---|---|---|---|
| P2-V-01 | **Dialogue fidelity end to end** | Line text, TTS request text mapping, alignment transcript and report text byte/hash-equal to the source span | 100%, zero exceptions |
| P2-V-02 | **Determinism (Level A) of mapping steps** | Lines → records, timing resolution, phone→viseme, blending, frame conversion, plan/manifest: repeat, clean env, shuffled input, other cwd/locale/timezone | Byte-identical |
| P2-V-03 | **Time and weight representation** | Scan: integer ms and ppm only; frame rule property tests | No floats; rule exact |
| P2-V-04 | **Viseme contract validity** | X-02b tests: 16 states present; distinctness above threshold; `PP` closure; rig determinism | All pass |
| P2-V-05 | **ARPAbet coverage** | Every English phone in the lexicon set maps to a viseme (or an explicit inherit rule); no unmapped phones | 100% |
| P2-V-06 | **Lip-sync onset timing** | LS-001 over the gold word set on the chosen default backend | Within frozen tolerance |
| P2-V-07 | **Silence handling** | LS-002: no mouth motion in silences above threshold | 100% of test pauses |
| P2-V-08 | **Audio–video sync** | LS-003 on rendered talking shots with muxed audio | Within frozen limit |
| P2-V-09 | **Bilabial closure and visibility constraints** | LS-004 and FF/TH minimum weights | 100% of bilabial onsets |
| P2-V-10 | **Viseme track coverage** | LS-005: every word covered | 100% |
| P2-V-11 | **Alignment correctness** | Timing error vs gold annotations; E-ALN checks; OOV handling | Within the aligner decision thresholds |
| P2-V-12 | **Audio quality measurements** | Loudness, peak, noise floor, clipping, format on all approved lines | Reported; E-AUD errors zero; warnings acknowledged |
| P2-V-13 | **Voice approval and Level C** | G5 recorded; frozen audio referenced by hash; regeneration voids only that line's approval | Always |
| P2-V-14 | **Recorded-audio path** | Ingest, transcript mismatch detection (E-AUD-004), provenance | Works end to end |
| P2-V-15 | **Pronunciation control** | Overrides applied to TTS and alignment; W-PRN-001 raised for unknown words | Demonstrated |
| P2-V-16 | **Expression policy** | Only mapped parentheticals produce expressions; inert and unmapped cases; no inference path | Demonstrated; static check passes |
| P2-V-17 | **Layer separability** | Disable either layer: the other unchanged; mixing priority rules verified | Pass |
| P2-V-18 | **Timing rules** | E-TIM-001, `DERIVE-SHOT-DUR` labelling, E-TIM-003 | Demonstrated |
| P2-V-19 | **Character consistency** | Identity unchanged across attire variants and shots; rig version recorded; G2 final | Pass |
| P2-V-20 | **Scene build with face and audio** | Digest read-back equals expected digest including face channels and audio refs (`C-VER-001`) | 100% on test shots |
| P2-V-21 | **Talking shots rendered** | Sample scene and real scene dialogue shots rendered with audio; manifests include audio hashes; frame validation | All talking shots |
| P2-V-22 | **Backend decision and blind ratings** | X-02d report: scores, determinism, resource use, ratings with sample size | Present; thresholds frozen |
| P2-V-23 | **Licence gating** | Every voice, model, aligner, lexicon, ASR, add-on has a cleared record; XTTS-v2 absent; GPL tools isolated | 100% |
| P2-V-24 | **No LLM/network in the audio, alignment, animation path** | Sockets blocked; import audit | Pass |
| P2-V-25 | **Phase 1 regression** | Phase 1 gate (which embeds Phase 0) still green | Green |
| P2-V-26 | **UI completeness** | Playwright flows for Voice, Character, Performance, Compare, Delivery mapping; accessibility; no 3D viewport | All pass |
| P2-V-27 | **Resource safety on RP-LOCAL-A** | Scheduler runs one GPU-heavy job at a time; peak VRAM/RAM recorded for TTS, alignment, lip-sync, render | Within 4 GB VRAM / 16 GB RAM; evidence files present |
| P2-V-28 | **Owner approvals** | G2 (final), G5, G6 recorded against current hashes; voice and performance approved | Signed |

---

## 9. Phase 2 test suite and tracking

Same method as Phases 0 and 1 (`Phase0_Test_Plan_and_Agent_Instructions.md`, `Phase1_Test_Plan_and_Agent_Instructions.md`):

> Create `tests/phase2_tests/` in the engine and application repositories next to the existing phase folders, with `tracker/criteria.yaml` (P2-V-01…P2-V-28 and task checks), `fixtures/` (dialogue lines from the sample and the real scene, canned phoneme sequences, gold annotation set, audio test files including clipped/noisy/mismatched cases, recorded-take samples, delivery-map cases, rig control sets, golden viseme chart and talking-shot frames), `engine/`, `blender/`, `app/` (Playwright), `integration/`, `measure/`, `manual/`, `reports/`. Test IDs `P2-V<nn>-<nn>`; `make phase2-gate` and `npm run phase2:gate` write `PHASE2_STATUS.md`; skipped/xfail/empty tests count as not passed; negative tests include controls; golden audio/images never auto-update; the Phase 1 gate (embedding Phase 0) runs inside the Phase 2 gate (P2-V-25).

Manual sign-offs: `C2-0_voice_route_and_aligner.yaml`, `C2-1_viseme_contract.yaml`, `C2-2_G2_hero.yaml`, `C2-3_G5_voice.yaml`, `C2-4_lipsync_backend.yaml`, `C2-5_G6_performance.yaml`, `C2-6_gate_review.yaml`.

Measured criteria (evidence files under `reports/evidence/`): aligner error statistics, lip-sync metrics (P2-V-06…V-10), audio measurements (P2-V-12), blind rating results (P2-V-22), resource peaks (P2-V-27).

Test emphasis: dialogue hash identity at every hop; deterministic phone→viseme→frame mapping with property tests; hard constraints (bilabial closure); Level C freeze and invalidation scope; mutation self-tests (corrupt one phone timing, flip a viseme mapping, clip an audio file, alter one dialogue byte, mark a voice licence unknown) must make the matching tests fail.

---

## 10. Completion requirements (exit gate for Phase 2)

Phase 2 is complete only when **all** are true:
1. P2-T01…T09, T11…T22 meet their acceptance criteria (T10 is Should and reported separately).
2. P2-V-01…P2-V-28 pass; manual sign-offs C2-0…C2-6 are recorded against current hashes.
3. **Viseme contract v1** and the **voice route**, **aligner** and **lip-sync backend** decisions are recorded in the decision log (and PRD by CR if anything changed), with measurement evidence.
4. The sample scene's dialogue and the owner's real scene dialogue have **approved audio (G5)** and **approved talking-shot previews (G6)**, with final renders produced through the Render Job interface and synchronised audio references.
5. Lip-sync and audio criteria are met against the **frozen thresholds** (onset, silence, sync, bilabial closure, coverage; audio measurements); where the blind rating sample is below the target size, the report states the limitation and the owner explicitly accepts it.
6. Level C is demonstrated: approved audio frozen; regeneration voids approval only for the affected line; recorded audio path works.
7. Licence registry complete for all Phase 2 components; attribution file generated; no XTTS-v2 weights; GPL components isolated.
8. Budgets re-measured on the active profile (RP-LOCAL-A, or RP-LOCAL-B if announced per D-038) for TTS/alignment/lip-sync/render.
9. Phase 2 report written (results vs criteria, defects, deviations, decisions, risks, recommendations); decision log current.
10. The Phase 3 implementation document is drafted from the PRD + Phase 2 report **only after** this gate.

**Hold conditions:** any failure of P2-V-01 (dialogue fidelity), P2-V-02 (determinism), P2-V-13 (Level C/approval integrity), P2-V-16 (expression policy), P2-V-23 (licences) or P2-V-24 (no LLM/network) blocks the gate.

---

## 11. Risks specific to Phase 2

| # | Risk | Mitigation |
|---|---|---|
| P2-R1 | Voice or lip-sync below the quality target (PRD R5) | Quality-first selection (X-02c/X-02d); recorded-audio first-class path; hard constraints on visible shapes; frozen measurable thresholds; blind ratings. |
| P2-R2 | Licence problems for TTS weights, lexicons, aligners (PRD R6) | Registry gating; XTTS-v2 excluded; Piper/espeak-ng isolated; per-voice licences; no component used without a cleared record. |
| P2-R3 | TTS/ML non-determinism | Level C freeze; approved audio is the hashed input downstream; alignment cached by hashes; Level B measured for ML aligners. |
| P2-R4 | RP-LOCAL-A cannot run GPU-heavy components (Audio2Face-3D, large ASR/TTS) alongside Blender | One GPU-heavy job at a time (TD-P2-14); CPU-capable models preferred; Audio2Face-3D evaluated for feasibility only; RP-LOCAL-B re-measurement; X-RC only by trigger. |
| P2-R5 | Rig effort underestimated (PRD R10) | Hero-first scope; owned/reused base; Rigify candidate for body; second character is Should; locomotion deferred to Phase 3 with naming/orientation conventions documented now. |
| P2-R6 | Transcript/audio mismatch (recorded takes or TTS normalisation) alters the dialogue | Text never edited; mismatch reported (E-AUD-004/E-ALN-001); span mapping back to source; hash checks. |
| P2-R7 | Invention creeping in (pauses, blinks, emotions) | Director-declared maps only; defaults table off by default; strict mode; static checks for inference paths. |
| P2-R8 | Small blind-rating sample | Target ≥ 5; fewer marks results "indicative" and requires explicit owner acceptance; objective metrics carry the gate. |
| P2-R9 | Viseme inventory fails validation | Contract validated in X-02b before use; amendments through the change process; mapping layers keep other formats usable. |
| P2-R10 | Gold-set annotation is laborious or biased | Small, documented procedure; two-pass review of a subset; used for comparison, with thresholds frozen after review. |
| P2-R11 | Scope creep into locomotion, music or editing | Out-of-scope list (§2.2); CR process. |
| P2-R12 | Dual dialogue or overlapping speech required by the real scene | Reported as `E-TIM-003`; sequential handling by director-authored timing is not guessed; deferred feature is planned in Phase 3/4 via CR. |
| P2-R13 | Privacy of the screenplay (dialogue sent to a cloud TTS) | Local-only default (Q-03); no cloud TTS in this phase. |

---

## 12. Phase 2 deliverables

1. Hero character (rigged, approved) with attire variants, parameter sheet, expression sheet, **viseme chart**; second character if completed; G2 record.
2. **Viseme contract v1** documentation, channel registry, mapping tables (ARPAbet, Rhubarb, optional ARKit-52), contract tests.
3. **Voice system:** voice profiles, assignment config, pronunciation overrides, recorded-audio ingestion, per-line frozen audio library, audio QA reports, G5 record.
4. **Alignment module** and gold annotation set; timing statistics.
5. **Lip-sync system:** backend interface, default pipeline, versioned profile, Rhubarb adapter, Audio2Face-3D feasibility note, comparison report, decision.
6. **Expression system:** emotion vocabulary, delivery mapping, mixer.
7. **Timing resolution** module and rules; Command API v2; extended plan/digest.
8. **Talking shots:** preview videos with audio, final render frames, manifests, G6 record.
9. UI workspaces (§5.13); blind rating tool.
10. `tests/phase2_tests/`, `PHASE2_STATUS.md`, manual sign-offs, measurement evidence.
11. Licence records and attribution file; Phase 2 report; updated decision log; PRD change requests if any decision changed.

---

## 13. Decisions recorded (adopted defaults)

Changes before the relevant checkpoint go through the change-request process.

| Ref | Decision | Status |
|---|---|---|
| P2-D1 | Voice route evaluated across recorded, generated and hybrid; recorded audio first-class regardless; selection by blind listening + measures + licence. | Adopted (experiment-confirmed) |
| P2-D2 | Voice assignment, pronunciations, emotion vocabulary, delivery map and lip-sync profile live in project configuration; **screenplay syntax v1 is unchanged**. | Adopted |
| P2-D3 | 15-viseme inventory plus neutral state as the candidate contract; validated in X-02b. | Adopted (provisional) |
| P2-D4 | Default lip-sync = deterministic alignment-driven pipeline; Rhubarb and Audio2Face-3D compared behind the same interface. | Adopted (experiment-confirmed) |
| P2-D5 | Integer ms and ppm; frame conversion rule (round half up) fixed. | Adopted |
| P2-D6 | Pauses and expressions only from director-declared maps; no inference; unmapped parentheticals are reported. | Adopted (D-008) |
| P2-D7 | Shot with dialogue: declared duration too short is an error; missing duration is derived and labelled for approval. | Adopted |
| P2-D8 | Dual dialogue / overlapping speech unsupported in Phase 2 and reported. | Adopted |
| P2-D9 | Approved generated audio is frozen (Level C); regeneration is explicit and voids only the affected line's approval. | Adopted |
| P2-D10 | Dialogue audio stays local (no cloud TTS) in this phase. | Adopted (Q-03 default) |
| P2-D11 | One GPU-heavy job at a time on RP-LOCAL-A. | Adopted |
| P2-D12 | Hero is the Phase 1 character; the second character is Should, proxy retained if not done. | Adopted |
| P2-D13 | Blind-rating target ≥ 5 raters; fewer = indicative and requires explicit acceptance. | Adopted |
| P2-D14 | FFmpeg enters the pinned toolchain for audio measurement, processing and preview muxing only; editing remains Phase 4. | Adopted |

**Inputs used when available (not blockers):** recorded voice takes from the owner or a performer; additional listeners for blind sessions; RP-LOCAL-B announcement and OS; the owner's pronunciation preferences for names; any existing voice references (evaluated like other candidates).

---

## 14. Next steps (in order)

1. Record all outstanding Phase 0 and Phase 1 sign-offs against current hashes; confirm the D-018 record covers the final-render engine (P2-T01 adds measurements if needed).
2. **P2-T01** bootstrap; start **P2-T02/T03** (voice and aligner evaluation) early on a separate branch.
3. **P2-T04** line extraction; **P2-T05/T06/T07** voice profiles, audio QA, alignment; listening session → **C2-0**.
4. **P2-T08** rig and contract (X-02b) in parallel with **P2-T09** hero completion (X-02a); **C2-1**, **C2-2 (G2)**.
5. **P2-T11, T12** lip-sync default and backend comparison; **C2-4**.
6. **P2-T13, T14** expressions and timing; **P2-T15** command API v2; **P2-T16** talking-shot build, previews, final renders; **C2-3 (G5)**, **C2-5 (G6)**.
7. **P2-T17…T21** QA, UI, review, determinism and licences; **P2-T22** report and gate (**C2-6**).
8. Draft the **Phase 3 plan** (owned motion kit, retargeting, walks to anchors, sit/stand, pick-up, doors, single-timeline continuity validation, revision invalidation) from the PRD and the Phase 2 report.

---

## Appendix A — Candidate viseme inventory and ARPAbet mapping (to be validated in X-02b)

| Viseme | Typical mouth shape | ARPAbet phones |
|---|---|---|
| `VIS_SIL` | Rest / neutral | silence, pauses |
| `VIS_PP` | Lips pressed | P, B, M |
| `VIS_FF` | Lower lip to upper teeth | F, V |
| `VIS_TH` | Tongue between teeth | TH, DH |
| `VIS_DD` | Tongue tip to ridge | T, D |
| `VIS_KK` | Back-of-tongue contact, slightly open | K, G, NG |
| `VIS_CH` | Rounded, teeth near | CH, JH, SH, ZH |
| `VIS_SS` | Teeth close, lips spread | S, Z |
| `VIS_NN` | Tongue tip contact, lips relaxed | N, L |
| `VIS_RR` | Lips slightly rounded, tongue raised | R, ER |
| `VIS_AA` | Open | AA, AH |
| `VIS_E` | Mid-open, spread | EH, AE |
| `VIS_IH` | Narrow, spread | IH, IY, Y |
| `VIS_OH` | Rounded, open | AO |
| `VIS_OU` | Rounded, small | UW, UH, W |

Diphthongs expand into two segments with a profile-defined time split: AY → AA + IH; AW → AA + OU; EY → E + IH; OW → OH + OU; OY → OH + IH. `HH` inherits the following vowel's viseme. The table is a starting hypothesis built from common practice; X-02b may split, merge or rename visemes, and the result is frozen as contract v1.

## Appendix B — Data record sketches (shape, not final)

```json
{ "voice_profile": {
    "id": "VOICE_ARJUN_V1", "kind": "tts", "language": "en",
    "engine": {"id": "<engine>", "version": "<v>", "model_sha256": "…"},
    "voice": "<voice id>", "params": {"speed_ppm": 1000000}, "seed": 1,
    "sample_rate": 48000, "licence_record": "LIC-0107", "commercial_use": true,
    "status": "frozen", "approval_ref": "approvals/…" } }
```
```json
{ "alignment": {
    "line_id": "LN_SC001_SHOT002_001", "audio_sha256": "…", "transcript_sha256": "…",
    "aligner": {"id": "<aligner>", "version": "<v>", "model_sha256": "…", "dictionary_sha256": "…"},
    "words": [{"span": [0, 3], "start_ms": 120, "end_ms": 380}],
    "phones": [{"p": "Y", "start_ms": 120, "end_ms": 190, "word": 0}],
    "score": 0, "oov": [] } }
```
```json
{ "viseme_track": {
    "line_id": "LN_SC001_SHOT002_001", "profile": "lipsync_profile.v1", "alignment_sha256": "…",
    "segments": [{"start_ms": 100, "end_ms": 190, "viseme": "VIS_IH", "weight_ppm": 850000}] } }
```
```yaml
# scripted.project.yaml (Phase 2 sections; director-authored through ScriptIt forms)
voices:        { CHR_ARJUN: VOICE_ARJUN_V1 }
pronunciations:{ Arjun: "AA1 R JH UH0 N" }
emotions:      { angry: { brow_down_ppm: 700000, mouth_corner_down_ppm: 300000 } }
delivery_map:  { "(angrily)": { emotion: angry, weight_ppm: 800000 }, "(beat)": { pause_ms: 500 } }
lipsync_profile: lipsync_profile.v1
```
