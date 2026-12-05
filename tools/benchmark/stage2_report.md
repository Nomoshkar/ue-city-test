# Stage 2 - Downtown Block

**Project:** `F:/Projects/Unreal Projects/CitySandbox`
**Level:** `/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2`
**Clone of:** `/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4`
**Date:** 2026-12-01
**Status:** playable block, final beauty and gameplay captures complete, Stage 1 and original city unchanged

## What changed

Stage 2 expands the validated Stage 1 corner into a four-quadrant downtown block. The Stage 1 hero building, intersection, player start, controls, curb step-up and collision work are preserved.

### Massing and street walls

- 20 low street-wall modules (`NYAA`-`NYAF`) fitted continuously around the four quadrants.
- Six set-back tall masses: two `NYH` (48.9 m), two `CHI` (64.0 m), two `CHB` (120.6 m).
- 1,667 ISM components / 10,765 instances in the massing pass, plus an invisible blocker per building.
- Four storefront runs form the public street walls at 1985 cm; all upper-floor and roof details come from the City Sample prefabs.
- Playable boundary walls moved from +/-10,500 cm to +/-11,600 cm (232 m long walls).

### Storefronts

- 20 HISM storefront groups built 3-40 cm proud of the Stage 1 walls.
- 164 glazed bays, 42 doors, 52 awnings.
- Glass, kick panel, stone plinth, lintel, fascia, mullions, awnings, signs, wall lamps, AC boxes and hose reels are all instanced.
- Four glass tints and warm/cool lit bays break up the repetition; the two lighting states are emissive material variants, not lights.

### Street furniture and traffic

- 20 HISM groups: 74 trees, 74 tree pits, 23 streetlights, 4 plaza lamps, 17 benches, 8 trash cans, 8 hydrants, 23 parking meters, 15 bollards, 7 planters, 12 newspaper boxes, 4 mailboxes, 2 bus shelters, 3 cafe tables, 1 dumpster, 8 grates, 8 manholes, 24 storm drains, 4 stop bars, 4 tactile pads.
- 38 parked vehicles in nine HISM model groups, facing the traffic flow and avoiding the Stage 1 car/van positions.
- Bus at the eastbound shelter; van at the westbound shelter.
- Four `BP_TrafficSignal` actors with pinwheel arms: NW/SE green, NE/SW red.

### Rooftops and horizon

- Seven infill masses close the empty interior lots; they are behind the street walls and only read from above.
- 104 concrete AC/penthouse units, 130 metal vents and 13 water tanks in four HISM groups.
- One large ground plane, four far-road strips, and one 88-box skyline HISM: 48 receding canyon rows, 28 ring towers and 12 far-axis terminus towers.
- Skyline/infill boxes use `M_Skyline_Windows`, a project-authored 4.0 x 3.5 m world-position window grid with a deterministic warm-lit subset and a roof mask. This avoids plain monoliths at the street ends and keeps the skyline at one draw batch.

## Performance (measured, not estimated)

Standalone game (`-game`), **2560x1440**, borderless, VSync off, `t.MaxFPS 0`, `r.ScreenPercentage 100`, dynamic resolution off, editor closed. No temporal upscale is active: output and internal render resolution are both 2560x1440.

| State | FPS | Frame | GPU | Draws | Primitives | Internal render |
|---|---:|---:|---:|---:|---:|---|
| Idle on the SW plaza | **65.78** | 15.21 ms | 14.41 ms | 1,100 | 708 K | 100% / 2560x1440 |
| Jump / forward movement | **65.99** | 15.15 ms | 14.36 ms | 1,178 | 949 K | 100% / 2560x1440 |
| Collision at hero facade | **62.70** | 15.95 ms | 13.55 ms | 901 | 425 K | 100% / 2560x1440 |

The 60 FPS target is met in all three measured views, with 2.7-6.0 FPS of headroom. The block is GPU-bound. A ray-tracing geometry always-resident memory warning is visible in the stat overlay; it is a renderer warning and did not stop the run.

## Captures

All captures are 2560x1440.

| View | File |
|---|---|
| Pedestrian hero | `Saved/CityCaptures/stage2_final_hero.png` |
| Street / canyon | `Saved/CityCaptures/stage2_final_street.png` |
| Corner detail | `Saved/CityCaptures/stage2_final_corner.png` |
| South facade | `Saved/CityCaptures/stage2_final_south.png` |
| Aerial block overview | `Saved/CityCaptures/stage2_final_aerial.png` |
| Gameplay idle + stats | `Saved/CityCaptures/stage2_game_idle_1440p.png` |
| Gameplay jump + stats | `Saved/CityCaptures/stage2_game_jump_1440p.png` |
| Gameplay collision + stats | `Saved/CityCaptures/stage2_game_collision_1440p.png` |

