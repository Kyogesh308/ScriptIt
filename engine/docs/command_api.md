# Scripted Typed Command API v1

- **Version:** `command_api: 1`
- **Idempotency:** Every command is idempotent and returns `{ ok, state_delta_hash, errors[] }`.
- **Strictness:** Unknown commands, extra fields (`extra="forbid"`), floats, and absolute paths (`C-IO-001`) are rejected.

## Commands
1. `scene.create` (`C-SCN-001`)
2. `env.load` (`C-ENV-001`, `C-ENV-002`)
3. `env.bind_anchor` (`C-ANC-001`)
4. `prop.place` (`C-OBJ-001`)
5. `entity.place` (`C-PLC-001`, `C-PLC-002`)
6. `entity.set_attire` (`C-ATT-001`)
7. `entity.set_pose` (`C-POS-001`)
8. `shot.create` (`C-SHT-001`)
9. `camera.set` (`C-CAM-001`, `C-CAM-002`)
10. `light.apply_preset` (`C-LGT-001`)
11. `render.configure` (`C-RND-001`)
12. `scene.digest` (`C-DIG-001`, `C-VER-001`)
13. `scene.save` (`C-IO-001`)
