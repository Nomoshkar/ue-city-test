# Stage 3 - Traffic, People, Signal Phases and Facade Detail

**Project:** `F:/Projects/Unreal Projects/CitySandbox`
**Level:** `/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3`
**Clone of:** `/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2`
**Date:** 2026-12-04
**Status:** playable, moving traffic, pedestrians and signal phases validated; native 1440p performance is limited by the machine's 150 W GPU power cap

## Completed in this pass

### 1. Moving traffic

- Four City Sample cars on the inner E-W lanes: two eastbound, two westbound.
- Reused the project's spline-following traffic Blueprint, copied to `BP_TrafficVehicle_S3` and saved as a real Stage 3 asset.
- Cars are forced to LOD2 so the four moving vehicles do not carry LOD0's full cost.
- Signal gates stop eastbound/westbound cars before the crosswalk; PIE verification caught `East_B` stopped at `x=-2500.63` on the red phase.
- The four cars loop at the far ends of the block, outside the natural street view.

### 2. Pedestrians

- Five AI pedestrians on the pocket plaza.
- The existing `BP_Pedestrian` was copied to `BP_Pedestrian_S3`; the copy re-picks a random `PedWaypoint` every four seconds so it can recover when the runtime navmesh is still building.
- A `NavMeshBoundsVolume` covers the playable block; the `RecastNavMesh` was switched to runtime dynamic generation.
- PIE verification: all five pawns moved and turned between waypoints after navigation built.
- The pedestrians use the stylized UE Quinn mannequin; this is a visual weak point, not a functional failure.

### 3. Real signal phases

- The old static lens visibility is hidden on all four `BP_TrafficSignal` actors.
- Twelve `BP_SignalPhaseLamp_S3` actors replace the lenses, three per signal head.
- Each lamp toggles its own component visibility on a 31 s cycle:
  - E-W green 0-12 s, yellow 12-15 s, red 15-31 s.
  - N-S green 16.5-26.5 s, yellow 26.5-29.5 s, red otherwise.
- The traffic Blueprint uses the same E-W/N-S gates, so cars and signals agree.
- PIE verification found exactly one visible lamp per head at the sampled phases.

### 4. Facade/skyline detail

- `M_Skyline_Windows_S3` uses a finer 3.2 m window grid, a lit ground-floor band and denser warm occupancy.
- The seven interior infill masses received 168 stone pilaster, plinth and parapet instances in one HISM batch.
- This breaks up the closest box roofs in aerial views without adding many draw calls.

### 5. Ray-tracing memory warning

- `S3_RuntimeConfig` sets `r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1024` on BeginPlay.
- The final gameplay and performance captures show no `RAY TRACING GEOMETRY` warning.
- This is a per-level mitigation; it does not change the project-wide default.

### 6. Scalability presets

`tools/benchmark/stage3/scalability_presets.json` and `apply_scalability.py` define:

| Preset | Screen percentage | Internal at 2560x1440 | Intended use |
|---|---:|---|---|
| `native_high` | 100% | 2560x1440 | Native showcase, full Lumen/VSM |
| `balanced_native` | 100% | 2560x1440 | Native 1440p on a smaller GPU |
| `performance_upscaled` | 67% | 1715x965 | Higher frame rate; explicitly upscaled |

The performance preset adds the 1024 MB ray-tracing pool and lowers shadow/GI/reflection/cloud/fog quality.

## Performance

**Important machine constraint:** `nvidia-smi` reports the RTX 4080 SUPER pinned at **150 W current/requested** versus a **320 W default**, with `SW Power Cap Active`. Raising it requires administrator rights and was not performed. The same session measured the untouched Stage 2 level at 20.35 FPS, so the low native numbers below are not a Stage 3-only regression.

Test setup: standalone game, 2560×1440 borderless, VSync off, `t.MaxFPS 0`, editor closed, 150 W cap.

| State | Output | Internal | Screen % | FPS | GPU | Draws | Primitives |
|---|---|---|---:|---:|---:|---:|---:|
| Stage 2 baseline, same session | 2560x1440 | 2560x1440 | 100 | 20.35 | 45.01 ms | 1,079 | 709 K |
| Stage 3 native, idle | 2560x1440 | 2560x1440 | 100 | 25.72 | 32.88 ms | 1,245 | 488 K |
| Stage 3 native, jump | 2560x1440 | 2560x1440 | 100 | 28.99 | 31.20 ms | 1,218 | 348 K |
| Stage 3 native, collision | 2560x1440 | 2560x1440 | 100 | 29.23 | 31.60 ms | 1,134 | 187 K |
| Stage 3 performance preset | 2560x1440 | 1715x965 | 67 | **72.01** | 12.46 ms | 1,335 | 500 K |

