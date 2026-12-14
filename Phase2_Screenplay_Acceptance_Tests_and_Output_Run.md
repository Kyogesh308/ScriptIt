# Scripted — Phase 2 Screenplay Acceptance Tests and Output Run (NICKED-refined.pdf)

| | |
|---|---|
| **Document** | Additional Phase 2 tests plus an end-to-end run on the owner's real screenplay |
| **Version** | 1.0 |
| **Date** | 14 December 2026 |
| **Audience** | The coding agent. Section 1 is the instruction block. |
| **Builds on** | `Scripted_Phase2_Hero_Character_and_Dialogue_Performance_Implementation_Plan.md`, `Phase1_Test_Plan_and_Agent_Instructions.md`, `Phase0_Test_Plan_and_Agent_Instructions.md` |
| **Note** | The author of this document has not read `NICKED-refined.pdf`. Every test below is therefore derived from the screenplay by the agent at run time. Nothing in this document assumes scene counts, character names or dialogue content. |

---

## 1. Instruction block for the coding agent

You are running a real-screenplay acceptance pass for Phases 0 to 2 of Scripted. Do the following in order. Do not ask the owner questions. Where a choice is needed, use the defaults recorded in this document and write the decision into the report.

1. **Reconcile the gate first (Section 2).** The Phase 2 plan defines 28 criteria (P2-V-01…P2-V-28). The last reported gate run shows 16/16. Produce `output/00_gate_reconciliation.md` mapping every one of the 28 plan criteria to a tracker entry, a test ID, or the status `NOT-IMPLEMENTED` with a reason. Do not hide unimplemented criteria. Fix cheap gaps, report the rest.
2. **Add the screenplay tests (Section 4)** under `tests/phase2_tests/screenplay/`. Register each in `tracker/criteria.yaml` as `P2-S<nn>` entries. Do not alter existing tests or thresholds to make new ones pass.
3. **Run the end-to-end pipeline (Section 5)** on `NICKED-refined.pdf` with the project as it stands, from the PDF through every Phase 2 stage that exists.
4. **Write all outputs to `output/` (Section 6)** in the layout given. Create the folder if absent. Never write outputs elsewhere.
5. **Write the performance report (Section 7)** to `output/REPORT.md`.
6. **Run the full gates again** (`npm run phase2:gate`, `make phase2-gate` if present) and append the results to the report. The new tests are additive and must not break the existing 86 tests.

**Rules that apply to everything below**
- No network, no LLM, no cloud services in any pipeline stage. A socket-block fixture must be active during the run.
- Never edit the screenplay text. If the pipeline cannot represent something, report it as a finding. Do not repair the text.
- Do not invent director decisions. Where the screenplay lacks a voice, delivery mapping, pronunciation or shot duration, use a **labelled DEFAULT or UNRESOLVED**, and list each in the report. For voices, the default is the project's chosen default voice profile (or a labelled proxy voice) and every line using it is marked `DEFAULT-VOICE`.
- Report failures plainly. A report that shows only passes will be treated as defective.
- Skipped, xfail or empty tests count as failed.
- Keep run artefacts deterministic: no timestamps inside hashed files. Timestamps may appear only in `REPORT.md` and `run_log.jsonl`.

---

## 2. Gate reconciliation (step 1 detail)

Produce a table with these columns: `plan criterion`, `title`, `tracker id`, `test ids`, `status` (PASS / FAIL / NOT-IMPLEMENTED / MANUAL-PENDING), `evidence file`, `note`.

Also record the Phase 1 and Phase 0 counts (for example the 27 Phase 0 and 24 Phase 1 numbering) and state which ID scheme the tracker uses, so IDs are unambiguous. If two criteria share an ID across phases, add a prefix scheme and list the mapping.

---

## 3. Fixtures derived from the screenplay

Create these once, under `tests/phase2_tests/fixtures/nicked/`, by running the project's own parser on the PDF-derived Fountain. Record the derivation command and hashes in `fixtures/nicked/MANIFEST.json`.

