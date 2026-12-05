"""Add the Stage 2 record to the benchmark asset manifest.

The Stage 1 block is left intact; Stage 2 has its own level, assets, captures
and measurements.  Only project-authored materials created/used by Stage 2 are
listed as additions; no new third-party paid content was introduced.
"""
import json
from pathlib import Path

PATH = Path(r"F:\Projects\Git\ue-city-test\tools\benchmark\asset_manifest.json")
OUT = Path(r"F:\Projects\Git\ue-city-test\tools\benchmark\asset_manifest.json")

SHOTS = r"F:\Projects\Unreal Projects\CitySandbox\Saved\CityCaptures"
LEVEL = r"F:\Projects\Unreal Projects\CitySandbox\Content\City\Stage2\Levels\Lvl_DowntownBlock_Stage2.umap"

MATS = [
    ("M_Skyline_Windows", "procedural material", "World-position 4.0 x 3.5 m window grid with deterministic warm-lit subset and roof mask; one draw batch for 88 skyline/infill boxes."),
    ("M_Ground_Dark", "material instance", "Very large background ground plane, colour-matched to the road/asphalt."),
    ("M_Road_Far", "material instance", "Four far-road strips extending the avenue surfaces beyond the playable block."),
    ("M_Streetlight_Dark", "material instance", "Replaces the bright green streetlight slot with dark painted metal."),
    ("M_Paint_White", "material instance", "Stop bars and white road markings added by the furniture pass."),
    ("M_Paint_Yellow", "material instance", "Tactile crossing pads."),
    ("M_ShopGlass_Dark", "material instance", "Storefront glazing variant."),
    ("M_ShopGlass_Blue", "material instance", "Storefront glazing variant."),
    ("M_ShopGlass_Green", "material instance", "Storefront glazing variant."),
    ("M_ShopGlass_Bronze", "material instance", "Storefront glazing variant."),
    ("M_ShopLit_Warm", "material instance", "Warm emissive lit storefront bay."),
    ("M_ShopLit_Cool", "material instance", "Cool emissive lit storefront bay."),
    ("M_ShopFrame_Dark", "material instance", "Mullion, door and awning frame."),
    ("M_ShopStone_Base", "material instance", "Storefront plinth, lintel and fascia stone."),
]

added = []
for name, kind, usage in MATS:
    added.append({
        "path": "/Game/City/Stage2/Materials/" + name,
        "kind": kind,
        "source": "Authored in the project from /Game/City/Materials/M_City_Surface",
        "seller": "Project-authored",
        "price_usd": 0.0,
        "licence": "Project-authored; no third-party content",
        "usage": usage,
        "limitations": "Parameter-only material instance unless noted; no textures added; visual tuning is per-material, not per-instance.",
    })

