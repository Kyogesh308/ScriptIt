# Scripted Director-Block & Fountain Syntax Specification v1

- **Status:** v1.0 (frozen for Phase 0)
- **Carrier:** Standard Fountain (`UTF-8`, `LF` newlines). Director blocks are encoded inside Fountain `[[...]]` notes so third-party Fountain tools treat them as non-printing notes.

## Rules & Constraints
1. **No blank lines** inside any `[[@...]]` block (Fountain separates elements at blank lines).
2. **No `]]`** inside any field value inside a block.
3. **Restricted YAML subset:** All scalars are strings (except explicit integer fields like `lens_mm` and `duration_ms`); duplicate keys are `E-SYN-003` errors; YAML anchors/aliases/tags are `E-SYN-002` errors; unterminated `[[` is `E-SYN-001`.
4. **Element-to-shot binding:** Fountain elements (`action`, `character`, `dialogue`, `parenthetical`) following a `[[@shot ...]]` block belong to that shot until the next `[[@shot ...]]` or scene heading. Elements before the first `@shot` in a scene are reported as `W-UNA-001` (unassigned).

## Block Kinds
- `[[@meta ... ]]`: `version`, `syntax_version`, `reference_frame`, `strict_mode`
- `[[@character CHR_... ]]`: `name` (required), `cues`, `appearance`, `attire_default`, `voice_note`
- `[[@attire ATT_... ]]`: `character` (required), `description` (required)
- `[[@location LOC_... ]]`: `name` (required), `int_ext`, `description` (required), `anchors` (required, `[a-z][a-z0-9_]*`)
- `[[@object OBJ_... ]]`: `name` (required), `category`, `description` (required)
- `[[@scene SC### ]]`: `number`, `status`, `intent` (informational)
- `[[@shot SHOT_### ]]`: `scene` (required), `location`, `location_uid`, `storyboard` (required), `named_anchors`, `relations` (each requires `frame`), `camera` (`size`, `angle`, `movement`, `lens_mm`), `blocking`, `lighting`, `sound`, `composition`, `duration_ms`, `transition_out`
- `[[@note ... ]]`: Informational director note attached to preceding element
