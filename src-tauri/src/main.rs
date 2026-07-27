#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use rusqlite::Connection;
use std::fs;
use tauri::{Manager, State};

struct AppDatabase { path: std::path::PathBuf }

#[tauri::command]
fn database_status(database: State<'_, AppDatabase>) -> Result<String, String> {
    let connection = Connection::open(&database.path).map_err(|error| error.to_string())?;
    connection.query_row("SELECT value FROM app_metadata WHERE key = 'schema_version'", [], |row| row.get(0)).map_err(|error| error.to_string())
}

fn initialise_database(path: &std::path::Path) -> Result<(), String> {
    let connection = Connection::open(path).map_err(|error| error.to_string())?;
    connection.execute_batch("PRAGMA journal_mode = WAL;
        CREATE TABLE IF NOT EXISTS app_metadata (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL);
        INSERT OR IGNORE INTO app_metadata (key, value) VALUES ('schema_version', '0');
        CREATE TABLE IF NOT EXISTS profiles (
          id TEXT PRIMARY KEY NOT NULL, display_name TEXT NOT NULL, email TEXT NOT NULL DEFAULT '',
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS projects (
          id TEXT PRIMARY KEY NOT NULL, profile_id TEXT NOT NULL REFERENCES profiles(id), title TEXT NOT NULL,
          author_credit TEXT NOT NULL DEFAULT '', genre TEXT NOT NULL DEFAULT '', logline TEXT NOT NULL DEFAULT '',
          status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );").map_err(|error| error.to_string())
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let data_dir = app.path().app_data_dir()?;
            fs::create_dir_all(&data_dir)?;
            let database_path = data_dir.join("scriptit.sqlite3");
            initialise_database(&database_path).map_err(std::io::Error::other)?;
            app.manage(AppDatabase { path: database_path });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![database_status])
        .run(tauri::generate_context!())
        .expect("error while running ScriptIt");
}
