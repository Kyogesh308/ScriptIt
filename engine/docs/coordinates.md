# Scripted Coordinate System & Fixed-Point Conventions (TD-P1-02 / TD-P1-03)

- **World Axes:** Right-handed, **Z-up**, **1 unit = 1 metre** (matches Blender).
- **Character Facing:** `yaw_udeg = 0` faces `+Y`; `+90_000_000` (`+90°`) faces `-X`.
- **Fixed-Point Representation:** All persisted Command Plans, Anchor Bindings, Scene Digests, and Render Manifests use **integers only** (no floats):
  - Lengths / positions / lens focal lengths: **micrometres (`µm`)** (`1 m = 1,000,000 µm`, `1 mm = 1,000 µm`)
  - Angles: **micro-degrees (`µdeg`)** (`1° = 1,000,000 µdeg`)
  - Scale: **parts-per-million (`ppm`)** (`1.0 = 1,000,000 ppm`)
