# Product Requirements — Version 1

## Core user flow

1. Launch ScriptIt and choose or create a local profile.
2. Create or open a project.
3. Write in the Screenplay or Story workspace.
4. Add structured context (characters, director notes, timeline, research) without leaving the project.
5. Auto-save locally; export, back up, or optionally email a dated draft.

## Functional requirements

### Local profiles and projects

- Support multiple local profiles on one Windows installation.
- A profile has a display name and email address; neither is a remote account.
- Projects belong to one profile and include title, author credit, genre, logline, created and updated dates.
- Dashboard shows a profile's projects, recent activity, and create/open actions.

### Screenplay workspace

- Provide a dedicated screenplay editor with scene headings, action, character, dialogue, parentheticals and transitions.
- Add/reorder scenes; assign scene numbers.
- Offer keyboard shortcuts and an element-type selector.
- Offer screenplay fonts: Courier Prime (default), Courier New, IBM Plex Mono, JetBrains Mono and Times New Roman.
- Preserve semantic screenplay blocks rather than storing only a formatted text blob.
- Show word count, scene count and save state.

### Story and Story Bible

- Story is a free-form rich/plain writing area for nonlinear prose and ideas.
- Story Bible offers structured free-form entries for plot, world, themes, symbolism, research and general notes.
- Entries support title, body, tags and links to scenes where manually selected.

### Characters

- List, search, create, edit and archive characters.
- Character records include name, role, traits, backstory, goals, fears, arc, speech pattern, relationships, motifs and notes.
- Character names feed the custom spelling dictionary.

### Director notes and timeline

- Attach director notes to a scene: tone, pacing, direction, metaphor, camera, lighting, music and production notes.
- Maintain timeline events with a label, narrative order, story date/free-form time and related scene(s).

### Writing experience

- Normal mode: navigation sidebar, main editor, optional contextual inspector and unobtrusive status bar.
- Immersive mode: full-window editor with a compact, auto-hiding top command strip.
- Terminal-inspired black/near-black canvas and green type; a legible high-contrast alternative must be available.
- Autosave after a short edit debounce and on workspace transitions. Never show a false “saved” status.
- Spell checking should flag misspellings and must not alter text silently. Allow project dictionary additions and ignored words.

### Export, backup and email

- Export project data as `.scriptit` (portable JSON archive) and screenplay as plain text and PDF. Markdown export is a desirable stretch goal.
- Create an on-demand full local backup archive for all profiles/projects.
- Optional authorship email creates an auditable record: project title, draft timestamp, version/hash and screenplay attachment or body.
- Email requires a configured Resend-compatible server endpoint; API secrets never ship in the executable.
- Before sending, show recipient, included content and a clear confirmation.

### Settings

- Profile management, font and size, theme/contrast, autosave behavior, local backup location and email endpoint configuration.

## Acceptance criteria

Version 1 is ready for a personal daily-use beta when a writer can create multiple local profiles, draft and reopen a multi-scene screenplay, maintain characters and supporting notes, restart the app without lost work, export a usable screenplay PDF, and create/restore a local backup.
