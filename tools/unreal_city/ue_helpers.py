"""Reusable Unreal-native helpers for the City Sandbox.

All coordinates are Unreal centimetres.  Nothing here depends on Blender or
external DCC content.
"""
import math
import os
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
AT = unreal.AssetToolsHelpers.get_asset_tools()
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
MEL = unreal.MaterialEditingLibrary

CITY_ROOT = "/Game/City"
MAT_ROOT = CITY_ROOT + "/Materials"
MESH_ROOT = CITY_ROOT + "/Meshes"
BP_ROOT = CITY_ROOT + "/Blueprints"
LEVEL_PATH = CITY_ROOT + "/Levels/Lvl_CitySandbox"

MAT = unreal.MaterialProperty
ORIGIN_CENTER = unreal.GeometryScriptPrimitiveOriginMode.CENTER


def log(*args):
    print("[CITY]", *args)


def ensure_directories():
    for path in [CITY_ROOT, MAT_ROOT, MESH_ROOT, MESH_ROOT + "/Buildings",
                 MESH_ROOT + "/Props", MESH_ROOT + "/Vehicles", BP_ROOT,
                 CITY_ROOT + "/Levels", CITY_ROOT + "/Instances"]:
        if not unreal.EditorAssetLibrary.does_directory_exist(path):
            unreal.EditorAssetLibrary.make_directory(path)


def delete_asset(path):
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)


def save_asset(path):
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)


def create_material(name, base_color, roughness=0.5, metallic=0.0,
                    emissive_color=None, emissive_strength=0.0,
                    two_sided=False, folder=MAT_ROOT):
    """Create a simple parameterized PBR master material.

    Returns the material asset.  Parameters: BaseColor, Roughness, Metallic,
    EmissiveStrength, EmissiveColor.
    """
    path = folder + "/" + name
    delete_asset(path)
    mat = AT.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("two_sided", two_sided)

    col = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -200)
    col.set_editor_property("parameter_name", "BaseColor")
    col.set_editor_property("default_value", unreal.LinearColor(*base_color))
    MEL.connect_material_property(col, "", MAT.MP_BASE_COLOR)

    rough = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 40)
    rough.set_editor_property("parameter_name", "Roughness")
    rough.set_editor_property("default_value", float(roughness))
    MEL.connect_material_property(rough, "", MAT.MP_ROUGHNESS)

    metal = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 180)
    metal.set_editor_property("parameter_name", "Metallic")
    metal.set_editor_property("default_value", float(metallic))
    MEL.connect_material_property(metal, "", MAT.MP_METALLIC)

    ecol = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, 340)
    ecol.set_editor_property("parameter_name", "EmissiveColor")
    ecol.set_editor_property("default_value", unreal.LinearColor(*(emissive_color or (0.0, 0.0, 0.0, 1.0))))
    MEL.connect_material_property(ecol, "", MAT.MP_EMISSIVE_COLOR)

    estr = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 480)
    estr.set_editor_property("parameter_name", "EmissiveStrength")
    estr.set_editor_property("default_value", float(emissive_strength))
    mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -320, 400)
    MEL.connect_material_expressions(ecol, "", mul, "A")
    MEL.connect_material_expressions(estr, "", mul, "B")
    MEL.connect_material_property(mul, "", MAT.MP_EMISSIVE_COLOR)

    MEL.recompile_material(mat)
    save_asset(path)
    return mat


def create_material_instance(name, parent, base_color=None, roughness=None,
                             metallic=None, emissive_strength=None,
                             emissive_color=None, folder=MAT_ROOT):
    path = folder + "/" + name
    delete_asset(path)
    factory = unreal.MaterialInstanceConstantFactoryNew()
    mi = AT.create_asset(name, folder, unreal.MaterialInstanceConstant, factory)
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, parent)
    if base_color is not None:
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
            mi, "BaseColor", unreal.LinearColor(*base_color))
    if roughness is not None:
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi, "Roughness", float(roughness))
    if metallic is not None:
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi, "Metallic", float(metallic))
    if emissive_strength is not None:
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi, "EmissiveStrength", float(emissive_strength))
    if emissive_color is not None:
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
            mi, "EmissiveColor", unreal.LinearColor(*emissive_color))
    unreal.MaterialEditingLibrary.update_material_instance(mi)
    save_asset(path)
    return mi


