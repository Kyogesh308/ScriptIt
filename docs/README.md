# ScriptIt

**Every story starts here.**

ScriptIt is an offline-first Windows writing studio for screenwriters who want to own their work and their workflow. It combines a focused screenplay editor with structured story development tools, packaged as a native Windows application.

## Product status

The Version 1 foundation is in place: a React/Tauri application shell, terminal-inspired screenplay workspace, local autosave demonstration, and SQLite initialization for local profile/project data. The remaining machine prerequisite for native packaging is the Rust toolchain.

## Run locally

1. Install the stable Rust toolchain from [rustup.rs](https://rustup.rs/).
2. Run `npm.cmd install`.
3. Run `npm.cmd run tauri dev` to launch the Windows app.
4. Run `npm.cmd run tauri build` to create an installer once the app is ready for packaging.

## Documentation

Read the documents in order:

1. [Vision](docs/01_VISION.md)
2. [Version 1 product requirements](docs/02_PRD.md)
3. [Architecture](docs/03_ARCHITECTURE.md)
4. [Database design](docs/04_DATABASE.md)
5. [Design system](docs/05_DESIGN_SYSTEM.md)
6. [UI guidelines](docs/06_UI_GUIDELINES.md)
7. [Roadmap](docs/07_ROADMAP.md)
8. [Future AI](docs/08_AI.md)
9. [Knowledge graph](docs/09_KNOWLEDGE_GRAPH.md)

## Product principle

ScriptIt protects the writer's attention and ownership. It should help a writer finish a better story; it must never take authorship away from them.
