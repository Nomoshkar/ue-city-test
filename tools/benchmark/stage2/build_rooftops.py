"""Dress Stage 2 flat roofs and fill the empty interior lots.

Rooftop units are purely visual (no collision) and are instanced in three
HISM groups: concrete penthouses/AC units, dark metal vents, and water tanks.
The interior infill masses use the same procedural window material as the
horizon so the aerial view reads as a continuous downtown block instead of
open dark ground behind the street walls.
"""
import json
import os
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2")

import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
BP_GROUP = "/Game/City/Blueprints/BP_CityInstanceGroup"
FOLDER = "City/Stage2/Rooftops"
MI_DIR = "/Game/City/Stage2/Materials"
CUBE = "/Engine/BasicShapes/Cube"
CYLINDER = "/Engine/BasicShapes/Cylinder"
REPORT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\stage2_massing_report.json"

GROUPS = {}

# Interior infill: (x, y, height m, width m, depth m).  All sit in the
# courtyards behind the 20-24 m street walls so they never change the
# pedestrian street elevations; they only close the block from above.
INFILL = [
    (-9450, 6100, 28, 34, 36),
    (-7000, 10050, 24, 30, 28),
    (5050, -10700, 26, 36, 22),
    (10100, -9500, 30, 28, 22),
    (-6500, -9700, 26, 40, 26),
    (-10500, -10100, 23, 26, 24),
    (9050, 10850, 27, 50, 20),
]


def log(*a):
    print("[ST2R]", *a, flush=True)


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ST2_Roof_"):
                EAS.destroy_actor(a)
                n += 1
        except Exception:
            pass
    return n


def group(label, mesh_path, material):
    if label in GROUPS:
        return GROUPS[label]
    bp = EAL.load_asset(BP_GROUP)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    actor.set_actor_label(label)
    actor.set_folder_path(FOLDER)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    hism.set_static_mesh(EAL.load_asset(mesh_path))
    hism.set_material(0, material)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    try:
        hism.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    GROUPS[label] = hism
    return hism


def box(hism, x, y, base_z, h, w, d, yaw=0.0):
    hism.add_instance(unreal.Transform(
        location=unreal.Vector(float(x), float(y), float(base_z) + h * 50.0),
        rotation=unreal.Rotator(pitch=0.0, yaw=float(yaw), roll=0.0),
        scale=unreal.Vector(float(w), float(d), float(h))), world_space=False)


def tank(hism, x, y, base_z, diameter, height):
    hism.add_instance(unreal.Transform(
        location=unreal.Vector(float(x), float(y), float(base_z) + height * 50.0),
        rotation=unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0),
        scale=unreal.Vector(float(diameter), float(diameter), float(height))),
        world_space=False)


def clamp_inside(value, lo, hi, margin):
    if hi - lo <= margin * 2.0:
        return (lo + hi) * 0.5
    return max(lo + margin, min(hi - margin, value))


def run():
    removed = remove()
    GROUPS.clear()
    concrete = EAL.load_asset("/Game/City/Materials/Instances/M_Concrete_Gray")
    metal = EAL.load_asset("/Game/City/Materials/Instances/M_Metal_Dark")
    windows = EAL.load_asset(MI_DIR + "/M_Skyline_Windows")
    if not concrete or not metal or not windows:
        raise RuntimeError("missing rooftop material")

    infill = group("ST2_Roof_Infill", CUBE, windows)
    for x, y, h, w, d in INFILL:
        box(infill, x, y, 15.0, h, w, d)

    conc = group("ST2_Roof_Concrete", CUBE, concrete)
    vents = group("ST2_Roof_Metal", CUBE, metal)
    tanks = group("ST2_Roof_Tank", CYLINDER, metal)

    report = json.load(open(REPORT, encoding="utf-8"))
    targets = []
    for b in report["buildings"]:
        if b["label"].startswith("ST2_Low_"):
            targets.append((b, 3))
        elif b["label"].startswith("ST2_Tall_"):
            targets.append((b, 5))
    # the infill boxes are broad and flat too
    for x, y, h, w, d in INFILL:
        targets.append(({"visible_min": [x - w * 50.0, y - d * 50.0, 15.0],
                         "visible_max": [x + w * 50.0, y + d * 50.0, 15.0 + h * 100.0]}, 2))

    for b, count in targets:
        lo = b["visible_min"]
        hi = b["visible_max"]
        top = hi[2]
        dx = hi[0] - lo[0]
        dy = hi[1] - lo[1]
        # keep equipment away from the parapet
        margin = 2.8
        # unit positions as fractions of the roof rectangle
        spots = [(0.30, 0.34), (0.70, 0.30), (0.44, 0.70), (0.62, 0.58), (0.26, 0.60)]
        for i in range(count):
            fx, fy = spots[i % len(spots)]
            px = clamp_inside(lo[0] + dx * fx, lo[0], hi[0], margin)
            py = clamp_inside(lo[1] + dy * fy, lo[1], hi[1], margin)
            if i % 2 == 0:
                # concrete AC/penthouse
                box(conc, px, py, top + 3.0, 1.6, 2.8, 2.1)
                box(vents, px + 1.8, py, top + 3.0, 0.55, 1.0, 0.7)
            else:
                box(vents, px, py, top + 3.0, 0.9, 2.2, 1.4, 0.0)
                box(conc, px + 0.4, py + 1.6, top + 3.0, 0.9, 1.1, 1.1)
        # water tanks on the broad roofs
        if dx > 1800.0 and dy > 1200.0 and (b.get("label", "").startswith("ST2_Tall") or len(INFILL)):
            tx = clamp_inside(lo[0] + dx * 0.78, lo[0], hi[0], 3.5)
            ty = clamp_inside(lo[1] + dy * 0.75, lo[1], hi[1], 3.5)
            tank(tanks, tx, ty, top + 3.0, 2.2, 2.9)
            # simple support legs / hatch
            box(vents, tx - 0.7, ty - 0.7, top + 3.0, 0.45, 0.25, 0.25)
            box(vents, tx + 0.7, ty + 0.7, top + 3.0, 0.45, 0.25, 0.25)

    ue.save_level()
    log("removed", removed, "infill", len(INFILL))
    for label, hism in GROUPS.items():
        log("GROUP", label, hism.get_instance_count())
    log("SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())
