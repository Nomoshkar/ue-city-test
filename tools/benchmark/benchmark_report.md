# Stage 1 — City Sample street-corner benchmark

Date: 2026-11-30  
Project: `F:\Projects\Unreal Projects\CitySandbox`  
Level: `/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4`  
Status: **built, playable and validated at 2560×1440**

This is the quality-first single-street benchmark requested in Stage 1. It is a
separate level under `/Game/City/Benchmark`; `Lvl_CitySandbox`, the procedural
tools and the existing third-person framework were not replaced.

## What the level contains

### Buildings

- **Hero:** `BPP_Bldg_Hero_CHA_A01_N1` + `BPP_Bldg_Hero_CHA_A01_Level01_N1`,
  placed at `(3915, 6196, 15)`, yaw 180°. The ornate façade faces south.
- **Background tower:** `BPP_CHA_Ref_N1` + `BPP_CHA_Ref_Level01_N1`,
  at `(-9000, 7000, 15)`.
- **Important assembly detail:** the hero prefab starts at L02, 5.0 m above its
  pivot. Its `Level01` companion is the missing ground-floor podium. Both
  prefabs share the same pivot and must be placed at the **same actor Z**
  (`15 cm`). The helper `align_pair()` verifies base bottom = 15 cm and main
  bottom = base top (515.4 cm). Placing only the main prefab is what caused the
  earlier “floating” façade.
- Invisible `BlockAll` boxes cover the hero and tower footprints. The City
  Sample Level01's south façade does not provide reliable per-mesh collision;
  the boxes guarantee building collision without changing the visible geometry.

### Street

- 240 m asphalt base, four 106.5 m blocks and 27 m roads.
- Raised 15 cm sidewalks and 20 cm curbs.
- Lane dashes, double-yellow centre lines, edge lines, and four continental
  crosswalks (15 bars per crossing). The bars stop at the corner squares so the
  crossings no longer merge into a white plus.
- Poly Haven PBR asphalt and worn concrete, world-position tiled at 0.25
  (one texture tile per 4 m).
- City Sample storefront materials preserve the authored limestone, glass,
  brass and painted-metal detail. L01 glass uses two dimmed overrides
  (`MI_Bench_L01_WallGlass`, `MI_Bench_L01_EntranceGlass`) to reduce the shop
  interior clipping in direct sun; some bright panes remain.

### Street furniture and gameplay

- Two assembled Poly Haven modular street benches (nine parts each).
- Three scanned Poly Haven trees with tree pits, two street lamps, a fire
  hydrant, two metal trash cans.
- City Street Props corner clock and street sign.
- Two parked City Sample cars and one van.
- `PlayerStart` at the south-west corner `(-1800, -1800, 100)`, facing yaw 45°
  across the intersection at the hero.
- Boundary walls at ±105 m (hidden) keep the player inside the benchmark block.
- Sun: pitch −38°, yaw 90°, 8.0 intensity, 5600 K. Cool west fill at 2.0
  intensity, no shadows, priority 0; primary sun priority 1.
- SkyLight 5.0, Lumen GI/VSM/Nanite retained. Post-process exposure is **manual
  −1 EV** for gameplay, bloom 0.30, vignette 0.12.

## Performance (measured, not estimated)

Standalone game (`-game`), **2560×1440**, windowed, VSync off, `t.MaxFPS 0`,
`stat unit` / `stat fps`.

| Item | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 4080 SUPER (16 GB) |
| CPU | AMD Ryzen 9 7900X (12C/24T; target 9700X is comparable) |
| RAM | 32 GB |
| FPS (three final views) | **110.50 – 122.47** |
| Frame time | **8.17 – 9.48 ms** |
| GPU time | **7.30 – 7.55 ms** |
| Draws | 156 – 400 (view dependent) |
| Primitives | 201 K – 957 K |
| VRAM shown by stat unit | 14.92 GB |

