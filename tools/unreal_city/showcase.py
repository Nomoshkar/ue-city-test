"""Create the generic HISM instance-group Blueprint and a quick modular showcase."""
import sys
import math
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.modular as mod
importlib.reload(ue)
importlib.reload(mod)

BP_PATH = ue.BP_ROOT + "/BP_CityInstanceGroup"
EAS = ue.EAS


def ensure_group_bp():
    bp = unreal.EditorAssetLibrary.load_asset(BP_PATH)
    if bp:
        return bp
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.Actor)
    bp = ue.AT.create_asset("BP_CityInstanceGroup", ue.BP_ROOT, unreal.Blueprint, factory)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", handles[0])
    params.set_editor_property("new_class", unreal.HierarchicalInstancedStaticMeshComponent.static_class())
    params.set_editor_property("blueprint_context", bp)
    h, fail = sds.add_new_subobject(params)
    sds.rename_subobject(h, "Instances")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(BP_PATH)
    return bp


def group_actor(name):
    label = "GRP_" + name
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    bp = ensure_group_bp()
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path("City/Instances")
    return actor


def make_group(name, mesh_path, materials=None, collision=False, shadows=True):
    actor = group_actor(name)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    hism.set_static_mesh(mesh)
    if materials:
        for i, m in enumerate(materials):
            if m:
                hism.set_material(i, m)
    try:
        hism.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if collision else unreal.CollisionEnabled.NO_COLLISION)
    except Exception:
        pass
    try:
        hism.set_editor_property("cast_shadow", bool(shadows))
    except Exception:
        pass
    try:
        hism.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    return hism


def add(hism, x, y, z, yaw=0.0, scale=(1, 1, 1)):
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(pitch=0, yaw=yaw, roll=0),
                          scale=unreal.Vector(*scale))
    hism.add_instance(xf, world_space=False)


def showcase():
    ensure_group_bp()
    # remove any old showcase
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("SHOW_"):
            EAS.destroy_actor(a)

    mat_brick = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Brick_Red")
    mat_glass = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Glass_Office")
    mat_trim = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Trim_LightStone")

    # temporary backing wall
    wall = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", (3800, -3800, 250), (0, 0, 0), "SHOW_Wall",
                                material_override=[mat_brick], folder="City/Debug")
    wall.set_actor_scale3d(unreal.Vector(18, 0.2, 5))

    # window groups
    win_res = make_group("WinRes", "/Game/City/Meshes/Props/SM_Window_Residential",
                         [mat_trim, mat_glass, mat_trim], collision=False, shadows=False)
    for i in range(4):
        add(win_res, 2900 + i * 300, -3700, 300)
    win_lit = make_group("WinLit", "/Game/City/Meshes/Props/SM_Window_Residential",
                         [mat_trim, unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_WindowLit_Warm"), mat_trim],
                         collision=False, shadows=False)
    add(win_lit, 3900, -3700, 300)
    win_off = make_group("WinOffice", "/Game/City/Meshes/Props/SM_Window_Office",
                         [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Dark"), mat_glass, mat_trim],
                         collision=False, shadows=False)
    for i in range(3):
        add(win_off, 3050 + i * 320, -3650, 650)
    store = make_group("Storefront", "/Game/City/Meshes/Props/SM_Window_Storefront",
                       [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Black"), mat_glass,
                        unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Roof_Dark")],
                       collision=False, shadows=False)
    add(store, 3800, -3680, 15)
    door = make_group("Doors", "/Game/City/Meshes/Props/SM_Door_Storefront",
                      [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Black"), mat_glass,
                       unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Chrome")],
                      collision=False, shadows=False)
    add(door, 4200, -3680, 15)
    awn = make_group("Awnings", "/Game/City/Meshes/Props/SM_Awning",
                     [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Fabric_Red"),
                      unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Black")],
                     collision=False, shadows=True)
    add(awn, 3800, -3680, 340)

    # props row
    bench = make_group("Benches", "/Game/City/Meshes/Props/SM_Bench",
                       [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Wood_Bench"),
                        unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Black")],
                       collision=True)
    add(bench, 2600, -3300, 15, 180)
    light = make_group("Streetlights", "/Game/City/Meshes/Props/SM_Streetlight",
                       [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Green"),
                        unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Lamp_Warm")],
                       collision=True)
    add(light, 3000, -3200, 15, 90)
    tree = make_group("TreesA", "/Game/City/Meshes/Props/SM_Tree_A",
                      [unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Bark"),
                       unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Leaves")],
                      collision=False)
    add(tree, 3400, -3200, 15)

    # car
    car = ue.spawn_static_mesh("/Game/City/Meshes/Vehicles/SM_Car_Sedan", (4300, -3100, 0), (0, 0, 0),
                               "SHOW_Car", folder="City/Debug")
    car.static_mesh_component.set_material(0, unreal.EditorAssetLibrary.load_asset(
        "/Game/City/Materials/Instances/M_Paint_Taxi"))

    # capture
    from unreal_city.capture import capture_view
    path = capture_view("showcase", (2400, -5800, 650), (3750, -3400, 300), 1600, 900, 80.0)
    ue.save_level()
    return path


if __name__ == "__main__":
    print(showcase())
