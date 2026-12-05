# CitySandbox — City Sample street-corner benchmark

A realistic, playable third-person street corner built in Unreal Engine 5.9 from
free City Sample content, Poly Haven CC0 scans and Unreal-native materials.

**Status: Stage 3 complete.** The Stage 1 benchmark remains unchanged at
`/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4`, and Stage 2 remains
at `/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2`. Stage 3 adds moving
traffic, five AI pedestrians, animated signal phases and facade detail at
`/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3`. Native 1440p is currently
**25.7–29.2 FPS** because the RTX 4080 SUPER is software-capped at 150 W versus
its 320 W default; the 67% performance preset reaches **72.01 FPS** at
1715×965 internal resolution. The original `Lvl_CitySandbox`, Stage 1 and
Stage 2 levels are unchanged. See
[`stage3_report.md`](stage3_report.md) for the Stage 3 changes, captures,
power-cap evidence and deferred work.

![Hero still](../../docs/benchmark/benchmark_final_hero.jpg)

## Quick start

1. Open `F:\Projects\Unreal Projects\CitySandbox\CitySandbox.uproject`.
2. Load `/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4`.
3. Press **Play**. The pawn starts on the south-west corner facing the hero.
4. Move with **WASD**, jump with **Space**, look with the mouse.

The project startup map is still `Lvl_CitySandbox`; the benchmark is loaded
manually.

## Results

| Check | Result |
|---|---|
| 1440p frame rate (standalone game) | **110.50 – 122.47 FPS** |
| Frame time | **8.17 – 9.48 ms** |
| GPU time | **7.30 – 7.55 ms** |
| 60 FPS target | **met with margin** |
| Movement / jump / curb step-up | verified with real W/Space input in the 1440p game |
| Building collision | verified; player stops at the hero façade |
| Original city | 879,501 bytes, unchanged, startup map unchanged |

![Gameplay and stats](../../docs/benchmark/game_idle_1440p.jpg)

## What was built

- **Hero:** `BPP_Bldg_Hero_CHA_A01_N1` + its `Level01` podium, both at the same
  Z, ornate façade facing south.
- **Background tower:** `BPP_CHA_Ref_N1` + `Level01`.
- 240 m road grid, raised sidewalks, curbs, lane markings and four clean
  continental crosswalks.
- Poly Haven asphalt/concrete PBR, scanned benches, trees, lamps, hydrant and
  trash cans; City Street Props clock and street sign; City Sample cars and van.
- Invisible block-all collision boxes around the hero and tower because the
  City Sample podium's south-side per-mesh collision is incomplete.
- Manual −1 EV game exposure, Lumen GI, virtual shadow maps and Nanite intact.

## Assets and licences

| Content | Licence | Install path |
|---|---|---|
| City Sample Buildings (Epic Games) | Fab Standard + **UE-Only** | `/Game/CitySampleBuildings` |
| City Street Props (Dekogon) | Fab Standard | `/Game/Deko_MatrixDemo` |
| City Sample Vehicles (Epic Games) | Fab Standard + **UE-Only** | `/Game/CitySampleVehicles` |
| Poly Haven props/textures (HDRI imported, unused) | **CC0 1.0** | `/Game/City/Benchmark/Imported/PolyHaven` |

No paid assets, plugins or subscriptions were used. City Sample content is
UE-Only and must not be redistributed as raw assets. See
[`asset_manifest.json`](asset_manifest.json) for listing IDs, prices and status.

## Limitations

- This is one benchmark corner, not a full city: surrounding blocks are empty,
  and there are no pedestrians, traffic signals or moving traffic.
- The scanned trees are sparse/late-autumn.
- Beauty stills use a brighter capture exposure than the playable −1 EV game
  look; both come from the same final level.
- The Unreal Editor repeatedly exited silently during long asset/capture
  sessions (no crash folder). Work is saved incrementally.
- **Browser/WASM: not tested and not currently supportable.** No Emscripten SDK
  is installed; the project uses DX12/SM6, Lumen, Nanite, VSM and UE-Only City
  Sample content. Do not claim browser compatibility without an actual port and
  licence review.

## Repository layout

- `tools/benchmark/build_corner.py` — repeatable level builder (pairing,
  crosswalks, collision boxes, fill light, exposures, fixed captures).
- `tools/benchmark/build_benchmark_materials.py` — Poly Haven PBR materials.
- `tools/benchmark/download_polyhaven*.py` — deterministic downloads.
- `tools/benchmark/import_polyhaven.py` — glTF/HDR import.
- `tools/benchmark/asset_manifest.json` — verified assets and licences.
- `tools/benchmark/benchmark_report.md` — full Stage 1 validation report.
- `tools/benchmark/stage0_report.md` — historical import probe.
- `docs/benchmark/` — 1280×720 documentation stills.

Full-size captures live in
`F:\Projects\Unreal Projects\CitySandbox\Saved\CityCaptures`:
`benchmark_final_hero/street/corner/south/aerial.png`,
`game_jump_1440p.png`, `game_idle_1440p.png` and
`game_building_collision_1440p.png`.

## Rebuild

`build_corner.py` creates a fresh level. `new_level` returns false if the target
exists, and the script aborts without touching the open level — change `LEVEL`
or delete the old level first. The builder now includes the Level01 pairing,
crosswalk fix, collision boxes, fill light, manual game exposure and the
temporary capture exposure used for the stills.

```text
python tools/benchmark/download_polyhaven.py
python tools/benchmark/download_polyhaven_textures.py
python tools/benchmark/import_polyhaven.py
python tools/benchmark/build_benchmark_materials.py
python tools/benchmark/build_corner.py
```