| Fixture | Content |
|---|---|
| `source.pdf.sha256` | Hash of the PDF as supplied |
| `screenplay.fountain` | The Fountain produced by the project's import path (as used by ScriptIt), unmodified after generation |
| `import_report.json` | Page count, element counts by type, any lines the import could not classify |
| `dialogue_lines.json` | Every dialogue line: speaker, text, parenthetical, source span, text hash, scene |
| `characters.json` | Speaker names exactly as they appear, with line counts |
| `scenes.json` | Scene headings, order, line counts, dialogue counts |
| `parentheticals.json` | The set of distinct parentheticals with counts |
| `names_for_pronunciation.json` | Words in dialogue that are not in the pronunciation lexicon (candidates for W-PRN-001) |

If the PDF import is lossy, say so in `import_report.json` and test against the imported Fountain. Do not mask the loss.

---

## 4. Additional tests (new)

IDs `P2-S01` to `P2-S16`. Each test lists what it proves. All are automated unless marked **[M]** (manual evidence).

### A. Source integrity

**P2-S01 PDF import fidelity.** Re-run the import twice in clean temp directories. Output Fountain must be byte-identical both times and equal to `fixtures/nicked/screenplay.fountain`. Page count in the report equals the PDF's real page count (read independently with a PDF library, not the importer). Control: a deliberately altered PDF produces a different hash.

**P2-S02 Dialogue completeness.** Independently extract all text following character cues from the PDF using a second, simple method (for example uppercase-cue heuristic on extracted text). Compare with `dialogue_lines.json`. Report any line present in one and not the other. Pass if the difference is zero, or every difference is explained in the report as an importer limitation and recorded in `import_report.json`.

**P2-S03 Dialogue byte identity across the pipeline.** For every dialogue line, the text must be byte-equal and hash-equal at: the Fountain, the Screenplay IR, the dialogue line record, the TTS request mapping, the alignment transcript, and the report. Zero exceptions. Control: change one byte in a copy of one record; the test must fail on exactly that line.

**P2-S04 Stable IDs across re-import.** Import, build, then re-import the unchanged PDF into the same project. All scene, character and line IDs must be unchanged and no new IDs created. Then insert a new dialogue line into a copy of the Fountain, rebuild, and confirm existing line IDs do not shift (ID ledger rule).

### B. Dialogue and voice

**P2-S05 Every line is accounted for.** Every dialogue line has exactly one of these states: `produced` (audio exists, frozen or candidate), `blocked` with a stated reason (unassigned voice, licence, missing shot assignment), or `skipped` with a stated reason. No line may be missing from the status table. Output `output/dialogue/line_status.csv`.

**P2-S06 Voice licence gating on real data.** Every voice profile and model used for the run has a cleared licence record. Temporarily mark one used voice's licence `unknown` in a copy of the registry: the build must block with VOI-001 and produce no audio for that voice. Control: restore, rebuild passes.

**P2-S07 Audio quality on real lines.** For every produced line: duration (integer ms), integrated loudness, true peak, noise floor in silences, clipping count, sample rate and format. Output `output/dialogue/audio_measurements.csv`. Pass if no E-AUD errors. Warnings are listed in the report with counts. Compute the worst and median loudness spread across the screenplay and flag inconsistent lines.

**P2-S08 Pronunciation findings.** List every dialogue word flagged W-PRN-001 and every proper name in the screenplay. Output `output/dialogue/pronunciation_findings.md` with the line IDs. Do not guess pronunciations. For the three most frequent flagged names, run one deterministic override experiment (add an override in a copy of the config) and show before and after alignment scores.

### C. Alignment and lip-sync

**P2-S09 Alignment over the whole screenplay.** Align every produced line. Report: percentage of lines with an alignment score above the threshold, OOV words, lines with W-ALN-002, and the timing monotonic and in-bounds checks. Output `output/alignment/alignment_summary.csv`. Pass if every line satisfies the monotonic and in-bounds checks; score failures are findings, not silent drops.