def append_box(dm, center, size, material_id=0, rotation=(0, 0, 0)):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", material_id)
    xf = unreal.Transform(
        location=unreal.Vector(center[0], center[1], center[2]),
        rotation=unreal.Rotator(rotation[0], rotation[1], rotation[2]),
        scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_box(
        dm, opts, xf, float(size[0]), float(size[1]), float(size[2]),
        0, 0, 0, ORIGIN_CENTER)
    return dm


def append_cylinder(dm, center, radius, height, material_id=0, rotation=(0, 0, 0), sides=16):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", material_id)
    xf = unreal.Transform(
        location=unreal.Vector(center[0], center[1], center[2]),
        rotation=unreal.Rotator(rotation[0], rotation[1], rotation[2]),
        scale=unreal.Vector(1, 1, 1))
    # append_cylinder has no sides parameter in 5.9; default is 16.
    unreal.GeometryScript_Primitives.append_cylinder(
        dm, opts, xf, float(radius), float(height), 0, 0, ORIGIN_CENTER)
    return dm


def append_sphere(dm, center, radius, material_id=0):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", material_id)
    xf = unreal.Transform(location=unreal.Vector(*center),
                          rotation=unreal.Rotator(0, 0, 0),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_sphere_lat_long(
        dm, opts, xf, float(radius), 12, 8, ORIGIN_CENTER)
    return dm


def append_cone(dm, center, base_radius, top_radius, height, material_id=0, sides=12):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", material_id)
    xf = unreal.Transform(location=unreal.Vector(*center),
                          rotation=unreal.Rotator(0, 0, 0),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_cone(
        dm, opts, xf, float(base_radius), float(top_radius), float(height),
        sides, 0, ORIGIN_CENTER)
    return dm


def new_dynamic_mesh():
    return unreal.new_object(unreal.DynamicMesh)


def bake_static_mesh(dm, asset_name, folder=MESH_ROOT + "/Buildings",
                     enable_collision=True, collision_mode=None):
    path = folder + "/" + asset_name
    delete_asset(path)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_collision", bool(enable_collision))
    opts.set_editor_property("enable_recompute_normals", True)
    opts.set_editor_property("enable_recompute_tangents", True)
    if collision_mode is not None:
        opts.set_editor_property("collision_mode", collision_mode)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dm, path, opts)
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    log("Baked", path, "bounds", mesh.get_bounds().box_extent if mesh else None)
    return mesh


def set_static_mesh_materials(mesh, materials):
    for i, mat in enumerate(materials):
        if mat is not None:
            try:
                mesh.set_material(i, mat)
            except Exception as exc:
                log("set_material failed", i, exc)
    save_asset(mesh.get_path_name().split(".")[0])


def add_simple_box_collision(mesh):
    try:
        SMS.set_collision_complexity(mesh, unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
        shapes = SMS.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.BOX)
        log("collision shapes", shapes, "for", mesh.get_name())
    except Exception as exc:
        log("collision error", exc)


def spawn_static_mesh(mesh_path, location, rotation=(0, 0, 0), label=None,
                      material_override=None, folder=None):
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    actor = EAS.spawn_actor_from_class(unreal.StaticMeshActor,
                                       unreal.Vector(*location),
                                       unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]))
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if material_override is not None:
        for i in range(len(material_override)):
            try:
                comp.set_material(i, material_override[i])
            except Exception:
                pass
    if label:
        actor.set_actor_label(label)
    if folder:
        actor.set_folder_path(folder)
    return actor


def spawn_actor(cls, location, rotation=(0, 0, 0), label=None, folder=None):
    actor = EAS.spawn_actor_from_class(cls, unreal.Vector(*location), unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]))
    if label:
        actor.set_actor_label(label)
    if folder:
        actor.set_folder_path(folder)
    return actor


