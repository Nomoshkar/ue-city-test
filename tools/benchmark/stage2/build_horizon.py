"""Close the four street-end vistas with a horizon ground plane and skyline.

The playable block sits on a 240 m Stage 1 base.  Beyond it, a very large
ground plane removes the "world edge" and two instanced box batches suggest
the surrounding city: mid-rise blocks that continue the street walls and a
ring of distant towers on the street axes.  Everything is scenery outside the
gameplay bounds and instanced in two HISM groups (one draw batch each).
"""
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2")

import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
AT = ue.AT
MEL = ue.MEL
BP_GROUP = "/Game/City/Blueprints/BP_CityInstanceGroup"
FOLDER = "City/Stage2/Horizon"
MI_DIR = "/Game/City/Stage2/Materials"
CUBE = "/Engine/BasicShapes/Cube"

GROUPS = {}


def log(*a):
    print("[ST2H]", *a, flush=True)


def mi(name, color, roughness, metallic):
    path = MI_DIR + "/" + name
    if EAL.does_asset_exist(path):
        asset = EAL.load_asset(path)
    else:
        asset = AT.create_asset(name, MI_DIR, unreal.MaterialInstanceConstant,
                                unreal.MaterialInstanceConstantFactoryNew())
    parent = EAL.load_asset("/Game/City/Materials/M_City_Surface")
    MEL.set_material_instance_parent(asset, parent)
    MEL.set_material_instance_vector_parameter_value(asset, "BaseColor",
                                                     unreal.LinearColor(*color))
    MEL.set_material_instance_scalar_parameter_value(asset, "Roughness", roughness)
    MEL.set_material_instance_scalar_parameter_value(asset, "Metallic", metallic)
    MEL.update_material_instance(asset)
    EAL.save_loaded_asset(asset)
    return asset


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            label = a.get_actor_label()
            if label.startswith("ST2_Horizon_") or label == "ST2_Ground_Horizon":
                EAS.destroy_actor(a)
                n += 1
        except Exception:
            pass
    return n


def group(label, mesh, material):
    if label in GROUPS:
        return GROUPS[label]
    bp = EAL.load_asset(BP_GROUP)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    actor.set_actor_label(label)
    actor.set_folder_path(FOLDER)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    m = EAL.load_asset(mesh)
    hism.set_static_mesh(m)
    hism.set_material(0, material)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    try:
        hism.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    GROUPS[label] = hism
    return hism


def add_box(hism, x, y, h, w, d, yaw=0.0):
    """Box with footprint w x d metres and height h metres, base on z=0."""
    hism.add_instance(unreal.Transform(
        location=unreal.Vector(float(x), float(y), h * 50.0 - 60.0),
        rotation=unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0),
        scale=unreal.Vector(float(w), float(d), float(h))), world_space=False)


