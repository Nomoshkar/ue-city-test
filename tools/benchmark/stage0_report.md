# Stage 0 — City Sample Buildings import probe

> **Historical document.** Stage 0 was the import/probe pass. The street-corner
> benchmark has since been built and validated; see `README.md` and
> `benchmark_report.md` for the current state.

Date: 2026-11-30
Project: `F:\Projects\Unreal Projects\CitySandbox`
Asset: **City Sample Buildings** (Epic Games, Fab, $0.00, UE-Only Content)
Installed path: `/Game/CitySampleBuildings`

## Result

**Pass.** The pack installed successfully and the CHA classic kit is usable in UE 5.9.

### Installed pack

- 10,779 assets
- ~14.29 GB in `Content/CitySampleBuildings`
- Styles found: **CH**, **NY**, **SF**
- Installed from the Fab `UE_5.4` asset-pack option
- Tested kit: `/Game/CitySampleBuildings/Building/CH/A/Kit_Bldg_CHa_L1_A`

### Module probe

`Kit_Bldg_CHa_L1_A` contains 9 meshes:

- Column
- CornerEx / CornerExL / CornerExR
- CornerIn / CornerInL / CornerInR
- Entrance_01
- Wall_01

Measured properties:

| Property | Result |
|---|---|
| Ground-floor height | 500 cm |
| Nanite | **enabled** |
| LODs | 1 |
| Materials | `MI_CHA_L01_A_*`, parents include limestone, glass, brass, black painted metal |
| Collision | `CTF_USE_SIMPLE_AS_COMPLEX`; 2–5 simple shapes per tested mesh |
| Missing materials | none |
| Missing textures | none; packed texture parameter resolves |

Example module bounds:

- Wall_01: full size ~175 × 325 × 500 cm
- Entrance_01: full size ~317 × 325 × 500 cm
- CornerExL: full size ~176 × 176 × 500 cm

The modules are architectural façade pieces, not solid closed boxes. Their front
and back read differently: black metal frame on one side, limestone/glass on the
other. The final benchmark must be oriented and lit from the intended street side.

### Packed building prefabs

The pack also contains preassembled packed-building Blueprints under
`/Game/CitySampleBuildings/Building/Library/.../LevelInstance/BPP_*`.

Measured examples:

| Prefab | Size (cm) | Static mesh components | Use |
|---|---:|---:|---|
| `BPP_Bldg_Hero_CHA_A01_N1` | 4130 × 8693 × 3835 | 26 | **Primary hero candidate**: ornate classic block, strong cornice/roof, ground-floor bays |
| `BPP_CHA_Ref_N1` | 3908 × 4358 × 13577 | 72 | Landmark tower / background candidate |
| `BPP_Bldg_Hero_CHA_A01_Level01_N1` | 3671 × 8684 × 516 | 4 | Ground-floor-only study, not a complete building |

The hero prefab is a full block rather than a narrow 18 m corner. For the
benchmark, place its corner at the intersection and frame only the first 25–35 m
of the street wall. The 87 m length can extend down the block as background.

### Captures

Diagnostic and beauty captures are in:

`F:\Projects\Unreal Projects\CitySandbox\Saved\CityCaptures\`

- `probe2_overview_posY.png`
- `probe2_overview_negY.png`
- `probe2_close_posY.png`
- `probe2_close_negY.png`
- `prefab_overview.png`
- `prefab_front.png`
- `prefab_close.png`
- `prefab_beauty_tower.png`
- `prefab_beauty_hero.png`
- `prefab_beauty_close.png`

The prefab beauty captures confirm the expected quality: deep window reveals,
cornices, balustrades, roof ornament, lit window materials and detailed ground
floor. The diagnostic lighting is not final.

## Issues found

1. **Editor exits silently under large operations.** It exited once during the
   14 GB Fab download and once while spawning 13 heavy prefabs at once. No crash
   folder was produced. Future operations must use small batches (1–2 prefabs).
2. **One probe briefly wrote to the city level.** A second probe run failed
   `new_level`, then continued. It added probe actors and duplicate environment
   actors. They were removed; the city was restored to 197 actors, its `.umap` is
   back to 879,501 bytes, and no `PROBE_`/`PREFAB_`/`MEASURE_` strings remain.
   The probe script now aborts if `new_level` fails.
3. **Packed builder bounds can be stale immediately after spawn.** Two mid-rise
   prefabs reported 32 cm bounds before their packed components registered. Do
   not use those numbers. Measure after an editor tick or use known-good prefab
   sizes.
4. **Lighting is not tuned.** The early captures were over-warm and the later
   beauty captures are dark/late-evening. The next pass should use a neutral
   late-afternoon setup and fixed exposure.

## Decision

Use the **packed prefab route** rather than manually assembling the hero from
loose modules:

- Hero: `BPP_Bldg_Hero_CHA_A01_N1`
- Background landmark: `BPP_CHA_Ref_N1`
- Loose CHA modules: only for repairing/customizing the corner or filling gaps

This is more reliable and preserves the authored City Sample material/detail
quality.

## Next pass (not started)

1. Re-measure the selected prefabs after an editor tick, with a 1.8 m reference.
2. Build the single corner in a new level
   `/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark`.
3. Add Megascans asphalt/sidewalk/curb, PropHaus markings, Norway Maple trees,
   Poly Haven props and the Qwantani late-afternoon HDRI.
4. Keep the existing third-person GameMode/PlayerStart; do not edit traffic,
   pedestrian or signal Blueprints.
5. Capture fixed views and measure 1440p performance with Lumen, VSM, Nanite and
   TSR.

No full-corner build has been started.
