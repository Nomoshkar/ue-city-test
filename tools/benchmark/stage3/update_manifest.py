"""Add the Stage 3 record to the benchmark asset manifest."""
import json
from pathlib import Path

PATH = Path(r"F:\Projects\Git\ue-city-test\tools\benchmark\asset_manifest.json")
SHOTS = r"F:\Projects\Unreal Projects\CitySandbox\Saved\CityCaptures"
LEVEL = r"F:\Projects\Unreal Projects\CitySandbox\Content\City\Stage3\Levels\Lvl_DowntownBlock_Stage3.umap"

data = json.loads(PATH.read_text(encoding="utf-8"))
data["stage3"] = {
    "stage": "Stage 3 - moving traffic, pedestrians, signal phases and facade detail",
    "verified_date": "2026-12-04",
    "level": "/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3",
    "level_file": {
        "path": LEVEL,
        "bytes": 3912429,
        "last_write": "2026-12-04 23:15:32",
        "sha256": "6271CDF56A0E848AB5A2A686958774D9F2CB1FB5FEE531B5DA28534F669BE2B8",
    },
    "clone_of": "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2",
    "assets_added": [
        {
            "path": "/Game/City/Stage3/Materials/M_Skyline_Windows_S3",
            "kind": "procedural material",
            "source": "Authored in the project from the Stage 2 skyline material graph",
            "seller": "Project-authored",
            "price_usd": 0.0,
            "licence": "Project-authored; no third-party content",
            "usage": "Finer 3.2 m window grid, lit ground-floor band and denser warm occupancy on the Stage 3 skyline/infill boxes.",
            "limitations": "Still a procedural box material; it is not a substitute for detailed City Sample facades.",
        },
        {
            "path": "/Game/City/Stage3/Blueprints/BP_TrafficVehicle_S3",
            "kind": "Blueprint",
            "source": "Duplicated from the project's existing BP_TrafficVehicleFinal",
            "seller": "Project-authored",
            "price_usd": 0.0,
            "licence": "Project-authored",
            "usage": "Spline-following moving traffic with signal gates; four cars on the inner E-W lanes.",
            "limitations": "Uses a hard-coded 31 s signal cycle and LOD2 forced on the car mesh; background traffic only.",
        },
        {
            "path": "/Game/City/Stage3/Blueprints/BP_Pedestrian_S3",
            "kind": "Blueprint",
            "source": "Duplicated from the project's existing BP_Pedestrian; retry timer added",
            "seller": "Project-authored",
            "price_usd": 0.0,
            "licence": "Project-authored",
            "usage": "Five AI pedestrians on the pocket plaza waypoints; re-picks a waypoint every four seconds.",
            "limitations": "Uses the stylized UE Quinn mannequin; no crowd animation or avoidance tuning.",
        },
        {
            "path": "/Game/City/Stage3/Blueprints/BP_SignalPhaseLamp_S3",
            "kind": "Blueprint",
            "source": "Authored for Stage 3",
            "seller": "Project-authored",
            "price_usd": 0.0,
            "licence": "Project-authored",
            "usage": "One emissive sphere per lens; toggles component visibility on the 31 s phase cycle; 12 instances replace the static lenses.",
            "limitations": "The signal head itself is still the Stage 2 static BP; the phase is distributed across lamp actors.",
        },
        {
            "path": "/Game/City/Stage3/Blueprints/BP_Stage3RuntimeConfig",
            "kind": "Blueprint",
            "source": "Authored for Stage 3",
            "seller": "Project-authored",
            "price_usd": 0.0,
            "licence": "Project-authored",
            "usage": "Places the runtime config actor that sets r.RayTracing.ResidentGeometryMemoryPoolSizeInMB=1024 on BeginPlay.",
            "limitations": "Console-variable based; it does not change the project-wide default budget.",
        },
    ],
    "assets_reused": [
        {
            "title": "City Sample Vehicles",
            "path": "/Game/CitySampleVehicles",
            "licence": "Fab Standard + UE-Only Content",
            "usage": "Four moving cars and the existing 38 parked cars.",
        },
        {
            "title": "City Sample Buildings",
            "path": "/Game/CitySampleBuildings",
            "licence": "Fab Standard + UE-Only Content",
            "usage": "Stage 2 massing and hero remain unchanged in the Stage 3 clone.",
        },
        {
            "title": "UE Mannequin Quinn",
            "path": "/Game/Characters/Mannequins",
            "licence": "UE sample content",
            "usage": "Five pedestrian bodies and the existing player character.",
        },
    ],
    "features": {
        "moving_traffic": "4 City Sample cars on the inner E-W lanes, LOD2, signal-gated; verified in PIE.",
        "pedestrians": "5 AI pedestrians on runtime navmesh, retrying waypoint selection; verified moving.",
        "signals": "12 phase lamps; NW/SE and NE/SW phases at 31 s; NW/SE green at t=0, NE/SW red.",
        "facade_detail": "7 infill masses got 168 stone pilaster/plinth/parapet instances plus the Stage 3 window material.",
        "runtime_config": "S3_RuntimeConfig sets the ray-tracing geometry pool to 1024 MB on BeginPlay; warning cleared in the final captures.",
        "scalability": "tools/benchmark/stage3/scalability_presets.json and apply_scalability.py: native_high, balanced_native, performance_upscaled.",
    },
    "performance_1440p": {
        "test_setup": "Standalone game (-game), 2560x1440 borderless, VSync off, t.MaxFPS 0, editor closed, 150 W GPU software power cap.",
        "output_resolution": "2560x1440",
        "gpu": "NVIDIA GeForce RTX 4080 SUPER",
        "gpu_power_limit_w": 150,
        "gpu_default_power_limit_w": 320,
        "power_cap_active": True,
        "power_cap_note": "nvidia-smi reports Requested/Current 150 W vs Default 320 W and SW Power Cap Active. Raising the limit requires administrator rights and was not performed.",
        "stage2_same_session_baseline": {
            "fps": 20.35,
            "gpu_ms": 45.01,
            "draws": 1079,
            "primitives": 709000,
            "internal": "2560x1440",
            "screen_percentage": 100,
        },
        "native_high": {
            "screen_percentage": 100,
            "internal_render_resolution": "2560x1440",
            "upscaled": False,
            "fps": {"idle": 25.72, "jump": 28.99, "collision": 29.23},
            "frame_ms": {"idle": 38.88, "jump": 34.49, "collision": 35.03},
            "gpu_ms": {"idle": 32.88, "jump": 31.20, "collision": 31.60},
            "draws": {"idle": 1245, "jump": 1218, "collision": 1134},
            "primitives": {"idle": 488000, "jump": 348000, "collision": 187000},
            "target_60fps_native_met": False,
            "note": "Native 1440p at 100% is not a 60 FPS claim on this run; the machine's 150 W cap is the dominant limit.",
        },
        "performance_upscaled": {
            "screen_percentage": 67,
            "internal_render_resolution": "1715x965",
            "output_resolution": "2560x1440",
            "upscaled": True,
            "fps": 72.01,
            "frame_ms": 13.88,
            "gpu_ms": 12.46,
            "draws": 1335,
            "primitives": 500000,
            "target_60fps_met": True,
            "note": "This is the 67% performance preset, not native 1440p; the internal resolution is 1715x965.",
        },
        "ray_tracing_warning_resolved": True,
        "ray_tracing_pool_mb": 1024,
    },
    "validation": {
        "original_city": {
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
            "bytes": 570741,
            "last_write": "2026-11-30 18:21:40",
            "sha256": "7948F5171B747B63166DC5B75AF12AE46C4D0BD599F9596E2C9C87208AFE5C1D",
            "unchanged": True,
        },
        "stage2_level": {
            "bytes": 3588762,
            "last_write": "2026-12-01 17:48:21",
            "sha256": "A542A15932C7DC572D44ABF200B361D3408938C87CF06588724DD6B95BFB2677",
            "unchanged": True,
        },
        "stage3_traffic": "Four cars verified moving in PIE; East_B stopped at x=-2500.63 on the red phase.",
        "stage3_pedestrians": "Five AI pedestrians verified moving between waypoints after runtime navmesh generation.",
        "stage3_signals": "One lens visible per head in PIE; phase changes verified around t=20 s.",
        "captures": {
            "beauty": [
                "stage3_final_hero.png",
                "stage3_final_street.png",
                "stage3_final_corner.png",
                "stage3_final_south.png",
                "stage3_final_aerial.png",
            ],
            "gameplay": [
                "stage3_game_idle_1440p.png",
                "stage3_game_jump_1440p.png",
                "stage3_game_collision_1440p.png",
                "stage3_game_perf_preset_1440p.png",
            ],
            "directory": SHOTS,
        },
    },
    "deferred_priorities": [
        "Replace the remaining box skyline/infill with fully detailed City Sample facade modules.",
        "Storefront interior depth and broader signage/awning variation.",
        "Multi-block grid extension with HLOD/LOD planning and a 4K performance pass.",
        "Native 60 FPS validation at the GPU's default 320 W power limit (requires administrator rights).",
    ],
}

PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("WROTE", PATH)
