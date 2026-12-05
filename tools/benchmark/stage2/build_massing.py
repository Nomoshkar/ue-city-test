"""Build Stage 2 massing: 20 street-wall modules and 6 set-back tall masses.

Runs inside the open Unreal editor through tools/ue_remote.py.  Every actor is
prefixed ST2_ so reruns replace previous Stage 2 content without touching the
Stage 1 hero, tower, ground or road markings.
"""
import json
import math
import os
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2")

import stage2_layout as L
import unreal_city.ue_helpers as ue

EAS = ue.EAS
LES = ue.LES
EAL = unreal.EditorAssetLibrary

PLAN_PATH = os.path.join(L.STAGE2_ROOT, "stage2_plan.json")
FOLDER_ROOT = "City/Stage2"


def log(*a):
    print("[ST2]", *a, flush=True)


def ensure_level():
    world = LES.get_current_level()
    path = world.get_path_name() if world else ""
    if not path.startswith(L.LEVEL + "."):
        raise RuntimeError("Stage 2 level is not current: %s" % path)
    log("level", path)


def remove_stage2():
    removed = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:
            continue
        if label.startswith("ST2_"):
            EAS.destroy_actor(a)
            removed += 1
    log("removed", removed)
    return removed


def spawn_prefab(path, loc, yaw, scale, label, folder):
    bp = EAL.load_asset(path)
    if not bp:
        raise RuntimeError("missing prefab " + path)
    actor = EAS.spawn_actor_from_class(
        bp.generated_class(),
        unreal.Vector(loc[0], loc[1], loc[2]),
        unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0))
    actor.set_actor_label(label)
    actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], scale[2]))
    try:
        actor.set_folder_path(folder)
    except Exception:
        pass
    return actor


def visible_world_bounds(actor):
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    n = 0
    for comp in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh or comp.get_instance_count() == 0:
            continue
        b = mesh.get_bounds()
        c, e = b.origin, b.box_extent
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            n += 1
            for sx in (-1.0, 1.0):
                for sy in (-1.0, 1.0):
                    for sz in (-1.0, 1.0):
                        p = t.transform_location(unreal.Vector(c.x + sx * e.x,
                                                               c.y + sy * e.y,
                                                               c.z + sz * e.z))
                        for axis, value in enumerate((p.x, p.y, p.z)):
                            lo[axis] = min(lo[axis], value)
                            hi[axis] = max(hi[axis], value)
    if n == 0:
        return None
    return lo, hi


def blocker(label, bmin, bmax, folder=FOLDER_ROOT + "/Collision"):
    center = [(bmin[i] + bmax[i]) / 2.0 for i in range(3)]
    size = [max(1.0, bmax[i] - bmin[i]) for i in range(3)]
    actor = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", center, (0, 0, 0),
                                 "ST2_Block_" + label, folder=folder)
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    actor.set_actor_hidden(True)
    actor.set_actor_hidden_in_game(True)
    comp = actor.static_mesh_component
    comp.set_collision_profile_name("BlockAll")
    comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    return actor


def build_item(item, is_tall):
    block = item["label"].split("_")[2] if not is_tall else "Tall"
    folder = FOLDER_ROOT + "/Buildings/" + (block if not is_tall else "Tall")
    actors = [spawn_prefab(item["main"], item["loc"], item["yaw"],
                           item["scale"], item["label"], folder)]
    if item.get("base"):
        actors.append(spawn_prefab(item["base"], item["loc"], item["yaw"],
                                   item["scale"], item["label"] + "_Base", folder))
    measured = [visible_world_bounds(a) for a in actors]
    mlo = [min(m[0][i] for m in measured if m) for i in range(3)]
    mhi = [max(m[1][i] for m in measured if m) for i in range(3)]
    plan_lo = item["aabb_min"]
    plan_hi = item["aabb_max"]
    delta = max(abs(mlo[i] - plan_lo[i]) for i in range(3)) if all(measured) else 9999.0
    delta = max(delta, max(abs(mhi[i] - plan_hi[i]) for i in range(3))) if all(measured) else delta
    if delta > 30.0:
        log("BOUNDS DRIFT", item["label"], "measured", [round(v) for v in mlo + mhi],
            "plan", plan_lo + plan_hi)
    blocker(item["label"], mlo, mhi)
    return actors, mlo, mhi


def run():
    ensure_level()
    remove_stage2()
    plan = json.load(open(PLAN_PATH, encoding="utf-8"))
    total_components = 0
    total_instances = 0
    loft = []

    for item in plan["buildings"]:
        actors, mlo, mhi = build_item(item, False)
        loft.append((item["label"], item["key"], item["loc"], item["yaw"], item["scale"][0], mlo, mhi))
        for a in actors:
            total_components += len(a.get_components_by_class(unreal.InstancedStaticMeshComponent))
            total_instances += sum(c.get_instance_count() for c in
                                   a.get_components_by_class(unreal.InstancedStaticMeshComponent))
    for item in plan["talls"]:
        actors, mlo, mhi = build_item(item, True)
        loft.append((item["label"], item["key"], item["loc"], item["yaw"], 1.0, mlo, mhi))
        for a in actors:
            total_components += len(a.get_components_by_class(unreal.InstancedStaticMeshComponent))
            total_instances += sum(c.get_instance_count() for c in
                                   a.get_components_by_class(unreal.InstancedStaticMeshComponent))

    ue.save_level()
    log("spawned", len(plan["buildings"]), "low modules and", len(plan["talls"]), "tall masses")
    log("ISM components", total_components, "instances", total_instances)

    report = []
    for row in loft:
        report.append({
            "label": row[0], "key": row[1], "loc": row[2], "yaw": row[3],
            "scale_x": round(row[4], 4),
            "visible_min": [round(v, 1) for v in row[5]],
            "visible_max": [round(v, 1) for v in row[6]],
        })
    out = os.path.join(L.STAGE2_ROOT, "stage2_massing_report.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"components": total_components, "instances": total_instances,
                   "buildings": report}, fh, indent=1)
    log("WROTE", out)
    return "OK"


if __name__ == "__main__":
    print(run())
