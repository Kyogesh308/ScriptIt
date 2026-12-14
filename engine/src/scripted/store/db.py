from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


class StateStore:
    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS projects (
              id TEXT PRIMARY KEY,
              title TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS source_versions (
              id TEXT PRIMARY KEY,
              sha256 TEXT NOT NULL,
              bytes INTEGER NOT NULL,
              ingested_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS id_ledger (
              id TEXT PRIMARY KEY,
              kind TEXT NOT NULL,
              status TEXT NOT NULL,
              first_seen_version TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS nodes (
              hash TEXT PRIMARY KEY,
              kind TEXT NOT NULL,
              schema_version TEXT NOT NULL,
              payload_ref TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS node_inputs (
              node_hash TEXT NOT NULL,
              input_hash TEXT NOT NULL,
              PRIMARY KEY (node_hash, input_hash)
            );
            CREATE TABLE IF NOT EXISTS findings (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              node_hash TEXT NOT NULL,
              code TEXT NOT NULL,
              severity TEXT NOT NULL,
              span_json TEXT NOT NULL,
              message TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS approvals (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              gate TEXT NOT NULL,
              node_hash TEXT NOT NULL,
              status TEXT NOT NULL,
              by_user TEXT NOT NULL,
              at TEXT NOT NULL,
              note TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS events (
              seq INTEGER PRIMARY KEY AUTOINCREMENT,
              ts TEXT NOT NULL,
              kind TEXT NOT NULL,
              payload TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS licence_records (
              asset_id TEXT PRIMARY KEY,
              kind TEXT NOT NULL,
              spdx TEXT NOT NULL,
              commercial_use TEXT NOT NULL,
              status TEXT NOT NULL,
              payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS toolchain_fingerprints (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              ts TEXT NOT NULL,
              payload_json TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def log_event(self, kind: str, payload: dict[str, Any]) -> None:
        self.conn.execute(
            "INSERT INTO events (ts, kind, payload) VALUES (?, ?, ?)",
            (_utc_now(), kind, json.dumps(payload, sort_keys=True)),
        )
        self.conn.commit()

    def record_source_version(self, version_id: str, sha256: str, byte_length: int) -> None:
        self.conn.execute(
            "INSERT OR IGNORE INTO source_versions (id, sha256, bytes, ingested_at) VALUES (?, ?, ?, ?)",
            (version_id, sha256, byte_length, _utc_now()),
        )
        self.log_event("ingest", {"version_id": version_id, "sha256": sha256})

    def record_approval(self, gate: str, node_hash: str, by_user: str, note: str = "") -> None:
        self.conn.execute(
            "INSERT INTO approvals (gate, node_hash, status, by_user, at, note) VALUES (?, ?, 'approved', ?, ?, ?)",
            (gate, node_hash, by_user, _utc_now(), note),
        )
        self.log_event("approve", {"gate": gate, "node_hash": node_hash, "by": by_user})

    def void_stale_approvals(self, current_node_hash: str) -> int:
        cur = self.conn.execute(
            "UPDATE approvals SET status = 'void' WHERE status = 'approved' AND node_hash != ?",
            (current_node_hash,),
        )
        self.conn.commit()
        return cur.rowcount

    def get_latest_approval(self, gate: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT gate, node_hash, status, by_user, at, note FROM approvals WHERE gate = ? ORDER BY id DESC LIMIT 1",
            (gate,),
        ).fetchone()
        return dict(row) if row else None
