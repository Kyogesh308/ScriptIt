The TTS run is voicing non-dialogue text. 592 speaker cues produced 1,574 "dialogue lines".
1. Add a test (P2-S18) that checks element-type purity: every produced line must be a dialogue
   element that directly follows a character cue (with optional parenthetical). Fail on any line
   that is an action, scene heading, transition, page number, or character cue itself.
2. Add an exclusion check to P2-S02: report extras (in dialogue_lines.json but not in an
   independent cue-following extraction), not only missing lines. Show the failing run on the
   current output first.
3. Add an `element_type`, `cue_id` and `source_page` column to line_status.csv, and a per-speaker
   line count table next to characters.json so I can compare against the 592 cues.
4. Fix the import/extraction so only dialogue is voiced. Do not edit the screenplay text.
   Wrapped PDF lines belonging to one speech must be joined into one line record (one cue ->
   one or more dialogue lines, joined only across line wraps within the same speech).
5. Regenerate. Delete the previous audio from output/dialogue/audio/ first, so stale files from the
   over-extracted run cannot remain. Report old vs new line counts, total audio duration,
   and which of the 33 blocked lines were non-dialogue.
6. Keep the Level C rule: do not reuse audio hashes from the old run unless the text is
   byte-identical to a true dialogue line.