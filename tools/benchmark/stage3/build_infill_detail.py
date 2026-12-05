"""Add stone pilasters, plinths and parapets to the Stage 3 infill masses."""
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
BP_GROUP = "/Game/City/Blueprints/BP_CityInstanceGroup"
CUBE = "/Engine/BasicShapes/Cube"
FOLDER = "City/Stage3/InfillDetail"
MAT = "/Game/City/Materials/Instances/M_Concrete_Gray"

# Keep in sync with build_rooftops.py.
INFILL = [
    (-9450, 6100, 28, 34, 36),
    (-7000, 10050, 24, 30, 28),
    (5050, -10700, 26, 36, 22),
    (10100, -9500, 30, 28, 22),
    (-6500, -9700, 26, 40, 26),
    (-10500, -10100, 23, 26, 24),
    (9050, 10850, 27, 50, 20),
]


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("S3_InfillTrim"):
            EAS.destroy_actor(a)
            n += 1
    return n


def add_box(hism, x, y, base_z, h, w, d, yaw=0.0):
    hism.add_instance(unreal.Transform(
        location=unreal.Vector(float(x), float(y), float(base_z) + h * 50.0),
        rotation=unreal.Rotator(pitch=0.0, yaw=float(yaw), roll=0.0),
        scale=unreal.Vector(float(w), float(d), float(h))), world_space=False)


def run():
    removed = remove()
    bp = EAL.load_asset(BP_GROUP)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    actor.set_actor_label("S3_InfillTrim")
    actor.set_folder_path(FOLDER)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    hism.set_static_mesh(EAL.load_asset(CUBE))
    hism.set_material(0, EAL.load_asset(MAT))
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    try:
        hism.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass

    for x, y, h, w, d in INFILL:
        x0, x1 = x - w * 50.0, x + w * 50.0
        y0, y1 = y - d * 50.0, y + d * 50.0
        top = 15.0 + h * 100.0
        # plinth / storefront base
        for px in (x0 - 20.0, x1 + 20.0):
            add_box(hism, px, y, 15.0, 4.5, 0.4, d + 0.4)
        for py in (y0 - 20.0, y1 + 20.0):
            add_box(hism, x, py, 15.0, 4.5, w + 0.4, 0.4)
        # vertical pilasters at corners and thirds
        for frac in (0.0, 0.34, 0.67, 1.0):
            yy = y0 + d * 100.0 * frac
            add_box(hism, x0 - 20.0, yy, 15.0, h, 0.45, 0.45)
            add_box(hism, x1 + 20.0, yy, 15.0, h, 0.45, 0.45)
            xx = x0 + w * 100.0 * frac
            add_box(hism, xx, y0 - 20.0, 15.0, h, 0.45, 0.45)
            add_box(hism, xx, y1 + 20.0, 15.0, h, 0.45, 0.45)
        # roof parapet ring
        for px in (x0 - 20.0, x1 + 20.0):
            add_box(hism, px, y, top, 1.1, 0.5, d + 0.4)
        for py in (y0 - 20.0, y1 + 20.0):
            add_box(hism, x, py, top, 1.1, w + 0.4, 0.5)

    unreal.EditorLevelLibrary.save_current_level()
    print("[S3D] removed", removed, "instances", hism.get_instance_count(), "SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())
