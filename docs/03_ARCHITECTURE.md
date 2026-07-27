# Technical Architecture

## Decision

Build a genuine Windows desktop application with **Tauri v2**, **React**, and **TypeScript**. Tauri packages an installable Windows executable while using a native Rust host rather than an Electron runtime. It is a Windows app, not a browser-only deployment.

## Layers

```text
React + TypeScript UI
        |
Tauri commands / events
        |
Rust application services
        |
SQLite database + local project files
```

## Recommended implementation choices

- UI: React, TypeScript, Vite, CSS variables and component-local styles.
- Desktop host: Tauri v2 + Rust.
- Database: SQLite stored in the app-data directory, accessed through Rust migrations and a typed repository layer.
- Editor: a custom structured editor built on a ProseMirror-family framework (Tiptap) rather than Monaco. Screenplay element semantics and print pagination are more important than code-editor features.
- PDF: generate from a controlled screenplay layout in Rust or a dedicated HTML-to-PDF pipeline; verify visual output in tests.
- Native spell check: use an offline dictionary engine behind Rust commands; do not depend on a paid online grammar API.
- Backups: versioned ZIP archives containing JSON data and optional attachments.

## Email architecture

Resend API keys are secrets and cannot safely be embedded in a sellable desktop executable. ScriptIt must not call Resend directly with a production secret.

```text
ScriptIt desktop app -- authenticated request --> owner-controlled email service --> Resend API
```

For early personal development, a locally configured endpoint is acceptable. Before public sale, operate a minimal backend that rate-limits requests, authenticates licenses/users, limits recipients and stores no screenplay content beyond delivery needs. “Thousands of thousands” of emails to a single address is not a product requirement and risks abuse/provider suspension; Version 1 limits authorship mail to writer-controlled recipients.

## Data ownership

- Database and exports remain on the user's machine by default.
- No analytics by default.
- Attachments remain local unless explicitly exported or emailed.
- Every schema migration must be reversible or backed up first.

## Security baseline

- Store endpoint credentials via OS credential storage when possible, not plaintext database fields.
- Validate export paths and archive contents.
- Require explicit confirmation for email and destructive project actions.
- Use a signed installer/release process before commercial distribution.
