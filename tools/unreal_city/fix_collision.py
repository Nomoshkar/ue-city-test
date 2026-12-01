"""Add simple collision to generated city meshes and invisible boundary walls."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.buildings as bld
importlib.reload(ue)
importlib.reload(bld)

SMS = ue.SMS
EAS = ue.EAS
BOX = unreal.ScriptCollisionShapeType.BOX


def add_box_collision(path):
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    if not mesh:
        return (path, "missing")
    try:
        SMS.set_collision_complexity(mesh, unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
        if SMS.get_simple_collision_count(mesh) == 0:
            SMS.add_simple_collisions(mesh, BOX)
        unreal.EditorAssetLibrary.save_asset(path)
        return (path, SMS.get_simple_collision_count(mesh))
    except Exception as exc:
        return (path, "ERR " + repr(exc))


def fix_collision():
    results = []
    paths = [
        "/Game/City/Meshes/City/SM_City_Road",
        "/Game/City/Meshes/City/SM_City_Block_NW",
        "/Game/City/Meshes/City/SM_City_Block_NE",
        "/Game/City/Meshes/City/SM_City_Block_SW",
        "/Game/City/Meshes/City/SM_City_Block_SE_Paths",
    ]
    for spec in bld.SPECS:
        paths.append("/Game/City/Meshes/Buildings/" + spec["name"])
    for car in ("SM_Car_Sedan", "SM_Car_SUV", "SM_Car_Taxi", "SM_Car_Van", "SM_Car_Red", "SM_Car_Blue"):
        paths.append("/Game/City/Meshes/Vehicles/" + car)
    for prop in ("SM_Bench", "SM_TrashCan", "SM_Hydrant", "SM_Planter", "SM_Mailbox",
                 "SM_BusShelter", "SM_CafeTable", "SM_Dumpster", "SM_Fountain",
                 "SM_WaterTower", "SM_HVAC", "SM_Antenna", "SM_NewspaperBox"):
        paths.append("/Game/City/Meshes/Props/" + prop)
    for path in paths:
        results.append(add_box_collision(path))

    # Invisible boundary walls (cube actors, hidden but still colliding)
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("CITY_Boundary_"):
            EAS.destroy_actor(a)
    walls = [
        ("N", (0, 9400, 500), (120.0, 0.5, 10.0)),
        ("S", (0, -9400, 500), (120.0, 0.5, 10.0)),
        ("E", (11750, 0, 500), (0.5, 95.0, 10.0)),
        ("W", (-11750, 0, 500), (0.5, 95.0, 10.0)),
    ]
    for name, loc, scale in walls:
        a = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", loc, (0, 0, 0),
                                 "CITY_Boundary_" + name, folder="City/Boundaries")
        a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_hidden(True)
        a.set_actor_hidden_in_game(True)
        a.set_actor_enable_collision(True)
    ue.save_level()
    bad = [r for r in results if isinstance(r[1], str) or r[1] == 0]
    return "collision added: " + str(len(results) - len(bad)) + " / " + str(len(results)) + "; issues=" + str(bad[:8])


if __name__ == "__main__":
    print(fix_collision())