**P2-S10 Phone to viseme coverage on real phones.** Collect every phone produced by alignment across the screenplay. Every phone must map to a viseme or an explicit inherit rule. Output the phone frequency table to `output/lipsync/phone_coverage.csv`. Zero unmapped phones.

**P2-S11 Lip-sync invariants on every line.** For every viseme track produced, check automatically: (a) every word is covered (LS-005); (b) no mouth motion inside silences longer than the threshold (LS-002); (c) every bilabial onset reaches full weight at its onset frame (LS-004); (d) segment times are monotonic, non-overlapping per layer, and within the line duration; (e) no floats in the serialised track. Output `output/lipsync/invariants.csv` with one row per line and one column per invariant. Zero violations to pass.

**P2-S12 Determinism over the real screenplay.** Build the whole Phase 2 slice twice in separate clean directories with different working directories, locale and timezone settings, and shuffled input file order. Compare the hashes of: line records, alignments (from the cache keys, given frozen audio), viseme tracks, expression tracks, timing resolution, command plans, scene digests. All must be identical. Report any differing artefact by path. For audio generated by an ML engine, compare only the frozen approved audio hash, and state that generated audio is Level C.

### D. Timing, expressions, shots

**P2-S13 Timing resolution report.** For every shot containing dialogue, compute: declared duration, required duration (audio plus director pauses), derived duration if absent, and the status. Output `output/timing/timing_resolution.csv`. Count E-TIM-001, E-TIM-003 and `DERIVE-SHOT-DUR`. Overlapping or dual dialogue in the screenplay must be listed with its line IDs and reported as E-TIM-003, not silently serialised.

**P2-S14 Expression policy on real parentheticals.** Using `parentheticals.json`, show for each distinct parenthetical whether it is in the `delivery_map`, inert, or unmapped. Unmapped ones must raise W-DLV-001 and must produce zero expression keyframes. Verify by inspecting the expression tracks of lines that carry them. Pass requires zero expression keyframes originating from text that is not in the map. Output `output/expressions/delivery_coverage.md`.

### E. End-to-end build and render

**P2-S15 Scene build and digest on real shots.** For every scene with at least one shot, generate the Command Plan v2, run it in headless Blender, read back the scene digest, and compare with the expected digest (C-VER-001). Output per-scene results to `output/scenes/<scene_id>/digest_check.json`. Any scene that cannot be built must say why (for example missing anchors) and must appear in the report as BLOCKED, never omitted.

**P2-S16 Talking-shot previews with audio.** For every shot with approved or candidate dialogue audio, render a preview with muxed audio. Measure audio-to-video offset (LS-003), duration match between audio and video within one frame, and frame validity (count, size, non-black, no NaN). Output `output/previews/<shot_id>.mp4` and `output/previews/previews_summary.csv`. If the number of shots is large, render all shots in a scene selected by the following default rule: the first scene with dialogue, plus the scene with the most dialogue lines, plus the scene with the most distinct speakers. State which were chosen. All remaining shots are rendered at storyboard fidelity only and listed as `not-previewed` with the reason.

### Manual evidence

**P2-S17 [M] Owner viewing checklist.** The agent generates `output/OWNER_REVIEW.md` containing, for each previewed shot, the file path and a short checklist (lip-sync looks right / audio clear / expression appropriate / look matches the approved visual contract / notes). The agent does not fill in the checklist. It records the file as `PENDING-MANUAL` in the tracker.

---

## 5. End-to-end run (step 3 detail)

Run stage by stage and log each to `output/run_log.jsonl` (stage, start and end time, exit status, peak RAM and VRAM where measurable, artefact paths and hashes, warnings and errors).

