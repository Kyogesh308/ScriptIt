# UI Guidelines

## Application shell

```text
┌ Project / profile ┬──────────────── Main workspace ────────────────┬ Inspector ┐
│ Dashboard         │ Breadcrumb + command bar                       │ Contextual│
│ Screenplay        │                                                 │ details   │
│ Story             │                 Editor                          │           │
│ Characters        │                                                 │           │
│ Story Bible       │                                                 │           │
│ Timeline          ├─────────────────────────────────────────────────┴───────────┤
│ Exports           │ Words · Scene · Saved locally · keyboard shortcuts          │
└───────────────────┴─────────────────────────────────────────────────────────────┘
```

## Navigation

The sidebar lists modules, not features. It can collapse. A project switcher remains accessible at the top. The inspector opens only when the current module has useful context; it should not consume space merely to look “professional.”

## Editor

- Screenplay has a centered page-like writing column in normal mode.
- Element type changes should be keyboard-accessible and discoverable from a small command strip.
- Scene navigation must be one action away.
- No modal interrupts while typing, except clear data-loss or send-email confirmation.

## Immersive mode

Fullscreen/immersive mode hides sidebar, inspector and status clutter. It retains a thin top strip showing project, save state, word count, exit control and a command menu. The strip appears on pointer movement or keyboard focus and otherwise fades unobtrusively.

## Keyboard baseline

| Shortcut | Action |
|---|---|
| Ctrl+N | New project or item in current context |
| Ctrl+S | Save immediately |
| Ctrl+P | Command palette / quick open |
| Ctrl+F | Search current document |
| Ctrl+Shift+F | Search project |
| Ctrl+E | Export current project |
| F11 | Toggle immersive mode |
| Ctrl+/ | Show keyboard shortcuts |

## Accessibility

All functions work with a keyboard. Respect Windows text scaling, screen readers, reduced-motion preferences and high-contrast requirements. Never make a green-on-black theme the only available presentation.
