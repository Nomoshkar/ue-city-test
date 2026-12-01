"""Add shop-window glow and stronger base anchoring, then recapture."""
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
MEL = unreal.MaterialEditingLibrary
MAT = unreal.MaterialProperty
MAT_ROOT = "/Game/City/Benchmark/Materials"


def make_glow():
    path = MAT_ROOT + "/M_Bench_ShopGlow"
    ue.delete_asset(path)
    mat = ue.AT.create_asset("M_Bench_ShopGlow", MAT_ROOT, unreal.Material, unreal.MaterialFactoryNew())
    try:
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    except Exception:
        pass
    col = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -200)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(1.0, 0.58, 0.28, 1.0))
    strength = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 40)
    strength.set_editor_property("parameter_name", "Strength")
    strength.set_editor_property("default_value", 8.0)
    mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -320, -80)
    MEL.connect_material_expressions(col, "", mul, "A")
    MEL.connect_material_expressions(strength, "", mul, "B")
    MEL.connect_material_property(mul, "", MAT.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat)
    ue.save_asset(path)
    return mat


def run():
    ok = ue.LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    print("[SHOP] load", ok)
    if not ok:
        return "load failed"
    glow = make_glow()
    stone = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Trim_LightStone")

    # Replace the thin plinth with a visible stone base.
    for a in list(ue.EAS.get_all_level_actors()):
        if a.get_actor_label() in ("BENCH_PlinthS", "BENCH_PlinthW"):
            ue.EAS.destroy_actor(a)
    bc.cube("BENCH_BaseS", (3402, 1320, 95), (4100, 60, 160), stone, "City/Benchmark/Props")
    bc.cube("BENCH_BaseW", (1320, 5696, 95), (60, 8700, 160), stone, "City/Benchmark/Props")

    # Warm storefront panes on the south facade.
    for i, x in enumerate((2100, 3000, 3900, 4800)):
        bc.cube("BENCH_ShopGlow_" + str(i), (x, 1344, 250), (250, 4, 120), glow,
                "City/Benchmark/Props", collision=False)
    # Entrance glow.
    bc.cube("BENCH_DoorGlow", (3402, 1344, 250), (170, 4, 200), glow,
            "City/Benchmark/Props", collision=False)

    # Stronger practical fill in front of the shopfronts.
    for i, x in enumerate((2400, 3600, 4800)):
        fill = ue.spawn_actor(unreal.PointLight, (x, 1200, 320), (0, 0, 0),
                              "BENCH_ShopWash_" + str(i), "City/Benchmark/Lighting")
        c = fill.light_component
        c.set_editor_property("intensity", 2600.0)
        c.set_editor_property("attenuation_radius", 1300.0)
        c.set_editor_property("light_color", unreal.Color(r=255, g=215, b=165, a=255))
        try:
            c.set_editor_property("cast_shadows", False)
        except Exception:
            pass

    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("benchmark7_hero", (-3000, -4200, 850), (3000, 3200, 900), 60.0),
        ("benchmark7_street", (-1200, -1600, 170), (2200, 1900, 550), 66.0),
        ("benchmark7_storefront", (400, -900, 210), (2100, 1350, 380), 62.0),
        ("benchmark7_aerial", (-7000, -9000, 4000), (3000, 3000, 600), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            print("[SHOP] capture", name, exc)
    print("[SHOP] shots", shots)
    ue.save_level()
    return shots


if __name__ == "__main__":
    print(run())