The 60 FPS target is met with a large margin. The `game_idle_1440p.png`
capture shows 122.47 FPS (8.17 ms frame, 7.30 ms GPU); the building-collision
view shows 119.98 FPS; the mid-air jump view shows 110.50 FPS.

## Validation performed

### Spawn and camera

- PIE game world `UEDPIE_0_Lvl_StreetCorner_Benchmark_v4` loaded.
- Pawn `BP_ThirdPersonCharacter_C` spawned at `(-1800.0, -1800.0, 107.2)`.
- Character movement: `MOVE_WALKING`, max walk speed 600, jump velocity 500,
  jump max count 1.
- Enhanced Input handlers present: `IA_Move`, `IA_Jump`, `IA_Look`,
  `IA_MouseLook`.
- Camera boom: `do_collision_test = True`, probe channel `ECC_CAMERA`,
  target arm length 400.

### Real input test in the standalone 1440p game

- Held **W** for 1.2 s: the character crossed the intersection.
- Pressed **Space** while moving: the capture `game_jump_1440p.png` shows the
  character mid-air with a ground shadow; `game_idle_1440p.png` shows the
  landing.
- Held **W** toward the hero for 7 s: the character stepped up the curb, crossed
  the sidewalk, and stopped against the building (see
  `game_building_collision_1440p.png`).

### Collision traces (PIE)

| Surface | Result |
|---|---|
| Sidewalk | hit at z = 15.0 |
| Road | hit at z = 0.0 |
| Curb | hit at x = −1335 |
| Parked car | hit at z = 175.3 |
| Bench | hit at z = 86.7 |
| Hero west wall | hit at x = 2124.9 |
| Hero south façade | per-mesh collision incomplete; invisible BlockAll box added and verified in the game |

### Original project

- `Lvl_CitySandbox.umap`: **879,501 bytes**, last written 2026-11-30 16:36:55,
  unchanged.
- `EditorStartupMap` and `GameDefaultMap` remain
  `/Game/City/Levels/Lvl_CitySandbox`.
- No City Sample or benchmark actors were added to the original city.

## Assets and licences

All assets were free at download/verification time. No paid asset, plugin or
subscription was used. City Sample content is **UE-Only Content** and remains in
the local project, not this repository.

| Asset | Source | Licence | Installed at |
|---|---|---|---|
| City Sample Buildings | Epic Games / Fab | Fab Standard + UE-Only | `/Game/CitySampleBuildings` (10,779 files, ~14.29 GB) |
| City Street Props | Dekogon Studios / Fab | Fab Standard | `/Game/Deko_MatrixDemo` (751 files, ~5.73 GB) |
| City Sample Vehicles | Epic Games / Fab | Fab Standard + UE-Only | `/Game/CitySampleVehicles` (1,405 files, ~7.4 GB) |
| Asphalt 02, Worn Concrete Floor 001 | Poly Haven | CC0 1.0 | `/Game/City/Benchmark/Imported/PolyHaven/Textures` |
| Fire Hydrant, Modular Street Seating, Metal Trash Can, Street Lamp 01, Tree Small 02 | Poly Haven | CC0 1.0 | `/Game/City/Benchmark/Imported/PolyHaven/Props` |
| Qwantani Late Afternoon Pure Sky | Poly Haven | CC0 1.0 | imported to `/Game/City/Benchmark/Imported/PolyHaven/Lighting`; final level uses SkyAtmosphere instead |

Downloaded but not used: modular fire escape, Megascans asphalt/sidewalk/curb/
facade/Norway maple, PropHaus road markings, ambientCG RoadLines035B. They remain
deferred for a later pass. See `asset_manifest.json`.

## Known limitations

1. This is deliberately **one corner**, not a full city. Surrounding blocks are
   mostly empty; the background tower is out of frame in most street views.
2. The trees are sparse scanned `tree_small_02` assets and read as late autumn.
   There are no pedestrians, traffic signals or moving traffic.