def run():
    removed = remove()
    GROUPS.clear()

    ground_mat = mi("M_Ground_Dark", (0.026, 0.022, 0.018, 1.0), 0.95, 0.0)
    windows = EAL.load_asset("/Game/City/Stage2/Materials/M_Skyline_Windows")
    if not windows:
        raise RuntimeError("missing M_Skyline_Windows")

    # very large ground plane, top 2 cm below the road surface
    plane = ue.spawn_static_mesh(CUBE, (0.0, 0.0, -52.0), (0, 0, 0),
                                 "ST2_Ground_Horizon", folder=FOLDER)
    plane.set_actor_scale3d(unreal.Vector(6000.0, 6000.0, 1.0))
    plane.static_mesh_component.set_material(0, ground_mat)
    print("[ST2H] ground plane", plane.get_actor_label())

    sky_g = group("ST2_Horizon_Buildings", CUBE, windows)

    # The four street walls continue into the distance as a receding canyon.
    # Each row keeps a ~50 m corridor for the avenue and a 3-6 m gap between
    # blocks.  Heights step up away from the playable block.
    # (x, y, height, width, depth)
    canyon = []
    # East and west ends, north and south side of the avenue.
    for sx in (1, -1):
        for x, h, w, d in ((15200, 34, 38, 34), (19900, 46, 40, 41),
                           (24700, 38, 44, 36), (29600, 58, 42, 44),
                           (34300, 30, 40, 33)):
            canyon.append((sx * x, -(2500 + d * 50), h, w, d))
        for x, h, w, d in ((15500, 40, 40, 36), (20200, 52, 38, 43),
                           (25000, 36, 42, 34), (29800, 64, 44, 40),
                           (34500, 34, 36, 37)):
            canyon.append((sx * x, 2500 + d * 50, h, w, d))
    # North and south ends, east and west side of the avenue.
    for sy in (1, -1):
        for y, h, w, d in ((15200, 36, 34, 38), (19900, 48, 41, 40),
                           (24700, 40, 36, 44), (29600, 60, 44, 42),
                           (34300, 32, 33, 40)):
            canyon.append((-(2500 + d * 50), sy * y, h, w, d))
        for y, h, w, d in ((15500, 42, 36, 40), (20200, 54, 43, 38),
                           (25000, 38, 34, 42), (29800, 66, 40, 44),
                           (34500, 36, 37, 36)):
            canyon.append((2500 + d * 50, sy * y, h, w, d))
    # Corner blocks beyond the four playable corners.
    for sx in (1, -1):
        for sy in (1, -1):
            canyon.append((sx * 16200, sy * 16800, 48, 52, 44))
            canyon.append((sx * 25200, sy * 26000, 60, 58, 50))

    # Distant ring, offset from the street axes so the avenues stay open.
    towers = [
        (48000, 18000, 160, 44, 40), (52000, -22000, 190, 42, 38),
        (60000, 12000, 210, 40, 36), (62000, -30000, 170, 44, 42),
        (-48000, -18000, 175, 44, 40), (-52000, 22000, 160, 42, 38),
        (-60000, -12000, 205, 40, 36), (-62000, 30000, 165, 44, 42),
        (18000, 48000, 150, 40, 44), (-22000, 52000, 185, 38, 42),
        (12000, 60000, 215, 36, 40), (-30000, 62000, 170, 42, 44),
        (-18000, -48000, 165, 40, 44), (22000, -52000, 180, 38, 42),
        (-12000, -60000, 200, 36, 40), (30000, -62000, 160, 42, 44),
        (34000, 34000, 120, 40, 40), (-34000, 34000, 130, 40, 40),
        (34000, -34000, 125, 40, 40), (-34000, -34000, 115, 40, 40),
        (48000, 48000, 190, 44, 44), (-48000, 48000, 180, 44, 44),
        (48000, -48000, 185, 44, 44), (-48000, -48000, 195, 44, 44),
        (70000, 26000, 230, 44, 44), (-70000, -26000, 220, 44, 44),
        (26000, 70000, 210, 44, 44), (-26000, -70000, 200, 44, 44),
    ]

    for x, y, h, w, d in canyon:
        add_box(sky_g, x, y, h, w, d, 0.0)
    for x, y, h, w, d in towers:
        add_box(sky_g, x, y, h, w, d, 0.0)

    # Far road strips keep the avenues reading as streets to the horizon.
    road_mat = mi("M_Road_Far", (0.024, 0.022, 0.019, 1.0), 0.9, 0.0)
    road_g = group("ST2_Horizon_Road", CUBE, road_mat)
    for x, y, sx, sy in ((26000, 0, 280, 26.7), (-26000, 0, 280, 26.7),
                         (0, 26000, 26.7, 280), (0, -26000, 26.7, 280)):
        road_g.add_instance(unreal.Transform(
            location=unreal.Vector(x, y, -15.0),
            rotation=unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0),
            scale=unreal.Vector(sx, sy, 0.3)), world_space=False)

    ue.save_level()
    log("removed", removed, "canyon", len(canyon), "towers", len(towers))
    for label, hism in GROUPS.items():
        log("GROUP", label, hism.get_instance_count())
    log("SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())
