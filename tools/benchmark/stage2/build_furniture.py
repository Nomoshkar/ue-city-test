"""Build Stage 2 sidewalk furniture, road paint details and small props.

Everything is instanced through BP_CityInstanceGroup HISM actors so the whole
furniture layer costs one draw batch per prop type.  Positions follow the four
street walls of the Stage 2 block; the SW pocket plaza gets benches, cafe
tables, lamps and planters.  Collision is left off so the player never snags on
street clutter while the building blockers remain authoritative.
"""
import math
import os
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2")

import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
BP_GROUP = "/Game/City/Blueprints/BP_CityInstanceGroup"
FOLDER = "City/Stage2/Furniture"
MI_DIR = "/Game/City/Stage2/Materials"

P = "/Game/City/Meshes/Props/"
PH = "/Game/City/Benchmark/Imported/PolyHaven/Props/"
TREE = PH + "tree_small_02_4k/StaticMeshes/tree_small_02_4k"
PLAZA_LAMP = PH + "street_lamp_01_4k/StaticMeshes/street_lamp_01_4k"

# (axis, fixed, start, end, side)  axis x = run along X at fixed Y.
RUNS = [
    ("x", 1620.0, -11400.0, -2600.0, "N"),
    ("x", 1620.0, 6600.0, 11400.0, "N"),
    ("x", -1620.0, -11400.0, -3600.0, "S"),
    ("x", -1620.0, 2600.0, 11400.0, "S"),
    ("y", 1620.0, -11400.0, -2600.0, "E"),
    ("y", 1620.0, 2600.0, 11400.0, "E"),
    ("y", -1620.0, -11400.0, -3600.0, "W"),
    ("y", -1620.0, 2600.0, 11400.0, "W"),
]

YAW = {"N": 0.0, "S": 180.0, "E": 270.0, "W": 90.0}
LIGHT_YAW = {"N": 270.0, "S": 90.0, "E": 180.0, "W": 0.0}
GROUND = 15.0

GROUPS = {}


def log(*a):
    print("[ST2U]", *a, flush=True)


def remove_stage2():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ST2_Furn_"):
                EAS.destroy_actor(a)
                n += 1
        except Exception:
            pass
    return n


def pmi(name, color, roughness=0.65, metallic=0.0):
    path = MI_DIR + "/" + name
    if EAL.does_asset_exist(path):
        return EAL.load_asset(path)
    mi = ue.create_material_instance(name, EAL.load_asset("/Game/City/Materials/M_City_Surface"),
                                     base_color=color, roughness=roughness, metallic=metallic,
                                     folder=MI_DIR)
    return mi


def group(label, mesh, material=None):
    if label in GROUPS:
        return GROUPS[label]
    bp = EAL.load_asset(BP_GROUP)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    actor.set_actor_label(label)
    actor.set_folder_path(FOLDER)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    m = EAL.load_asset(mesh)
    if not m:
        raise RuntimeError("missing mesh " + mesh)
    hism.set_static_mesh(m)
    if material is not None:
        hism.set_material(0, material)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    try:
        hism.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    GROUPS[label] = hism
    return hism


def add(hism, x, y, z, yaw=0.0, scale=(1.0, 1.0, 1.0)):
    hism.add_instance(unreal.Transform(location=unreal.Vector(x, y, z),
                                       rotation=unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0),
                                       scale=unreal.Vector(*scale)), world_space=False)


def along(axis, fixed, start, end, spacing, offset):
    """Yield (x, y) positions along a run, inset by offset at both ends."""
    lo, hi = min(start, end), max(start, end)
    first = lo + offset
    n = int((hi - offset - first) / spacing) + 1
    for i in range(max(0, n)):
        v = first + i * spacing
        if v > hi - offset + 0.1:
            break
        yield (v, fixed) if axis == "x" else (fixed, v)


