"""Stage 0 probe: inspect one City Sample Buildings kit and render a scale test.

Run inside Unreal after the Fab install finishes. This does not modify the
existing city level; it creates and saves a separate probe level.
"""
import math
import os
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
ROOT_CANDIDATES = [
    "/Game/CitySampleBuildings",
    "/Game/Fab/CitySampleBuildings",
    "/Game/CitySampleBuildings/Building/CH/A",
]
PREFERRED_KIT = "kit_bldg_cha_l1_a"


def log(*args):
    print("[PROBE]", *args)


def ensure_dir(path):
    if not unreal.EditorAssetLibrary.does_directory_exist(path):
        unreal.EditorAssetLibrary.make_directory(path)


def find_kit_meshes():
    all_assets = []
    for root in ROOT_CANDIDATES:
        try:
            all_assets = unreal.EditorAssetLibrary.list_assets(root, recursive=True, include_folder=False)
        except Exception:
            all_assets = []
        if all_assets:
            log("using root", root, "assets", len(all_assets))
            break

    if not all_assets:
        # Last resort: scan the content root for the known kit name.
        all_assets = unreal.EditorAssetLibrary.list_assets("/Game", recursive=True, include_folder=False)
        log("fallback scanning /Game:", len(all_assets))

    kit = [p for p in all_assets if PREFERRED_KIT in p.lower() and "/Mesh/" in p]
    if not kit:
        kit = [p for p in all_assets if "CitySampleBuildings" in p and "/Mesh/" in p
               and ("Corner" in p or "Wall" in p or "Entrance" in p)]
    log("kit candidates", len(kit))
    for p in kit[:20]:
        log("  ", p)
    return kit


def mesh_stats(path):
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    if not mesh:
        return None, "load failed"
    info = {"path": path, "name": mesh.get_name()}
    try:
        b = mesh.get_bounds()
        info["extent"] = (b.box_extent.x, b.box_extent.y, b.box_extent.z)
        info["origin"] = (b.origin.x, b.origin.y, b.origin.z)
    except Exception as e:
        info["bounds_error"] = repr(e)
    try:
        info["sections"] = mesh.get_num_sections(0)
        info["materials"] = []
        for i in range(info["sections"]):
            m = mesh.get_material(i)
            info["materials"].append(m.get_name() if m else None)
    except Exception as e:
        info["material_error"] = repr(e)
    try:
        info["lods"] = mesh.get_num_lods()
    except Exception as e:
        info["lods_error"] = repr(e)
    try:
        ns = mesh.get_editor_property("nanite_settings")
        info["nanite"] = ns.enabled if hasattr(ns, "enabled") else str(ns)
    except Exception as e:
        info["nanite_error"] = repr(e)
    try:
        sms = ue.SMS
        info["collision_complexity"] = str(sms.get_collision_complexity(mesh))
        info["simple_collision"] = sms.get_simple_collision_count(mesh)
    except Exception as e:
        info["collision_error"] = repr(e)
    return mesh, info


def spawn_probe(mesh, label, location):
    actor = ue.spawn_static_mesh(mesh.get_path_name().split(".")[0], location, (0, 0, 0),
                                 label, folder="City/Benchmark/Probe")
    # Put the bottom of the local bounds on the ground.
    try:
        b = mesh.get_bounds()
        actor.set_actor_location(unreal.Vector(location[0], location[1], b.box_extent.z - b.origin.z), False, False)
    except Exception:
        pass
    return actor


def run():
    ensure_dir("/Game/City/Benchmark/Levels")
    ensure_dir("/Game/City/Benchmark/Props")
    ensure_dir("/Game/City/Benchmark/Materials")

    meshes = find_kit_meshes()
    if not meshes:
        log("NO CITY SAMPLE MESHES FOUND")
        return "no meshes"

    # Pick one corner, wall and entrance from the preferred kit; prefer the first N1 variant.
    def pick(kind):
        candidates = [p for p in meshes if kind.lower() in p.lower()]
        return sorted(candidates)[0] if candidates else None

    selected = [p for p in (pick("Corner"), pick("Wall"), pick("Entrance")) if p]
    if not selected:
        selected = sorted(meshes)[:3]
    log("selected", selected)

    if unreal.EditorAssetLibrary.does_asset_exist(PROBE_LEVEL):
        unreal.EditorAssetLibrary.delete_asset(PROBE_LEVEL)
    ok = ue.LES.new_level(PROBE_LEVEL, False)
    log("new_level", ok)
    if not ok:
        log("ABORT: new_level failed; the current level was not modified")
        return "abort: new_level failed"

    # Simple ground, reference block and environment.
    ue.setup_environment()
    try:
        floor_mat = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/M_Sidewalk")
        floor = ue.spawn_static_mesh("/Engine/BasicShapes/Plane", (0, 0, 0), (0, 0, 0),
                                     "PROBE_Ground", material_override=[floor_mat],
                                     folder="City/Benchmark/Probe")
        floor.set_actor_scale3d(unreal.Vector(60, 60, 1))
    except Exception as e:
        log("floor", e)

    try:
        ref_mat = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/M_Trim_LightStone")
        ref = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", (-700, 700, 90), (0, 0, 0),
                                   "PROBE_1m8_Reference", material_override=[ref_mat],
                                   folder="City/Benchmark/Probe")
        ref.set_actor_scale3d(unreal.Vector(1.8, 1.8, 1.8))
        label = ue.spawn_actor(unreal.TextRenderActor, (-700, 700, 230), (0, 90, 0),
                               "PROBE_Label_1m8", "City/Benchmark/Probe")
        label.text_render.set_editor_property("text", "1.8 m")
        label.text_render.set_editor_property("world_size", 28.0)
    except Exception as e:
        log("reference", e)

    infos = []
    x = -900
    for path in selected:
        mesh, info = mesh_stats(path)
        if not mesh:
            infos.append({"path": path, "error": info})
            continue
        infos.append(info)
        ext = info.get("extent", (300, 300, 300))
        spacing = max(900.0, ext[0] * 0.65 + 500.0)
        spawn_probe(mesh, "PROBE_" + mesh.get_name(), (x, 0, 0))
        x += spacing

    # Light the +Y facade and fill the shaded side.
    for a in ue.EAS.get_all_level_actors():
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

    ue.save_level()
    shots = []
    try:
        shots.append(cap.capture_view("probe_overview_front", (1300, 2800, 1200), (0, 0, 500), 1600, 900, 65.0))
        shots.append(cap.capture_view("probe_overview_back", (1300, -2800, 1200), (0, 0, 500), 1600, 900, 65.0))
        shots.append(cap.capture_view("probe_close_front", (500, 1700, 550), (-500, 0, 450), 1600, 900, 55.0))
        shots.append(cap.capture_view("probe_close_back", (500, -1700, 550), (-500, 0, 450), 1600, 900, 55.0))
    except Exception as e:
        log("capture error", e)

    for info in infos:
        log(info)
    log("screenshots", shots)
    ue.save_level()

    # Return to the existing city level after saving the probe.
    try:
        ue.LES.load_level(ue.LEVEL_PATH, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    except Exception as e:
        log("return to city failed", e)

    return {"assets": selected, "infos": infos, "screenshots": shots}


if __name__ == "__main__":
    print(run())
