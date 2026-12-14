#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use rusqlite::Connection;
use serde::{Deserialize, Serialize};
use std::fs::{self, File};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tauri::{Manager, State};

struct AppDatabase {
    db_path: PathBuf,
    data_dir: PathBuf,
}

#[derive(Serialize, Deserialize)]
struct EngineResponse {
    installed: bool,
    ok: bool,
    payload: serde_json::Value,
    message: String,
}

fn atomic_write_str(path: &Path, content: &str) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }
    let tmp_path = path.with_extension("tmp");
    {
        let mut file = File::create(&tmp_path).map_err(|e| e.to_string())?;
        file.write_all(content.as_bytes()).map_err(|e| e.to_string())?;
        file.sync_all().map_err(|e| e.to_string())?;
    }
    fs::rename(&tmp_path, path).map_err(|e| e.to_string())
}

fn initialise_database(path: &Path) -> Result<(), String> {
    let connection = Connection::open(path).map_err(|error| error.to_string())?;
    connection
        .execute_batch(
            "PRAGMA journal_mode = WAL;
        CREATE TABLE IF NOT EXISTS app_metadata (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL);
        INSERT OR IGNORE INTO app_metadata (key, value) VALUES ('schema_version', '3');
        CREATE TABLE IF NOT EXISTS profiles (
          id TEXT PRIMARY KEY NOT NULL, display_name TEXT NOT NULL, email TEXT NOT NULL DEFAULT '',
          default_credit TEXT NOT NULL DEFAULT 'Written by',
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS projects (
          id TEXT PRIMARY KEY NOT NULL, profile_id TEXT NOT NULL, title TEXT NOT NULL,
          author_credit TEXT NOT NULL DEFAULT '', genre TEXT NOT NULL DEFAULT '', logline TEXT NOT NULL DEFAULT '',
          status TEXT NOT NULL DEFAULT 'active', updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_entries USING fts5(
          project_uid UNINDEXED,
          scene_uid UNINDEXED,
          kind UNINDEXED,
          title,
          body
        );",
        )
        .map_err(|error| error.to_string())
}

#[tauri::command]
fn database_status(database: State<'_, AppDatabase>) -> Result<String, String> {
    let connection = Connection::open(&database.db_path).map_err(|error| error.to_string())?;
    connection
        .query_row(
            "SELECT value FROM app_metadata WHERE key = 'schema_version'",
            [],
            |row| row.get(0),
        )
        .map_err(|error| error.to_string())
}

#[tauri::command]
fn save_workspace_state(
    database: State<'_, AppDatabase>,
    profile_json: String,
    settings_json: String,
    projects_json: Vec<(String, String)>,
) -> Result<(), String> {
    let root = database.data_dir.join("workspace");
    atomic_write_str(&root.join("author_profile.json"), &profile_json)?;
    atomic_write_str(&root.join("settings.json"), &settings_json)?;

    let projects_dir = root.join("projects");
    fs::create_dir_all(&projects_dir).map_err(|e| e.to_string())?;

    let conn = Connection::open(&database.db_path).map_err(|e| e.to_string())?;
    for (project_uid, project_json) in projects_json {
        let project_dir = projects_dir.join(&project_uid);
        fs::create_dir_all(&project_dir).map_err(|e| e.to_string())?;
        atomic_write_str(&project_dir.join("project.json"), &project_json)?;

        if let Ok(val) = serde_json::from_str::<serde_json::Value>(&project_json) {
            // Also write canonical per-entity files for folder-of-files contract (D-B)
            let scenes_dir = project_dir.join("scenes");
            fs::create_dir_all(&scenes_dir).map_err(|e| e.to_string())?;
            if let Some(scenes) = val.get("scenes").and_then(|s| s.as_array()) {
                for sc in scenes {
                    if let Some(suid) = sc.get("uid").and_then(|u| u.as_str()) {
                        let s_str = serde_json::to_string_pretty(sc).unwrap_or_default();
                        let _ = atomic_write_str(&scenes_dir.join(format!("{suid}.json")), &s_str);
                    }
                }
            }

            let title = val.get("title").and_then(|v| v.as_str()).unwrap_or("Untitled");
            let author = val.get("author").and_then(|v| v.as_str()).unwrap_or("");
            let genre = val.get("genre").and_then(|v| v.as_str()).unwrap_or("");
            let logline = val.get("logline").and_then(|v| v.as_str()).unwrap_or("");
            let updated_at = val.get("updatedAt").and_then(|v| v.as_str()).unwrap_or("");

            let _ = conn.execute(
                "INSERT OR REPLACE INTO projects (id, profile_id, title, author_credit, genre, logline, status, updated_at)
                 VALUES (?1, 'local', ?2, ?3, ?4, ?5, 'active', ?6)",
                rusqlite::params![project_uid, title, author, genre, logline, updated_at],
            );

            let _ = conn.execute(
                "DELETE FROM fts_entries WHERE project_uid = ?1",
                rusqlite::params![project_uid],
            );
            if let Some(story) = val.get("story").and_then(|v| v.as_str()) {
                let _ = conn.execute(
                    "INSERT INTO fts_entries (project_uid, scene_uid, kind, title, body) VALUES (?1, '', 'story', ?2, ?3)",
                    rusqlite::params![project_uid, title, story],
                );
            }
        }
    }
    Ok(())
}

#[tauri::command]
fn load_workspace_state(database: State<'_, AppDatabase>) -> Result<serde_json::Value, String> {
    let root = database.data_dir.join("workspace");
    let profile_path = root.join("author_profile.json");
    let settings_path = root.join("settings.json");
    let projects_dir = root.join("projects");

    let profile: Option<serde_json::Value> = fs::read_to_string(&profile_path)
        .ok()
        .and_then(|s| serde_json::from_str(&s).ok());
    let settings: Option<serde_json::Value> = fs::read_to_string(&settings_path)
        .ok()
        .and_then(|s| serde_json::from_str(&s).ok());

    let mut projects: Vec<serde_json::Value> = Vec::new();
    if projects_dir.exists() {
        if let Ok(entries) = fs::read_dir(&projects_dir) {
            for entry in entries.flatten() {
                let pfile = entry.path().join("project.json");
                if pfile.exists() {
                    if let Ok(raw) = fs::read_to_string(&pfile) {
                        if let Ok(val) = serde_json::from_str::<serde_json::Value>(&raw) {
                            projects.push(val);
                        }
                    }
                }
            }
        }
    }

    Ok(serde_json::json!({
        "profile": profile,
        "settings": settings,
        "projects": projects,
    }))
}

#[tauri::command]
fn create_pre_restore_snapshot(
    database: State<'_, AppDatabase>,
    snapshot_json: String,
) -> Result<String, String> {
    let backups_dir = database.data_dir.join("backups");
    fs::create_dir_all(&backups_dir).map_err(|e| e.to_string())?;
    let ts = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0);
    let path = backups_dir.join(format!("pre-restore-{ts}.json"));
    atomic_write_str(&path, &snapshot_json)?;
    Ok(path.to_string_lossy().to_string())
}

#[tauri::command]
fn run_engine_rpc(method: String, params: serde_json::Value) -> EngineResponse {
    let req = serde_json::json!({
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params
    });

    let local_venv_py = PathBuf::from("../engine/.venv/Scripts/python.exe");
    let child = if local_venv_py.exists() {
        Command::new(local_venv_py)
            .args(["-m", "scripted.cli", "rpc"])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
    } else {
        Command::new("scripted")
            .arg("rpc")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
    };

    match child {
        Err(_) => EngineResponse {
            installed: false,
            ok: false,
            payload: serde_json::Value::Null,
            message: "Scripted engine ('scripted') is not installed on PATH. Standalone features remain active.".to_string(),
        },
        Ok(mut proc) => {
            if let Some(mut stdin) = proc.stdin.take() {
                let _ = writeln!(stdin, "{}", req);
            }
            match proc.wait_with_output() {
                Ok(out) if out.status.success() => {
                    let stdout = String::from_utf8_lossy(&out.stdout);
                    let parsed = serde_json::from_str(&stdout).unwrap_or(serde_json::Value::String(stdout.to_string()));
                    EngineResponse {
                        installed: true,
                        ok: true,
                        payload: parsed,
                        message: "Engine command completed.".to_string(),
                    }
                }
                Ok(out) => EngineResponse {
                    installed: true,
                    ok: false,
                    payload: serde_json::Value::Null,
                    message: String::from_utf8_lossy(&out.stderr).to_string(),
                },
                Err(e) => EngineResponse {
                    installed: true,
                    ok: false,
                    payload: serde_json::Value::Null,
                    message: e.to_string(),
                },
            }
        }
    }
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let data_dir = app.path().app_data_dir()?;
            fs::create_dir_all(&data_dir)?;
            let database_path = data_dir.join("scriptit.sqlite3");
            initialise_database(&database_path).map_err(std::io::Error::other)?;
            app.manage(AppDatabase {
                db_path: database_path,
                data_dir,
            });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            database_status,
            save_workspace_state,
            load_workspace_state,
            create_pre_restore_snapshot,
            run_engine_rpc
        ])
        .run(tauri::generate_context!())
        .expect("error while running ScriptIt");
}
