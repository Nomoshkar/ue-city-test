"""Anchor the hero base, add storefront fill, and recapture a brighter street view."""
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
import benchmark.build_corner as bc
importlib.reload(ue)
importlib.reload(cap)
importlib.reload(bc)

LEVEL = "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v3"


def run():
    ok = ue.LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    print("[ANCHOR] load", ok)
    if not ok:
        return "load failed"

    # Brighter, higher daylight.
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-48, yaw=90, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 9.0)
            c.set_editor_property("temperature", 5400.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=247, b=230, a=255))
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 3.0)
            try:
                c.recapture_sky()
            except Exception:
                pass
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 1.2)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.2)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.35)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.1)
            a.set_editor_property("settings", s)

    # Stone plinth around the hero's public faces.
    stone = bc.load_mi("MI_Bench_Paint_White")
    stone_mat = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Trim_LightStone")
    for name, center, size in (
        ("PlinthS", (3402, 1320, 30), (4100, 60, 30)),
        ("PlinthW", (1320, 5696, 30), (60, 8700, 30)),
    ):
        bc.cube("BENCH_" + name, center, size, stone_mat, "City/Benchmark/Props")

    # Warm practical light along the storefronts.
    for i, x in enumerate((2400, 3400, 4400)):
        fill = ue.spawn_actor(unreal.PointLight, (x, 1250, 320), (0, 0, 0),
                              "BENCH_ShopFill_" + str(i), "City/Benchmark/Lighting")
        c = fill.light_component
        c.set_editor_property("intensity", 2000.0)
        c.set_editor_property("attenuation_radius", 1100.0)
        c.set_editor_property("light_color", unreal.Color(r=255, g=218, b=170, a=255))
        try:
            c.set_editor_property("cast_shadows", False)
        except Exception:
            pass

    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("benchmark6_hero", (-4000, -5200, 900), (3000, 3000, 900), 60.0),
        ("benchmark6_street", (-1500, -2000, 170), (2200, 2000, 650), 68.0),
        ("benchmark6_storefront", (-200, -1500, 250), (2000, 1300, 400), 65.0),
        ("benchmark6_aerial", (-7000, -9000, 4000), (3000, 3000, 600), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            print("[ANCHOR] capture", name, exc)
    print("[ANCHOR] shots", shots)
    ue.save_level()
    return shots


if __name__ == "__main__":
    print(run())
