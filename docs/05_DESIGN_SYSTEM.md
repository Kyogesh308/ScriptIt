# Design System

## Direction

ScriptIt should evoke a confident writing terminal, not a parody of one. The interface is calm, restrained and readable for long sessions.

## Tokens

| Token | Value | Use |
|---|---:|---|
| Canvas | `#080B08` | App background |
| Surface | `#0E140E` | Panels and menus |
| Border | `#29402B` | Subtle separation |
| Text | `#B9FFC8` | Primary text |
| Muted | `#78A882` | Secondary information |
| Accent | `#2DFF66` | Focus, active controls, cursor |
| Amber | `#FFB000` | Warnings / unsaved state |
| Danger | `#FF6B6B` | Destructive actions |

## Typography

- UI: IBM Plex Mono or a system monospace fallback.
- Screenplay default: Courier Prime at a comfortable print-like size.
- Allow the Version 1 font choices specified in the PRD.
- Keep minimum body contrast at WCAG AA; terminal green must never be the only status signal.

## Interaction rules

- Use text labels with concise keyboard hints; avoid icon-only primary actions.
- Focus states are highly visible.
- Animations are short (120–180 ms), functional and removable through reduced-motion settings.
- Notifications are quiet and specific: “Saved locally 14:32”, not generic success toasts.
- Do not use CRT flicker or scanlines by default. They may be optional cosmetic settings.