| Stage | What to run | Expected result |
|---|---|---|
| 5.1 Import | PDF to Fountain in ScriptIt's import path; write fixtures | Fountain, import report |
| 5.2 Compile | Engine compile to Screenplay IR and Staging IR; validation; error catalogue output | IR files, findings list |
| 5.3 Readiness | G1 readiness report from the project; list every blocking finding and every `UNRESOLVED` item | Readiness table. Do **not** auto-approve G1 for the owner. Record `G1 pending owner approval` and proceed using a **clearly labelled run-only approval** that is stored in `output/` only and never written into the project's real approvals |
| 5.4 Environment and anchors | Bind anchors per the screenplay's director blocks and defaults; run G3 checks | Anchor report; blocked shots listed |
| 5.5 Characters | Build every speaking character: approved asset if it exists, otherwise a labelled proxy (QA-PRX-001) | Character status table |
| 5.6 Dialogue extraction | Dialogue line records | `dialogue_lines.json` |
| 5.7 Voice | Assign voices (defaults labelled), generate audio locally, freeze, measure | Audio plus measurements |
| 5.8 Alignment | Align all lines | Alignment files |
| 5.9 Lip-sync | Default backend; invariants checks | Tracks |
| 5.10 Expressions | Apply delivery map; list coverage | Tracks, coverage |
| 5.11 Timing | Resolve per-shot timing | Timing table |
| 5.12 Plan and build | Command Plan v2, Blender build, digest verify | Digest checks |
| 5.13 Storyboard | Storyboard panels for all shots | PNG panels |
| 5.14 Previews | Talking-shot previews per P2-S16 | MP4 files |
| 5.15 Render job | For the chosen sample shots, run the Render Job interface to completion on the local backend, then repeat with a forced interruption and resume; compare frame hashes | Render manifest, resume evidence |
| 5.16 Gates | Run Phase 0, Phase 1 and Phase 2 gates | Status files copied to `output/gates/` |

A stage that cannot run must be recorded as `NOT-RUN` with the exact reason and the first failing command output. Continue with later stages that do not depend on it.

---

## 6. Output folder layout (step 4 detail)

```
output/
├─ REPORT.md                      # Section 7
├─ OWNER_REVIEW.md                # viewing checklist (P2-S17)
├─ run_log.jsonl
├─ 00_gate_reconciliation.md
├─ source/                        # PDF hash, screenplay.fountain, import_report.json
├─ ir/                            # Screenplay IR, Staging IR, findings.json
├─ readiness/                     # G1 readiness table, UNRESOLVED list, run-only approval note
├─ dialogue/                      # dialogue_lines.json, line_status.csv, audio_measurements.csv,
│                                 # pronunciation_findings.md, audio/<line_id>.wav
├─ alignment/                     # alignment_summary.csv, per-line alignment JSON
├─ lipsync/                       # phone_coverage.csv, invariants.csv, per-line viseme tracks
├─ expressions/                   # delivery_coverage.md, expression tracks
├─ timing/                        # timing_resolution.csv
├─ characters/                    # character_status.md, sheets, viseme chart
├─ scenes/<scene_id>/             # command_plan.json, digest_check.json, storyboard panels
├─ previews/                      # <shot_id>.mp4, previews_summary.csv
├─ render_job/                    # manifest, resume evidence, frame hash comparison
├─ gates/                         # PHASE0/1/2 status files, test result summaries
└─ measurements/                  # timing, memory, VRAM per stage (CSV)
```

Audio files go in `output/dialogue/audio/`. Previews are MP4 (H.264, `-preset veryfast`). If the output is very large, keep the folder structure, include every CSV and JSON, and include previews for the scenes chosen under P2-S16.

Add `output/README.md` with a one-paragraph description of each folder and the order in which the owner should look at things: `REPORT.md`, `OWNER_REVIEW.md`, `previews/`, `characters/`, `dialogue/audio/`, `lipsync/invariants.csv`.

---

## 7. Performance report (step 5 detail)

Write `output/REPORT.md` with the sections below. Use tables. Be specific with numbers and quote file paths for evidence.