data = json.loads(PATH.read_text(encoding="utf-8"))
data["stage2"] = {
    "stage": "Stage 2 - downtown block built and validated",
    "verified_date": "2026-12-01",
    "level": "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2",
    "level_file": {
        "path": LEVEL,
        "bytes": 3588762,
        "last_write": "2026-12-01 17:48:21",
        "sha256": "A542A15932C7DC572D44ABF200B361D3408938C87CF06588724DD6B95BFB2677",
    },
    "clone_of": "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4",
    "scope": "Stage 1 hero corner expanded into a four-quadrant downtown block with continuous street walls, storefronts, street furniture, parked traffic, signals, rooftops, infill and a background street canyon.",
    "assets_added": added,
    "unused_experiment_assets": [
        "/Game/City/Stage2/Materials/M_Skyline_Glass",
        "/Game/City/Stage2/Materials/M_Skyline_Stone",
        "/Game/City/Stage2/Materials/M_VehPaint_Dark",
        "/Game/City/Stage2/Materials/M_VehPaint_Red",
    ],
    "assets_reused": [
        {
            "title": "City Sample Buildings",
            "path": "/Game/CitySampleBuildings",
            "licence": "Fab Standard + UE-Only Content",
            "usage": "20 low street-wall modules (NYAA-NYAF), six set-back tall masses (NYH, CHI, CHB) and the Stage 1 hero (NYG Square).",
        },
        {
            "title": "City Sample Vehicles",
            "path": "/Game/CitySampleVehicles",
            "licence": "Fab Standard + UE-Only Content",
            "usage": "38 parked vehicles in nine HISM model groups (Car02/03/05/06/12/13, Van01/09, Bus10).",
        },
        {
            "title": "City Street Props",
            "path": "/Game/Deko_MatrixDemo",
            "licence": "Fab Standard",
            "usage": "Reused street-dressing meshes and materials already present from Stage 1; no new Deko download.",
        },
        {
            "title": "Stage 1 benchmark props and materials",
            "path": "/Game/City/Meshes/Props, /Game/City/Materials",
            "licence": "Project/Stage 1 authored + Poly Haven CC0 where applicable",
            "usage": "Trees, benches, shelters, hydrants, bins, meters, bollards, planters, cafe tables, manholes, drains, traffic-signal blueprint and road materials.",
        },
    ],
    "build_summary": {
        "massing": "20 low street-wall modules + 6 set-back tall masses; 1,667 ISM components / 10,765 instances; invisible per-building blockers.",
        "storefronts": "20 HISM groups; 164 glazed bays, 42 doors, 52 awnings; 3-40 cm proud of the Stage 1 walls.",
        "furniture": "20 HISM groups; 74 trees, 23 streetlights, 4 plaza lamps, 15 benches, 7 planters, 23 parking meters, 8 hydrants, 2 shelters, 24 storm drains and related road detail.",
        "vehicles": "38 parked vehicles in 9 HISM model groups; bus at the eastbound shelter; Stage 1 car/van positions preserved.",
        "signals": "4 BP_TrafficSignal actors at the central intersection; NW/SE green, NE/SW red.",
        "rooftops": "7 interior infill masses; 104 concrete units, 130 metal vents and 13 water tanks in four HISM groups.",
        "horizon": "One large ground plane, four far-road strips, and one 88-box skyline HISM (48 canyon rows, 28 ring towers, 12 far-axis terminus towers).",
        "boundaries": "Playable boundary walls moved outward from +/-10500 cm to +/-11600 cm.",
    },
    "performance_1440p": {
        "method": "Standalone game (-game), 2560x1440 borderless, VSync off, t.MaxFPS 0, r.ScreenPercentage 100, dynamic resolution off, editor closed.",
        "gpu": "NVIDIA GeForce RTX 4080 SUPER",
        "cpu": "AMD Ryzen 9 7900X",
        "ram_gb": 32,
        "engine": "UE 5.9, DX12 SM6, Lumen, Nanite, VSM",
        "output_resolution": "2560x1440",
        "internal_render_resolution": "2560x1440",
        "screen_percentage": 100,
        "upscaling_or_dynamic_resolution": False,
        "fps": {"idle": 65.78, "jump": 65.99, "collision": 62.70},
        "frame_ms": {"idle": 15.21, "jump": 15.15, "collision": 15.95},
        "gpu_ms": {"idle": 14.41, "jump": 14.36, "collision": 13.55},
        "draws": {"idle": 1100, "jump": 1178, "collision": 901},
        "primitives": {"idle": 708000, "jump": 949000, "collision": 425000},
        "target_60fps_met": True,
        "worst_measured_fps": 62.70,
        "evidence": [
            "Saved/CityCaptures/stage2_game_idle_1440p.png",
            "Saved/CityCaptures/stage2_game_jump_1440p.png",
            "Saved/CityCaptures/stage2_game_collision_1440p.png",
        ],
        "notes": [
            "The stat overlay captures show RenderRes 100.0% at 2560x1440 on all three gameplay shots.",
            "A ray-tracing geometry always-resident memory warning is visible in the overlay; it is a renderer warning and did not stop the run.",
            "The block is GPU-bound; the 60 FPS target is met with 2.7-6.0 FPS of headroom in these views.",
        ],
    },
    "validation": {
        "original_city": {
            "path": "F:/Projects/Unreal Projects/CitySandbox/Content/City/Levels/Lvl_CitySandbox.umap",
            "bytes": 879501,
            "last_write": "2026-11-30 16:36:55",
            "sha256": "AC2A4FA67B895A94B9205EE0E9F686DD7CD2A48AFB4EE559D18647C6987ACF5C",
            "unchanged": True,
        },
        "startup_map": {
            "editor_startup_map": "/Game/City/Levels/Lvl_CitySandbox.Lvl_CitySandbox",
            "game_default_map": "/Game/City/Levels/Lvl_CitySandbox.Lvl_CitySandbox",
            "default_engine_ini_sha256": "10CF6AF08A32FB087A7FA7171BD7A31A24A5AFDEA9D08DB5FCD55E5CC75D6002",
            "unchanged": True,
        },
        "stage1_benchmark": {
            "level": "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4",
            "bytes": 570741,
            "last_write": "2026-11-30 18:21:40",
            "sha256": "7948F5171B747B63166DC5B75AF12AE46C4D0BD599F9596E2C9C87208AFE5C1D",
            "unchanged": True,
        },
        "gameplay_state": {
            "pawn": "BP_ThirdPersonCharacter_C_0",
            "start_location_cm": [-1800.0, -1800.0, 107.15],
            "idle_capture_location_cm": [-3000.0, -1500.0, 107.15],
            "jump_method": "Character::Jump while holding the CharacterMovement input path; mid-air capture.",
            "collision_method": "Held forward input through a Slate tick callback with CharacterMovement; pawn stopped at y=1814.90 cm with zero velocity.",
            "collision_surface": "Hero invisible Stage 1 blocker; visible south facade is at y=1981 cm, so the capsule stops before the visible stone due to the documented Stage 1 blocker inset.",
        },
        "captures": {
            "beauty": [
                {"file": "stage2_final_hero.png", "size": "2560x1440"},
                {"file": "stage2_final_street.png", "size": "2560x1440"},
                {"file": "stage2_final_corner.png", "size": "2560x1440"},
                {"file": "stage2_final_south.png", "size": "2560x1440"},
                {"file": "stage2_final_aerial.png", "size": "2560x1440"},
            ],
            "gameplay": [
                {"file": "stage2_game_idle_1440p.png", "size": "2560x1440"},
                {"file": "stage2_game_jump_1440p.png", "size": "2560x1440"},
                {"file": "stage2_game_collision_1440p.png", "size": "2560x1440"},
            ],
            "directory": SHOTS,
        },
        "limits": [
            "Background/horizon and infill buildings are simple boxes with the procedural window material, not detailed City Sample facades.",
            "Storefront bays repeat across modules; there is no shop interior geometry.",
            "No pedestrians, moving traffic or animated signal controller.",
            "The hero collision uses the Stage 1 invisible blocker and stops about 1.6 m before the visible stone facade.",
            "The ray tracing geometry memory warning is visible in the stat captures.",
        ],
    },
}

OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("WROTE", OUT)
