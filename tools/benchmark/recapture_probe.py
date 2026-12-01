"""Recapture the saved Stage 0 probe level without touching the city level."""
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
importlib.reload(ue)
importlib.reload(cap)

PROBE_LEVEL = "/Game/City/Benchmark/Levels/Lvl_ImportProbe"
CITY_LEVEL = ue.LEVEL_PATH


def log(*args):
    print("[RECAP]", *args)


def run():
    ok = ue.LES.load_level(PROBE_LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    log("load probe", ok)
    if not ok:
        return "load failed"

    # Neutral floor and brighter, front-lit environment.
    for a in ue.EAS.get_all_level_actors():
        lab = a.get_actor_label()
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-35, yaw=270, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 12.0)
            c.set_editor_property("temperature", 5600.0)
            c.set_editor_property("use_temperature", True)
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 2.0)
            try:
                c.recapture_sky()
            except Exception:
                pass
        elif lab == "PROBE_Ground":
            mat = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/M_Sidewalk")
            if mat:
                a.static_mesh_component.set_material(0, mat)
        elif lab in ("PROBE_1m8_Reference", "PROBE_Label_1m8"):
            if lab == "PROBE_1m8_Reference":
                a.set_actor_location(unreal.Vector(-700, 700, 90), False, False)
            else:
                a.set_actor_location(unreal.Vector(-700, 700, 230), False, False)

    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("probe2_overview_posY", (1300, 2800, 1200), (0, 0, 500), 65.0),
        ("probe2_overview_negY", (1300, -2800, 1200), (0, 0, 500), 65.0),
        ("probe2_close_posY", (400, 1600, 520), (-500, 0, 420), 55.0),
        ("probe2_close_negY", (400, -1600, 520), (-500, 0, 420), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            log("capture error", name, exc)
    log("shots", shots)
    ue.save_level()
    try:
        ue.LES.load_level(CITY_LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    except Exception as exc:
        log("return failed", exc)
    return shots


if __name__ == "__main__":
    print(run())
