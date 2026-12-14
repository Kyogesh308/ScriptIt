# ScriptIt & Scripted Phase 0

**Scripted** is a deterministic, local-first screenwriting-to-production pipeline. **ScriptIt** is the authoring desktop application (Tauri v2 + React + TypeScript) and the human interface for entering screenplay text, characters, locations, anchors, shots, and director intent.

## Repository Layout

- `src/` — ScriptIt React + TypeScript frontend (`model/`, `editor/`, `workspaces/`, `export/`, `storage/`, `styles/`)
- `src-tauri/` — Tauri v2 Rust backend (atomic folder-of-files storage, SQLite FTS5 index, Python engine JSON-RPC bridge)
- `engine/` — Scripted Phase 0 deterministic Python engine (`syntax/`, `ir/`, `compile/`, `validate/`, `report/`, `graph/`, `store/`, `registry/`, `toolchain/`, `cli.py`)
- `exports/` — Sample generated export bundles (including `NICKED` opening scenes)
- `docs/` — Architecture, PRD, UI guidelines, and syntax specifications

## Development

### Frontend (ScriptIt)
```powershell
npm install
npm run check   # TypeScript typecheck
npm test        # Vitest unit & conformance tests
npm run build   # Production Vite build
npm run dev     # Browser preview at http://localhost:1420
```

### Desktop App (Tauri)
Requires Rust + Visual Studio C++ Build Tools (`link.exe`):
```powershell
npm run tauri dev
npm run tauri build
```

### Phase 0 Python Engine (`engine/`)
```powershell
cd engine
uv sync --extra dev
uv run pytest
uv run scripted doctor
```
