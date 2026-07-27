# Database Design

SQLite is the source of truth. Every table has a UUID primary key, `created_at`, `updated_at`, and soft deletion where appropriate.

## Relationships

```text
profiles 1--* projects
projects 1--* screenplays 1--* scenes 1--* screenplay_blocks
projects 1--* characters
projects 1--* bible_entries
projects 1--* timeline_events
scenes 1--* director_notes
projects 1--* exports / backups / email_records
```

## Tables

| Table | Purpose | Key fields |
|---|---|---|
| `profiles` | Local identities | display_name, email, settings_json |
| `projects` | Creative containers | profile_id, title, author_credit, genre, logline, status |
| `screenplays` | A project's screenplay | project_id, title, version, active |
| `scenes` | Ordered scenes | screenplay_id, ordinal, heading, synopsis |
| `screenplay_blocks` | Semantic editor blocks | scene_id, ordinal, block_type, content_json |
| `characters` | Character records | project_id, name, role, traits, backstory, goals, fears, arc, speech_pattern, notes |
| `character_relationships` | Directed character links | from_character_id, to_character_id, relationship_type, notes |
| `bible_entries` | Structured story material | project_id, category, title, body, tags_json |
| `scene_bible_links` | Manual context links | scene_id, bible_entry_id |
| `director_notes` | Per-scene creative direction | scene_id, tone, pacing, direction, metaphors, camera, lighting, music, production_notes |
| `timeline_events` | Narrative chronology | project_id, label, narrative_order, story_time, details |
| `timeline_scene_links` | Event to scene links | timeline_event_id, scene_id |
| `dictionary_words` | Project spelling exceptions | project_id, word, kind |
| `exports` | Audit trail, not the file itself | project_id, format, path, checksum, created_at |
| `backup_records` | Local backup history | path, checksum, schema_version |
| `email_records` | Email audit metadata | project_id, recipient, content_hash, sent_at, provider_message_id, status |

## Design notes

- `content_json` preserves editor marks/metadata while `block_type` keeps screenplay formatting explicit.
- Search indexes should cover project title, character name, scene heading and entry title/body.
- Story Bible categories begin as enumerated values (`plot`, `world`, `theme`, `symbolism`, `research`, `note`) but must allow extension.
- Version 2 graph data must use new tables; do not overload Version 1 notes with inferred claims.