def build(plan):
    dark_metal = pmi("M_Streetlight_Dark", (0.018, 0.030, 0.026, 1.0), 0.42, 0.55)
    tree = group("ST2_Furn_Tree", TREE)
    pit = group("ST2_Furn_TreePit", P + "SM_TreePit")
    light = group("ST2_Furn_Streetlight", P + "SM_Streetlight", dark_metal)
    plamp = group("ST2_Furn_PlazaLamp", PLAZA_LAMP)
    bench = group("ST2_Furn_Bench", P + "SM_Bench")
    trash = group("ST2_Furn_Trash", P + "SM_TrashCan")
    hydrant = group("ST2_Furn_Hydrant", P + "SM_Hydrant")
    meter = group("ST2_Furn_Meter", P + "SM_ParkingMeter")
    bollard = group("ST2_Furn_Bollard", P + "SM_Bollard")
    planter = group("ST2_Furn_Planter", P + "SM_Planter")
    news = group("ST2_Furn_Newsbox", P + "SM_NewspaperBox")
    mail = group("ST2_Furn_Mailbox", P + "SM_Mailbox")
    shelter = group("ST2_Furn_Shelter", P + "SM_BusShelter")
    cafe = group("ST2_Furn_Cafe", P + "SM_CafeTable")
    dumpster = group("ST2_Furn_Dumpster", P + "SM_Dumpster")
    grate = group("ST2_Furn_Grate", P + "SM_Grate")
    manhole = group("ST2_Furn_Manhole", P + "SM_Manhole")
    drain = group("ST2_Furn_StormDrain", P + "SM_StormDrain")

    white = pmi("M_Paint_White", (0.72, 0.72, 0.70, 1.0))
    yellow = pmi("M_Paint_Yellow", (0.55, 0.40, 0.03, 1.0))
    stopbar = group("ST2_Furn_StopBar", "/Engine/BasicShapes/Cube", white)
    tactile = group("ST2_Furn_Tactile", "/Engine/BasicShapes/Cube", yellow)

    counts = {}
    def bump(k):
        counts[k] = counts.get(k, 0) + 1

    # trees + pits along every street wall
    ti = 0
    for axis, fixed, a, b, side in RUNS:
        for x, y in along(axis, fixed, a, b, 850.0, 260.0):
            s = 1.10 + 0.055 * (ti % 7)
            add(tree, x, y, GROUND, (ti * 47.0) % 360.0, (s, s, s * (0.94 + 0.03 * (ti % 5))))
            add(pit, x, y, GROUND + 0.5, side in ("E", "W") and 90.0 or 0.0)
            ti += 1
            bump("tree")

    # streetlights and benches on every wall
    for axis, fixed, a, b, side in RUNS:
        for x, y in along(axis, fixed, a, b, 2650.0, 620.0):
            add(light, x, y, GROUND, LIGHT_YAW[side])
            bump("light")
        for x, y in along(axis, fixed, a, b, 3450.0, 1900.0):
            add(bench, x, y, GROUND, YAW[side])
            bump("bench")
        for x, y in along(axis, fixed, a, b, 6400.0, 3200.0):
            add(planter, x, y, GROUND, YAW[side])
            bump("planter")

    # parking meters on the two E-W kerbs
    for axis, fixed, a, b, side in RUNS:
        if side not in ("N", "S"):
            continue
        for x, y in along(axis, fixed, a, b, 1150.0, 950.0):
            add(meter, x, y, GROUND, 90.0 if side == "N" else 270.0)
            bump("meter")

    # trash cans next to alternate benches
    for axis, fixed, a, b, side in RUNS:
        for k, (x, y) in enumerate(along(axis, fixed, a, b, 6900.0, 2200.0)):
            if axis == "x":
                add(trash, x, y, GROUND)
            else:
                add(trash, x, y, GROUND)
            bump("trash")

    # hydrants near the corners
    for hx, hy in ((-1550, 2200), (1550, 2200), (-1550, -2200), (1550, -2200),
                   (2200, -1550), (2200, 1550), (-2200, -1550), (-2200, 1550)):
        add(hydrant, hx, hy, GROUND)
        bump("hydrant")

    # newspaper boxes at corners
    for base, yaw in (((-2350, 1820), 0.0), ((2250, -1820), 180.0),
                      ((1820, 2350), 270.0), ((-1820, -2350), 90.0)):
        for i in range(3):
            if yaw in (0.0, 180.0):
                add(news, base[0] + i * 58.0, base[1], GROUND, yaw)
            else:
                add(news, base[0], base[1] + i * 58.0, GROUND, yaw)
            bump("news")
    for x, y, yaw in ((-2100, 1820, 0.0), (2050, -1820, 180.0),
                      (1820, -2100, 270.0), (-1820, 2050, 90.0)):
        add(mail, x, y, GROUND, yaw)
        bump("mail")

    # pocket plaza: lamps, benches, cafe tables, planters, dumpster
    for x, y in ((-2050, -2650), (-2650, -2050), (-2900, -2900), (-2000, -2000)):
        add(plamp, x, y, GROUND, 0.0)
        bump("plaza_lamp")
    for x, y, yaw in ((-2350, -2100, 0.0), (-2700, -2350, 90.0), (-2100, -2700, 180.0)):
        add(cafe, x, y, GROUND, yaw)
        bump("cafe")
    for x, y, yaw in ((-2850, -2050, 270.0), (-2050, -2850, 0.0)):
        add(bench, x, y, GROUND, yaw)
        bump("plaza_bench")
    add(dumpster, -2920, -2920, GROUND, 45.0)
    bump("dumpster")

    # bus shelters
    add(shelter, 4300, -1620, GROUND, 0.0)
    add(shelter, -7400, 1620, GROUND, 180.0)
    bump("shelter")

    # bollards along the plaza edge and corner curb
    for x in (-1900, -2100, -2300, -2500, -2700, -2900):
        add(bollard, x, -1900, GROUND)
        bump("bollard")
    for y in (-2100, -2300, -2500, -2700, -2900):
        add(bollard, -1900, y, GROUND)
        bump("bollard")
    for x, y in ((1500, 1500), (-1500, 1500), (1500, -1500), (-1500, -1500)):
        add(bollard, x, y, GROUND)
        bump("bollard")

    # sidewalk service grates near the building line
    for x, y, yaw in ((-9000, 1900, 0), (-5000, 1900, 0), (7200, 1900, 0),
                      (10200, 1900, 0), (-9000, -1900, 0), (7200, -1900, 0),
                      (1900, -9000, 90), (1900, 7200, 90)):
        add(grate, x, y, GROUND + 0.5, yaw)
        bump("grate")

    # manholes on the carriageway
    for x, y in ((620, 3600), (-620, -3600), (3600, 620), (-3600, -620),
                 (620, 7600), (-620, -7600), (7600, 620), (-7600, -620)):
        add(manhole, x, y, 0.2, 0.0)
        bump("manhole")

    # storm drains against the kerbs
    for x in (-3400, -6800, -9800, 3400, 6800, 9800):
        add(drain, x, 1392, 0.15, 0.0)
        add(drain, x, -1392, 0.15, 0.0)
        bump("drain"); bump("drain")
    for y in (-3400, -6800, -9800, 3400, 6800, 9800):
        add(drain, 1392, y, 0.15, 90.0)
        add(drain, -1392, y, 0.15, 90.0)
        bump("drain"); bump("drain")

    # stop bars before each crosswalk
    for x, y, yaw in ((672, -2240, 0.0), (-672, 2240, 0.0),
                      (-2240, -672, 90.0), (2240, 672, 90.0)):
        if yaw == 0.0:
            add(stopbar, x, y, 0.2, 0.0, (13.0, 0.45, 0.02))
        else:
            add(stopbar, x, y, 0.2, 0.0, (0.45, 13.0, 0.02))
        bump("stopbar")

    # tactile pads at the corner ramps
    for x, y in ((1470, 1470), (-1470, 1470), (1470, -1470), (-1470, -1470)):
        add(tactile, x, y, GROUND + 0.3, 45.0, (1.5, 1.5, 0.04))
        bump("tactile")

    log("counts", counts)
    log("groups", len(GROUPS))


def run():
    remove_stage2()
    GROUPS.clear()
    build(None)
    ue.save_level()
    for label, hism in GROUPS.items():
        log("GROUP", label, hism.get_instance_count())
    log("SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())