1. **Executive verdict** (five sentences at most): how far the project got on the real screenplay, what worked, what failed, and what blocks the owner from reviewing a full scene.
2. **Run context:** repository commit hashes, toolchain pins (Blender, FFmpeg, voice engine, aligner), resource profile used, total wall-clock time, peak RAM and VRAM.
3. **Screenplay profile:** pages, scenes, shots (declared by director blocks vs derived), characters, dialogue lines, distinct parentheticals, words, estimated dialogue duration (measured from audio).
4. **Stage results table:** each stage in Section 5 with status (PASS / PARTIAL / FAIL / NOT-RUN), counts, duration, and the most important finding.
5. **Test results:** every P2-S test with PASS / FAIL / MANUAL-PENDING and the evidence path. Plus the reconciled criteria table summary (counts by status).
6. **Fidelity findings:** anything the pipeline altered, dropped, or could not represent; importer limitations; unclassified elements.
7. **What the pipeline invented:** every `DEFAULT`, `DERIVED` and proxy item used in the run, with counts and where each is used. Zero silent invention is the standard; list each labelled one.
8. **Quality measurements:** audio loudness spread, alignment score distribution, lip-sync invariant results, AV offsets, preview frame validity.
9. **Performance measurements:** time per line for TTS, alignment and lip-sync; time per frame for previews; render throughput; peak memory by stage; comparison with the Phase 1 benchmark budgets.
10. **Determinism result** (P2-S12), with any differing artefacts.
11. **Defects found** (severity, reproduction command, suspected component). Include defects in the tests themselves.
12. **Scorecard.** Give a 0 to 5 score with one-line justification for each: source fidelity, dialogue integrity, voice quality, alignment, lip-sync, expressions policy, timing, scene build, preview quality, render robustness, determinism, UI readiness, licence hygiene, honesty of reporting. State how each score was derived. Do not inflate. A score of 5 requires measured evidence.
13. **Blockers for the owner's review** and what the owner needs to supply, if anything (for example voice takes, pronunciations, delivery mappings, shot durations).
14. **Recommended fixes in priority order** (P0 to P3), each a concrete task a coding agent can pick up.
15. **Appendix:** commands run, environment dump, hashes.

---

## 8. Completion requirements for this pass

This pass is complete only when all of the following hold:
1. `output/` exists with the layout above and `REPORT.md` with every section filled.
2. `00_gate_reconciliation.md` accounts for all 28 plan criteria.
3. P2-S01 to P2-S16 are implemented and registered in the tracker. Each has a recorded PASS, FAIL or BLOCKED with evidence. P2-S17 is `PENDING-MANUAL`.
4. Existing tests still pass (existing 86 unit tests and the three gates), or any regression is reported as a defect with the cause.
5. Nothing under `output/` was produced by hand. Every artefact is reproducible from the commands in the report appendix.
6. No file in the project's real approvals store was changed by this run.

**Hold conditions for the report** (a failing one must be at the top of the executive verdict): P2-S03 (dialogue byte identity), P2-S12 (determinism), P2-S06 (licence gating), P2-S14 (expression policy), and any use of network or an LLM in the pipeline.

---

## 9. Decisions recorded for this pass

| Ref | Decision |
|---|---|
| S-D1 | Tests are derived from the screenplay at run time; no content assumptions are hard-coded. |
| S-D2 | Run-only approvals are used so the pipeline can proceed without altering the owner's real approvals; they are labelled and kept in `output/`. |
| S-D3 | Voices without an owner assignment use a labelled default or proxy voice; every such line is marked `DEFAULT-VOICE`. |
| S-D4 | Previews are rendered for a rule-based subset of scenes (first with dialogue, most dialogue lines, most distinct speakers); other shots are storyboard-only and listed. |
| S-D5 | Unrepresentable screenplay content is reported as a finding and never repaired in the text. |
| S-D6 | The gate count mismatch (16 reported vs 28 planned criteria) is resolved by reconciliation, not by editing the plan. |