Full directory: `F:/Projects/Unreal Projects/CitySandbox/Saved/CityCaptures`

Beauty stills use the Stage 1 capture-only exposure (histogram clamped near EV100 0.85) so the façades remain readable. The playable level itself is still manual -1 EV, so the stat captures are slightly darker and moodier. This is called out so the stills are not mistaken for native gameplay exposure.

## Validation

### Movement and collision

- Character: `BP_ThirdPersonCharacter_C_0`.
- Spawn: `(-1800, -1800, 107.15)`.
- Idle capture: `(-3000, -1500, 107.15)` on the SW plaza, facing the hero.
- Jump: `Character::Jump` while forward movement was held; the capture is mid-air.
- Collision: forward movement through the CharacterMovement input path pushed the capsule into the hero blocker. It stopped at `(5498.68, 1814.90, 107.15)` with zero velocity.
- The visible hero south facade is at `y=1981`. The Stage 1 invisible blocker extends to about `y=1850`, plus the capsule radius, so the character stops about 1.6 m before the visible stone. This is the same documented Stage 1 collision workaround, not a Stage 2 regression.

### Unchanged files

| File | Bytes | Last write | SHA-256 |
|---|---:|---|---|
| `Content/City/Levels/Lvl_CitySandbox.umap` | 879,501 | 2026-11-30 16:36:55 | `AC2A4FA67B895A94B9205EE0E9F686DD7CD2A48AFB4EE559D18647C6987ACF5C` |
| `Config/DefaultEngine.ini` | 3,451 | 2026-11-30 16:45:48 | `10CF6AF08A32FB087A7FA7171BD7A31A24A5AFDEA9D08DB5FCD55E5CC75D6002` |
| `Lvl_StreetCorner_Benchmark_v4.umap` | 570,741 | 2026-11-30 18:21:40 | `7948F5171B747B63166DC5B75AF12AE46C4D0BD599F9596E2C9C87208AFE5C1D` |

`EditorStartupMap` and `GameDefaultMap` remain `/Game/City/Levels/Lvl_CitySandbox.Lvl_CitySandbox`. The original city and Stage 1 benchmark were not modified.

## Weak points

1. Background and infill buildings are boxes with a procedural window material. They read as a receding skyline at street level, but close aerial views still show the simplified window grid and the box silhouettes next to the detailed City Sample buildings.
2. Storefront bays repeat from module to module; there is no shop interior geometry and only a small palette of signs/awnings.
3. There are no pedestrians, moving vehicles or animated signal phases. The intersection is dressed but static.
4. The hero collision stops about 1.6 m before the visible facade because the Stage 1 blocker is wider than the visible footprint. This is reliable, but not flush.
5. Performance is GPU-bound at 62.7-66.0 FPS, with 901-1,178 draws and 0.43-0.95 M primitives. The 60 FPS target is met but the margin is small for lower GPUs.
6. The ray-tracing geometry memory warning is present in the stat captures and should be reduced or suppressed before a public performance claim.
7. City Sample and Deko assets are UE-Only/limited-licence content and stay in the local project, not in this repository.

## Stage 3 priorities

1. Replace the box horizon and interior infill with detailed City Sample facade modules or a modular facade kit; add rooftop variety and real rooftop access penthouses.
2. Add moving traffic, pedestrians and an actual signal phase controller; make the intersection playable rather than static.
3. Reduce draw count and material variants: merge HISM groups by mesh/material where possible, audit the 1,178-draw jump view, and profile with Unreal Insights before adding more blocks.
4. Resolve the ray-tracing geometry memory warning and establish a lower-spec scalability preset (draw distance, Lumen quality, shadow/primitive budgets).
5. Extend the grid beyond one block with a road hierarchy and HLOD/LOD plan, then re-run the 2560x1440 and 4K performance passes.
6. Add storefront interior depth and more signage/awning variation without adding per-shop draw calls.

## Manifest

`tools/benchmark/asset_manifest.json` now has a `stage2` section listing the 14 project-authored materials added or materially used, the City Sample/Deko assets reused under their existing licences, the measured performance, the unchanged-file hashes and the capture list. Four experimental materials (`M_Skyline_Glass`, `M_Skyline_Stone`, `M_VehPaint_Dark`, `M_VehPaint_Red`) are recorded as unused and are not part of the level.