def new_level(path=LEVEL_PATH):
    ensure_directories()
    # Save nothing from the current template level; new_level closes it.
    ok = LES.new_level(path, False)
    log("new_level", path, ok)
    return ok


def save_level():
    return LES.save_current_level()


def look_at_rotation(from_loc, to_loc):
    direction = unreal.Vector(to_loc[0] - from_loc[0],
                              to_loc[1] - from_loc[1],
                              to_loc[2] - from_loc[2])
    return direction.rotation()


def set_viewport_camera(location, rotation):
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(
        unreal.Vector(*location), unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]))


def screenshot(name="CityShot", size=(1440, 900)):
    unreal.SystemLibrary.execute_console_command(None, f"HighResShot {size[0]}x{size[1]}")
    log("Requested screenshot", name)


def warm_sun(intensity=8.0, temperature=5200.0, rotation=(-28.0, 210.0, 0.0)):
    sun = spawn_actor(unreal.DirectionalLight, (0, 0, 6000), rotation, "Sun", "City/Environment")
    comp = sun.light_component
    comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property("intensity", float(intensity))
    comp.set_editor_property("light_color", unreal.Color(r=255, g=214, b=170, a=255))
    comp.set_editor_property("temperature", float(temperature))
    comp.set_editor_property("use_temperature", True)
    comp.set_editor_property("cast_shadows", True)
    comp.set_editor_property("atmosphere_sun_light", True)
    comp.set_editor_property("atmosphere_sun_light_index", 0)
    return sun


def setup_environment():
    warm_sun()
    sky = spawn_actor(unreal.SkyLight, (0, 0, 1000), (0, 0, 0), "SkyLight", "City/Environment")
    sc = sky.light_component
    sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("real_time_capture", True)
    sc.set_editor_property("intensity", 1.0)
    sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE)
    sc.set_editor_property("lower_hemisphere_is_black", False)
    sc.set_editor_property("lower_hemisphere_color", unreal.LinearColor(0.22, 0.24, 0.30, 1.0))

    spawn_actor(unreal.SkyAtmosphere, (0, 0, 0), (0, 0, 0), "SkyAtmosphere", "City/Environment")
    spawn_actor(unreal.VolumetricCloud, (0, 0, 0), (0, 0, 0), "VolumetricCloud", "City/Environment")

    fog = spawn_actor(unreal.ExponentialHeightFog, (0, 0, 0), (0, 0, 0), "HeightFog", "City/Environment")
    fc = fog.component
    fc.set_editor_property("fog_density", 0.018)
    fc.set_editor_property("fog_height_falloff", 0.18)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.8, 0.8, 0.8, 1.0))
    fc.set_editor_property("enable_volumetric_fog", True)
    fc.set_editor_property("volumetric_fog_distance", 9000.0)
    fc.set_editor_property("volumetric_fog_extinction_scale", 0.6)
    fc.set_editor_property("volumetric_fog_scattering_distribution", 0.35)
    fc.set_editor_property("volumetric_fog_albedo", unreal.Color(r=190, g=205, b=225, a=255))

    ppv = spawn_actor(unreal.PostProcessVolume, (0, 0, 1000), (0, 0, 0), "PostProcess", "City/Environment")
    ppv.set_editor_property("unbound", True)
    ppv.set_editor_property("enabled", True)
    ppv.set_editor_property("priority", 10.0)
    settings = ppv.get_editor_property("settings")
    settings.set_editor_property("override_bloom_intensity", True)
    settings.set_editor_property("bloom_intensity", 0.65)
    settings.set_editor_property("override_auto_exposure_min_brightness", True)
    settings.set_editor_property("auto_exposure_min_brightness", 0.5)
    settings.set_editor_property("override_auto_exposure_max_brightness", True)
    settings.set_editor_property("auto_exposure_max_brightness", 2.0)
    settings.set_editor_property("override_vignette_intensity", True)
    settings.set_editor_property("vignette_intensity", 0.28)
    ppv.set_editor_property("settings", settings)
    return sky