The native 1440p 60 FPS target **cannot be claimed** on this run. The 67% preset meets 60 FPS and is clearly labeled as upscaled, not native. To validate the original native 60 FPS target for Stage 3, restore the GPU's 320 W default and rerun `native_high`.

## Captures

Beauty stills: 2560×1440, capture-only exposure.
Gameplay: 2560×1440, actual game viewport with `stat unit` / `stat fps`.

| View | File |
|---|---|
| Hero | `stage3_final_hero.png` |
| Street | `stage3_final_street.png` |
| Corner | `stage3_final_corner.png` |
| South facade | `stage3_final_south.png` |
| Aerial | `stage3_final_aerial.png` |
| Gameplay idle | `stage3_game_idle_1440p.png` |
| Gameplay jump | `stage3_game_jump_1440p.png` |
| Gameplay collision | `stage3_game_collision_1440p.png` |
| Performance preset | `stage3_game_perf_preset_1440p.png` |

Directory: `F:/Projects/Unreal Projects/CitySandbox/Saved/CityCaptures`

## Validation

### Stage 3 level

- `Lvl_DowntownBlock_Stage3.umap`: **3,912,429 bytes**, 2026-12-04 23:15:32, SHA-256 `6271CDF5...669BE2B8`.
- `BP_TrafficVehicle_S3.uasset`: 279,919 bytes, saved.
- `BP_Pedestrian_S3.uasset`: 133,690 bytes.
- `BP_SignalPhaseLamp_S3.uasset`: 125,005 bytes.
- `BP_Stage3RuntimeConfig.uasset`: 32,212 bytes.
- No test Blueprint assets remain in the Stage 3 content folder.

### Unchanged files

| File | Bytes | Last write | SHA-256 |
|---|---:|---|---|
| `Content/City/Levels/Lvl_CitySandbox.umap` | 879,501 | 2026-11-30 16:36:55 | `AC2A4FA67B895A94B9205EE0E9F686DD7CD2A48AFB4EE559D18647C6987ACF5C` |
| `Config/DefaultEngine.ini` | 3,451 | 2026-11-30 16:45:48 | `10CF6AF08A32FB087A7FA7171BD7A31A24A5AFDEA9D08DB5FCD55E5CC75D6002` |
| Stage 1 `Lvl_StreetCorner_Benchmark_v4.umap` | 570,741 | 2026-11-30 18:21:40 | `7948F5171B747B63166DC5B75AF12AE46C4D0BD599F9596E2C9C87208AFE5C1D` |
| Stage 2 `Lvl_DowntownBlock_Stage2.umap` | 3,588,762 | 2026-12-01 17:48:21 | `A542A15932C7DC572D44ABF200B361D3408938C87CF06588724DD6B95BFB2677` |

`EditorStartupMap` and `GameDefaultMap` remain `/Game/City/Levels/Lvl_CitySandbox.Lvl_CitySandbox`.

## Weak points / deferred priorities

1. The skyline still uses procedural boxes; Stage 3 adds finer windows and infill trim, but not full City Sample facade replacement.
2. Pedestrians are stylized Quinn mannequins, not a crowd system.
3. Storefront interior depth and broader signage/awning variation are unchanged.
4. Moving traffic is four background cars with a hard-coded phase cycle, not a full traffic simulation.
5. The 150 W GPU cap prevents a valid native 60 FPS claim; the 67% preset is the only measured 60+ result.
6. Multi-block extension, HLOD/LOD planning and a 4K pass remain Stage 4 work.
7. The ray-tracing pool is raised by a level actor, not a project default; other levels still use 400 MB.

## Stage 4 priorities

1. Restore the default 320 W GPU limit and rerun native Stage 3 performance before making any 60 FPS claim.
2. Replace the remaining horizon boxes with detailed facade modules and add rooftop access penthouses.
3. Give pedestrians clothed/crowd meshes and a proper avoidance/crossing setup; add storefront interior depth.
4. Merge or simplify material variants, profile the 1,200+ draw view, and add HLODs before extending the grid.
5. Re-run 1440p native, 1440p performance, and 4K passes with the same capture and integrity checks.

## Manifest

`tools/benchmark/asset_manifest.json` now has a `stage3` section with the new Blueprints/material, reused City Sample/mannequin content, measured performance, the 150 W cap, validation hashes and the capture list.
