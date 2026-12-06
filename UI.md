## Design and UI Implementation Instructions

Implement the following visual design as the **adopted default (D-E)**, not as an open design question.

### 1. Overall Design Direction
- Use a neutral, quiet, professional editing-suite/IDE aesthetic.
- Retain terminal green only as an accent, alongside monospace typography and keyboard-first interactions.
- Avoid green-tinted backgrounds, retro-terminal styling, glow effects and scanlines.
- Keep the interface calm, dense, flat and professional.
- Use flat panels with 1 px borders and functional transitions lasting 120–180 ms.

### 2. Typography
- Use monospace typography for screenplay text, IDs (e.g. `SHOT_002`, `LOC_CLASSROOM`) and engine codes (e.g. `E-ANC-001`).
- Use a clean sans-serif for all other interface text.

### 3. Themes and Colour Tokens

**Dark theme — default**

| Token | Hex | Usage |
|---|---|---|
| Background | `#121315` | App canvas |
| Panel | `#1A1C1F` | Sidebars, cards, drawers |
| Text | `#E6E7E9` | Primary text |
| Muted | `#9A9FA7` | Secondary text |
| Accent | `#3DDC84` | Focus, active items, cursor |
| Warning | `#F2B04A` | Missing or stale information |
| Error | `#F06B6B` | Blocking findings |
| Info | `#6AA9FF` | Derived or default values |

**Light theme — supported alternative**

| Token | Hex | Usage |
|---|---|---|
| Background | `#F6F5F2` | App canvas |
| Panel | `#FFFFFF` | Panels and cards |
| Text | `#1B1D20` | Primary text |
| Muted | `#5C626B` | Secondary text |
| Accent | `#0F7B45` | Focus and active items |
| Warning | `#8A5A00` | Missing or stale information |
| Error | `#B3261E` | Blocking findings |
| Info | `#1F5FBF` | Derived or default values |

Ensure normal text meets **WCAG AA contrast requirements (minimum 4.5:1)**. Validate contrast against the actual component backgrounds, not just the app canvas.

### 4. Screenplay Writing Page
- Always render the screenplay on an off-white page (`#FBFAF7`) with dark text (`#1B1D20`) in Courier Prime, regardless of the selected application theme.
- Ensure the writing appearance matches the exported screenplay and PDF output.
- Provide an optional **Dark Page** toggle for night writing.

### 5. Pipeline Provenance and Status Colours

Use consistent visual indicators for pipeline data provenance:

- **You entered this:** Neutral styling; no badge.
- **Derived:** Information blue.
- **Default applied:** Warning amber.
- **Unresolved or missing:** Error red.
- **Approved:** Accent green.
- **Stale after an edit:** Amber with an explicit "Stale" label.

Every status must include a text label or icon alongside its colour. Never communicate status through colour alone.

### 6. Application Layout
Use a three-pane editing layout:

- **Left pane:** Navigator for scenes and entities.
- **Centre pane:** Page-like screenplay editor.
- **Right pane:** Drawer containing direction, shot and related fields.
- **Status bar:** A slim bar showing save state and pipeline readiness.

Ensure the layout remains usable and responsive across supported screen sizes.

### 7. Later Pipeline Stages
- Use a neutral mid-grey surround for storyboard and render workspaces.
- Keep image and video viewing areas colour-neutral to support accurate visual judgement.
- Maintain consistent design language across all pipeline stages.

### 8. Implementation Requirements
- Implement the design through centralised design tokens, specifically **T-14 and T-18**.
- Maintain a single token source that drives the appearance of every pipeline stage.
- Avoid hardcoding colours or theme-specific values independently across components.
- Ensure themes, typography, status indicators, panels and workspace styling remain consistent throughout the application.

### 9. Scope and Planning
- Treat this as an approved design direction, not a proposal requiring further design decisions.
- This design has not yet been implemented or added to the plan document.
- Do not assume it is already built.
- Incorporate it into the implementation plan as a formal design requirement before implementation.