3. City Sample's Level01 façade has incomplete south-side per-mesh collision;
   the invisible block-all box is a deliberate, documented workaround.
4. Storefront windows still read brightly in the beauty stills. The L01 glass
   exposure was reduced, but the City Sample emissive interiors remain strong in
   direct sun.
5. Beauty stills use a **capture exposure** (histogram clamped around EV100
   0.85) for readability. The playable level uses **manual −1 EV**, so the
   in-game captures are slightly darker and moodier than the stills. Both are
   from the same final level.
6. The Unreal Editor repeatedly exited silently during long asset/capture
   sessions; no crash folder was produced. Work was saved incrementally and the
   level is intact.
7. **Browser/WASM: not tested and not currently supportable.** No Emscripten
   SDK is installed. The stack is DX12/SM6 with Lumen, Nanite, Virtual Shadow
   Maps and UE-Only City Sample content; this is not a browser target. Do not
   claim WASM compatibility without an actual port and a licence review.

## Reproducing the build

The raw Poly Haven downloads live outside Unreal in
`SourceAssets/Benchmark/PolyHaven`. The repeatable steps are:

```text
python tools/benchmark/download_polyhaven.py
python tools/benchmark/download_polyhaven_textures.py
python tools/benchmark/import_polyhaven.py
python tools/benchmark/build_benchmark_materials.py
python tools/benchmark/build_corner.py
```

`build_corner.py` creates a **fresh** level. `new_level` returns false if the
target already exists, and the script aborts without touching the currently
open level. Change `LEVEL` at the top (or delete the old level) before a rebuild.
The builder now includes the Level01 pairing, the 15-bar crosswalks, the
invisible collision boxes, the west fill light, the manual game exposure, and a
temporary capture exposure around the stills.

For the 1440p standalone run:

```text
UnrealEditor.exe "F:\Projects\Unreal Projects\CitySandbox\CitySandbox.uproject" ^
  /Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4 -game -windowed ^
  -ResX=2560 -ResY=1440 -nosplash -log ^
  -ExecCmds="r.VSync 0,t.MaxFPS 0,stat unit,stat fps"
```

## Captures

Repository thumbnails are in `../../docs/benchmark/` (relative to this file).
Full-size PNGs: `F:\Projects\Unreal Projects\CitySandbox\Saved\CityCaptures`

![Hero still](../../docs/benchmark/benchmark_final_hero.jpg)

![Gameplay mid-jump, 110.50 FPS](../../docs/benchmark/game_jump_1440p.jpg)

![Building collision, 119.98 FPS](../../docs/benchmark/game_building_collision_1440p.jpg)

| View | File |
|---|---|
| Hero 3/4 | `benchmark_final_hero.png` / `docs/benchmark/benchmark_final_hero.jpg` |
| Street | `benchmark_final_street.png` / `docs/benchmark/benchmark_final_street.jpg` |
| Corner detail | `benchmark_final_corner.png` / `docs/benchmark/benchmark_final_corner.jpg` |
| Head-on façade | `benchmark_final_south.png` / `docs/benchmark/benchmark_final_south.jpg` |
| Aerial layout | `benchmark_final_aerial.png` / `docs/benchmark/benchmark_final_aerial.jpg` |
| Gameplay, mid-jump (110.50 FPS) | `game_jump_1440p.png` / `docs/benchmark/game_jump_1440p.jpg` |
| Gameplay, idle (122.47 FPS) | `game_idle_1440p.png` / `docs/benchmark/game_idle_1440p.jpg` |
| Building collision (119.98 FPS) | `game_building_collision_1440p.png` / `docs/benchmark/game_building_collision_1440p.jpg` |

## Related documents

- `README.md` — quick start and current status
- `asset_manifest.json` — verified asset IDs, prices, licences and install paths
- `stage0_report.md` — historical import/probe report
