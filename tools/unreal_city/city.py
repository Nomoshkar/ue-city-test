"""Assemble the Unreal-native City Sandbox district."""
import asyncio
import math
import random
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.modular as mod
import unreal_city.buildings as bld
import unreal_city.showcase as sh
importlib.reload(ue)
importlib.reload(mod)
importlib.reload(bld)
importlib.reload(sh)

EAS = ue.EAS
HISM = unreal.HierarchicalInstancedStaticMeshComponent
PODIUM_Z = 15.0
CITY_MESH = ue.MESH_ROOT + "/City"
MAT = ue.MAT_ROOT + "/Instances"


def M(name):
    return unreal.EditorAssetLibrary.load_asset(MAT + "/" + name)


def mesh(path):
    return unreal.EditorAssetLibrary.load_asset(path)


def clear_labels(prefixes):
    for a in list(EAS.get_all_level_actors()):
        label = a.get_actor_label()
        if any(label.startswith(p) for p in prefixes):
            EAS.destroy_actor(a)


def tune_environment():
    for a in list(EAS.get_all_level_actors()):
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-46.0, yaw=135.0, roll=0.0), False)
            c = a.light_component
            c.set_editor_property("intensity", 9.0)
            c.set_editor_property("temperature", 5900.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=252, b=245, a=255))
        elif isinstance(a, unreal.SkyLight):
            a.light_component.set_editor_property("intensity", 1.0)
        elif isinstance(a, unreal.ExponentialHeightFog):
            c = a.component
            c.set_editor_property("fog_density", 0.0015)
            c.set_editor_property("fog_height_falloff", 0.15)
            c.set_editor_property("volumetric_fog_distance", 12000.0)
            c.set_editor_property("volumetric_fog_extinction_scale", 0.08)
        elif isinstance(a, unreal.VolumetricCloud):
            EAS.destroy_actor(a)
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.8)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.6)
            s.set_editor_property("override_auto_exposure_bias", False)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.35)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.15)
            s.set_editor_property("override_motion_blur_amount", True)
            s.set_editor_property("motion_blur_amount", 0.0)
            s.set_editor_property("override_color_saturation", True)
            s.set_editor_property("color_saturation", unreal.Vector4(1.04, 1.04, 1.04, 1.0))
            s.set_editor_property("override_color_contrast", True)
            s.set_editor_property("color_contrast", unreal.Vector4(1.03, 1.03, 1.03, 1.0))
            s.set_editor_property("override_color_gain", False)
            s.set_editor_property("color_gain", unreal.Vector4(1.0, 1.0, 1.0, 1.0))
            try:
                s.set_editor_property("override_ambient_occlusion_intensity", True)
                s.set_editor_property("ambient_occlusion_intensity", 0.55)
                s.set_editor_property("override_ambient_occlusion_radius", True)
                s.set_editor_property("ambient_occlusion_radius", 80.0)
            except Exception:
                pass
            a.set_editor_property("settings", s)


# ---------------------------------------------------------------- HISM helpers
async def make_group(label, mesh_path, materials, collision=False, shadows=True):
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label() == label:
            EAS.destroy_actor(a)
            break
    bp = sh.ensure_group_bp()
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path("City/Instances")
    hism = actor.get_component_by_class(HISM)
    hism.set_static_mesh(mesh(mesh_path))
    for i, m in enumerate(materials):
        if m:
            hism.set_material(i, m)
    try:
        hism.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if collision
                                   else unreal.CollisionEnabled.NO_COLLISION)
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
    await asyncio.sleep(0.08)
    return hism


def add(hism, x, y, z, yaw=0.0, scale=(1.0, 1.0, 1.0)):
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(pitch=0, yaw=yaw, roll=0),
                          scale=unreal.Vector(*scale))
    hism.add_instance(xf, world_space=False)


def world(spec, x, y, z):
    b = math.radians(spec.get("rot", 0))
    return (spec["cx"] + math.cos(b) * x - math.sin(b) * y,
            spec["cy"] + math.sin(b) * x + math.cos(b) * y,
            PODIUM_Z + z)


# ---------------------------------------------------------------- ground
def make_ground_meshes():
    if not unreal.EditorAssetLibrary.does_directory_exist(CITY_MESH):
        unreal.EditorAssetLibrary.make_directory(CITY_MESH)
    if not unreal.EditorAssetLibrary.does_asset_exist(CITY_MESH + "/SM_City_Road"):
        dm = ue.new_dynamic_mesh()
        mod.box(dm, 0, 0, -10, 24000, 19000, 20, 0)
        mod.finish("SM_City_Road", dm, [M("M_Asphalt")], folder=CITY_MESH, collision=True)

    def podium(name, w, d, top_mat, curb_mat):
        if unreal.EditorAssetLibrary.does_asset_exist(CITY_MESH + "/" + name):
            return
        dm = ue.new_dynamic_mesh()
        mod.box(dm, 0, 0, 7.5, w, d, 15, 0)
        # curb sides, slightly proud of the podium edge
        mod.box(dm, 0, d / 2 + 2, 7.5, w + 8, 24, 15, 1)
        mod.box(dm, 0, -d / 2 - 2, 7.5, w + 8, 24, 15, 1)
        mod.box(dm, w / 2 + 2, 0, 7.5, 24, d - 16, 15, 1)
        mod.box(dm, -w / 2 - 2, 0, 7.5, 24, d - 16, 15, 1)
        mod.finish(name, dm, [top_mat, curb_mat], folder=CITY_MESH, collision=True)

    podium("SM_City_Block_NW", 6550, 6350, M("M_Sidewalk"), M("M_Curb"))
    podium("SM_City_Block_NE", 6550, 6350, M("M_Sidewalk"), M("M_Curb"))
    podium("SM_City_Block_SW", 6550, 6350, M("M_Sidewalk"), M("M_Curb"))
    podium("SM_City_Block_SE", 6550, 6350, M("M_Grass"), M("M_Curb"))

    # park paths and circular plaza are part of the SE podium mesh
    park_path = CITY_MESH + "/SM_City_Block_SE"
    park = unreal.EditorAssetLibrary.load_asset(park_path)
    if park and not park.get_editor_property("asset_import_data") is None:
        pass
    # rebuild the park podium with paths once, if not already tagged
    if park and not unreal.EditorAssetLibrary.does_asset_exist(CITY_MESH + "/SM_City_Block_SE_Paths"):
        dm = ue.new_dynamic_mesh()
        mod.box(dm, 0, 0, 7.5, 6550, 6350, 15, 0)
        mod.box(dm, 0, 3170, 7.5, 6590, 30, 15, 1)
        mod.box(dm, 0, -3170, 7.5, 6590, 30, 15, 0)
        mod.box(dm, 3270, 0, 7.5, 30, 6310, 15, 1)
        mod.box(dm, -3270, 0, 7.5, 30, 6310, 15, 1)
        # paths
        mod.box(dm, 0, 0, 16, 500, 6200, 2, 1)
        mod.box(dm, 0, 0, 16, 6300, 500, 2, 1)
        mod.cyl(dm, 0, 0, 16.5, 850, 3, 1)
        mod.finish("SM_City_Block_SE_Paths", dm, [M("M_Grass"), M("M_Sidewalk")],
                   folder=CITY_MESH, collision=True)


def build_ground():
    clear_labels(["CalibrationBuilding", "TempAsphaltPad", "SHOW_", "CITY_Ground", "CITY_BLDG_",
                  "CITY_Prop_", "CITY_Car_", "CITY_LIGHT_", "CITY_Anchor_", "CITY_Sign_",
                  "CITY_Signal_", "GRP_CITY_", "GRP_Win", "GRP_Storefront", "GRP_Doors",
                  "GRP_Awnings", "GRP_Benches", "GRP_Streetlights", "GRP_Trees"])
    tune_environment()
    make_ground_meshes()
    ue.spawn_static_mesh(CITY_MESH + "/SM_City_Road", (0, 0, 0), (0, 0, 0),
                         "CITY_Ground_Road", folder="City/Ground")
    ue.spawn_static_mesh(CITY_MESH + "/SM_City_Block_NW", (-4425, 4075, 0), (0, 0, 0),
                         "CITY_Ground_NW", folder="City/Ground")
    ue.spawn_static_mesh(CITY_MESH + "/SM_City_Block_NE", (4425, 4075, 0), (0, 0, 0),
                         "CITY_Ground_NE", folder="City/Ground")
    ue.spawn_static_mesh(CITY_MESH + "/SM_City_Block_SW", (-4425, -4075, 0), (0, 0, 0),
                         "CITY_Ground_SW", folder="City/Ground")
    # park podium with paths
    ue.spawn_static_mesh(CITY_MESH + "/SM_City_Block_SE_Paths", (4425, -4075, 0), (0, 0, 0),
                         "CITY_Ground_SE", folder="City/Ground")
    ue.save_level()
    return "ground built"


# ---------------------------------------------------------------- markings
def add_line(hism, x1, y1, x2, y2, width=15.0, z=1.2):
    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)
    if length < 1:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    add(hism, (x1 + x2) / 2, (y1 + y2) / 2, z, yaw, (length / 300.0, width / 15.0, 1.0))


async def build_markings():
    white = await make_group("GRP_CITY_PaintWhite", "/Game/City/Meshes/Props/SM_RoadPaint_White",
                             [M("M_RoadPaint_White")], collision=False, shadows=False)
    yellow = await make_group("GRP_CITY_PaintYellow", "/Game/City/Meshes/Props/SM_RoadPaint_Yellow",
                              [M("M_RoadPaint_Yellow")], collision=False, shadows=False)
    cross = await make_group("GRP_CITY_Crosswalk", "/Game/City/Meshes/Props/SM_CrosswalkStripe",
                             [M("M_RoadPaint_White")], collision=False, shadows=False)
    arrows = await make_group("GRP_CITY_Arrows", "/Game/City/Meshes/Props/SM_RoadArrow",
                              [M("M_RoadPaint_White")], collision=False, shadows=False)

    # Market Street lane markings
    for x0, x1 in ((-11500, -9500), (-7500, -1400), (1400, 7500), (9500, 11500)):
        add_line(yellow, x0, -18, x1, -18)
        add_line(yellow, x0, 18, x1, 18)
        add_line(white, x0, -850, x1, -850)
        add_line(white, x0, 850, x1, 850)
        x = x0 + 150
        while x < x1:
            add_line(white, x, -450, x + 300, -450)
            add_line(white, x, 450, x + 300, 450)
            x += 900
    # avenues
    for ax in (-8500, 0, 8500):
        for y0, y1 in ((-7000, -1400), (1400, 7000)):
            add_line(yellow, ax - 18, y0, ax - 18, y1)
            add_line(yellow, ax + 18, y0, ax + 18, y1)
            add_line(white, ax - 760, y0, ax - 760, y1)
            add_line(white, ax + 760, y0, ax + 760, y1)
            y = y0 + 150
            while y < y1:
                add_line(white, ax - 450, y, ax - 450, y + 300)
                add_line(white, ax + 450, y, ax + 450, y + 300)
                y += 900

    for cx in (-8500, 0, 8500):
        # zebra crossings across Market (bars run along X, repeat along Y)
        for side in (-1000, 1000):
            for yy in range(-750, 751, 300):
                add(cross, cx + side, yy, 1.4, 0.0, (1.0, 1.0, 1.0))
        # zebra crossings across the avenue (bars run along Y, repeat along X)
        for side in (-1000, 1000):
            for xx in range(-750, 751, 300):
                add(cross, cx + xx, side, 1.4, 90.0, (1.0, 1.0, 1.0))
        # stop lines
        add(white, cx - 1400, -425, 1.4, 90.0, (850 / 300.0, 2.0, 1.0))
        add(white, cx + 1400, 425, 1.4, 90.0, (850 / 300.0, 2.0, 1.0))
        add(white, cx + 425, -1400, 1.4, 0.0, (850 / 300.0, 2.0, 1.0))
        add(white, cx - 425, 1400, 1.4, 0.0, (850 / 300.0, 2.0, 1.0))
        # arrows
        add(arrows, cx - 2500, -450, 1.6, 0.0, (1.2, 1.2, 1.0))
        add(arrows, cx + 2500, 450, 1.6, 180.0, (1.2, 1.2, 1.0))
        add(arrows, cx + 450, -2500, 1.6, 90.0, (1.2, 1.2, 1.0))
        add(arrows, cx - 450, 2500, 1.6, -90.0, (1.2, 1.2, 1.0))

    # manholes and drains
    mh = await make_group("GRP_CITY_Manholes", "/Game/City/Meshes/Props/SM_Manhole",
                          [M("M_Metal_Dark")], collision=False, shadows=False)
    for x in (-10500, -6500, -3500, 3500, 6500, 10500):
        add(mh, x, 0, 1.2)
    for ax in (-8500, 0, 8500):
        for y in (-5000, 5000):
            add(mh, ax, y, 1.2)
    dr = await make_group("GRP_CITY_Drains", "/Game/City/Meshes/Props/SM_StormDrain",
                          [M("M_Metal_Dark"), M("M_Metal_Black")], collision=False, shadows=False)
    for cx in (-8500, 0, 8500):
        add(dr, cx - 700, -850, 1.4, 0)
        add(dr, cx + 700, 850, 1.4, 180)
        add(dr, cx + 850, 700, 1.4, 90)
        add(dr, cx - 850, -700, 1.4, -90)
    ue.save_level()
    return "markings built"


# ---------------------------------------------------------------- buildings
async def build_buildings():
    clear_labels(["CITY_BLDG_"])
    groups = {}
    async def g(key, mesh_path, mats, collision=False, shadows=True):
        if key not in groups:
            groups[key] = await make_group("GRP_CITY_" + key, mesh_path, mats,
                                           collision=collision, shadows=shadows)
        return groups[key]

    win_res_dark = await g("WinRes_Dark", "/Game/City/Meshes/Props/SM_Window_Residential",
                           [M("M_Trim_LightStone"), M("M_Glass_Office"), M("M_Trim_LightStone")],
                           False, False)
    win_res_warm = await g("WinRes_Warm", "/Game/City/Meshes/Props/SM_Window_Residential",
                           [M("M_Trim_LightStone"), M("M_WindowLit_Warm"), M("M_Trim_LightStone")],
                           False, False)
    win_res_cool = await g("WinRes_Cool", "/Game/City/Meshes/Props/SM_Window_Residential",
                           [M("M_Trim_LightStone"), M("M_WindowLit_Cool"), M("M_Trim_LightStone")],
                           False, False)
    win_off_dark = await g("WinOff_Dark", "/Game/City/Meshes/Props/SM_Window_Office",
                           [M("M_Metal_Dark"), M("M_Glass_Office"), M("M_Trim_DarkStone")],
                           False, False)
    win_off_lit = await g("WinOff_Lit", "/Game/City/Meshes/Props/SM_Window_Office",
                          [M("M_Metal_Dark"), M("M_WindowLit_Office"), M("M_Trim_DarkStone")],
                          False, False)
    store = await g("Storefronts", "/Game/City/Meshes/Props/SM_Window_Storefront",
                    [M("M_Metal_Black"), M("M_Glass_Storefront"), M("M_Roof_Dark")], False, False)
    doors = await g("Doors", "/Game/City/Meshes/Props/SM_Door_Storefront",
                    [M("M_Metal_Black"), M("M_Glass_Storefront"), M("M_Chrome")], False, False)
    awn_red = await g("AwnRed", "/Game/City/Meshes/Props/SM_Awning",
                      [M("M_Fabric_Red"), M("M_Metal_Black")], False, True)
    awn_green = await g("AwnGreen", "/Game/City/Meshes/Props/SM_Awning",
                        [M("M_Fabric_Green"), M("M_Metal_Black")], False, True)
    awn_blue = await g("AwnBlue", "/Game/City/Meshes/Props/SM_Awning",
                       [M("M_Fabric_Blue"), M("M_Metal_Black")], False, True)
    awn_cream = await g("AwnCream", "/Game/City/Meshes/Props/SM_Awning",
                        [M("M_Fabric_Cream"), M("M_Metal_Black")], False, True)
    balc = await g("Balconies", "/Game/City/Meshes/Props/SM_Balcony",
                   [M("M_Trim_LightStone"), M("M_Metal_Black")], False, False)
    fire = await g("FireEscapes", "/Game/City/Meshes/Props/SM_FireEscape",
                   [M("M_Metal_Black")], False, False)
    ac = await g("ACUnits", "/Game/City/Meshes/Props/SM_HVAC",
                 [M("M_Metal_Dark"), M("M_Metal_Black")], False, False)
    water = await g("WaterTowers", "/Game/City/Meshes/Props/SM_WaterTower",
                    [M("M_Metal_Dark"), M("M_Roof_Dark")], True, True)
    hvac = await g("RoofHVAC", "/Game/City/Meshes/Props/SM_HVAC",
                   [M("M_Metal_Dark"), M("M_Metal_Black")], True, True)
    antenna = await g("Antennas", "/Game/City/Meshes/Props/SM_Antenna",
                      [M("M_Metal_Dark")], False, True)
    awn_by_color = {"M_Fabric_Red": awn_red, "M_Fabric_Green": awn_green,
                    "M_Fabric_Blue": awn_blue, "M_Fabric_Cream": awn_cream}

    rng = random.Random(20261129)
    for spec in bld.SPECS:
        name = spec["name"]
        path = "/Game/City/Meshes/Buildings/" + name
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            continue
        actor = ue.spawn_static_mesh(path, (spec["cx"], spec["cy"], PODIUM_Z),
                                     (0, spec.get("rot", 0), 0),
                                     "CITY_BLDG_" + name, folder="City/Buildings")
        plan = bld.plan_windows(spec, rng)
        for win in plan["windows"]:
            wx, wy, wz = world(spec, win["x"], win["y"], win["z"])
            wyaw = spec.get("rot", 0) + win["yaw"]
            if win["type"] == "res":
                target = win_res_dark
                if win["lit"]:
                    target = win_res_warm if rng.random() < 0.6 else win_res_cool
            else:
                target = win_off_dark
                if win["lit"]:
                    target = win_off_lit
            add(target, wx, wy, wz, wyaw)
        for item in plan["storefronts"]:
            wx, wy, wz = world(spec, item["x"], item["y"], 0)
            add(store, wx, wy, PODIUM_Z, spec.get("rot", 0) + item["yaw"])
        for item in plan["doors"]:
            wx, wy, wz = world(spec, item["x"], item["y"], 0)
            add(doors, wx, wy, PODIUM_Z, spec.get("rot", 0) + item["yaw"])
        for item in plan["awnings"]:
            wx, wy, wz = world(spec, item["x"], item["y"], item["z"])
            group = awn_by_color.get(item["color"], awn_red)
            add(group, wx, wy, wz, spec.get("rot", 0) + item["yaw"])
        for item in plan["balconies"]:
            wx, wy, wz = world(spec, item["x"], item["y"], item["z"])
            add(balc, wx, wy, wz, spec.get("rot", 0) + item["yaw"])
        for item in plan["fire"]:
            wx, wy, wz = world(spec, item["x"], item["y"], item["z"])
            add(fire, wx, wy, wz, spec.get("rot", 0) + item["yaw"])
        for item in plan["acs"]:
            wx, wy, wz = world(spec, item["x"], item["y"], item["z"])
            add(ac, wx, wy, wz, spec.get("rot", 0) + item["yaw"])
        H = spec["ground_h"] + max(0, spec["floors"] - 1) * spec["floor_h"]
        for item in bld.plan_roof(spec, rng):
            wx, wy, wz = world(spec, item["x"], item["y"], 0)
            z = PODIUM_Z + H + 100 + item["z"]
            group = {"SM_WaterTower": water, "SM_HVAC": hvac, "SM_Antenna": antenna}[item["type"]]
            add(group, wx, wy, z, spec.get("rot", 0) + item["yaw"])
    ue.save_level()
    return "buildings placed: " + str(len(bld.SPECS))


# ---------------------------------------------------------------- street scene
async def build_street():
    tune_environment()
    # groups
    lights = await make_group("GRP_CITY_Streetlights", "/Game/City/Meshes/Props/SM_Streetlight",
                              [M("M_Metal_Green"), M("M_Lamp_Warm")], True, True)
    bench = await make_group("GRP_CITY_Benches", "/Game/City/Meshes/Props/SM_Bench",
                             [M("M_Wood_Bench"), M("M_Metal_Black")], True, True)
    trash = await make_group("GRP_CITY_Trash", "/Game/City/Meshes/Props/SM_TrashCan",
                             [M("M_Metal_Dark"), M("M_Metal_Black")], True, True)
    hyd = await make_group("GRP_CITY_Hydrants", "/Game/City/Meshes/Props/SM_Hydrant",
                           [M("M_Hydrant_Red"), M("M_Metal_Dark")], True, True)
    meter = await make_group("GRP_CITY_Meters", "/Game/City/Meshes/Props/SM_ParkingMeter",
                             [M("M_Metal_Black"), M("M_Metal_Dark")], False, False)
    boll = await make_group("GRP_CITY_Bollards", "/Game/City/Meshes/Props/SM_Bollard",
                            [M("M_Metal_Black")], True, False)
    plant = await make_group("GRP_CITY_Planters", "/Game/City/Meshes/Props/SM_Planter",
                             [M("M_Concrete_Gray"), M("M_Soil"), M("M_Leaves")], True, True)
    news = await make_group("GRP_CITY_News", "/Game/City/Meshes/Props/SM_NewspaperBox",
                            [M("M_Paint_Blue"), M("M_Glass_Clear")], True, True)
    mail = await make_group("GRP_CITY_Mail", "/Game/City/Meshes/Props/SM_Mailbox",
                            [M("M_Paint_Blue"), M("M_Metal_Black")], True, True)
    bus = await make_group("GRP_CITY_BusShelters", "/Game/City/Meshes/Props/SM_BusShelter",
                           [M("M_Metal_Black"), M("M_Glass_Clear"), M("M_Wood_Bench")], True, True)
    cafe = await make_group("GRP_CITY_CafeTables", "/Game/City/Meshes/Props/SM_CafeTable",
                            [M("M_Metal_Black"), M("M_Metal_Dark"), M("M_Fabric_Cream")], True, True)
    dump = await make_group("GRP_CITY_Dumpsters", "/Game/City/Meshes/Props/SM_Dumpster",
                            [M("M_Dumpster_Green"), M("M_Metal_Black")], True, True)
    tree_a = await make_group("GRP_CITY_TreeA", "/Game/City/Meshes/Props/SM_Tree_A",
                              [M("M_Bark"), M("M_Leaves")], False, True)
    tree_b = await make_group("GRP_CITY_TreeB", "/Game/City/Meshes/Props/SM_Tree_B",
                              [M("M_Bark"), M("M_Leaves")], False, True)
    tree_c = await make_group("GRP_CITY_TreeC", "/Game/City/Meshes/Props/SM_Tree_C",
                              [M("M_Bark"), M("M_Leaves_Autumn")], False, True)
    pits = await make_group("GRP_CITY_TreePits", "/Game/City/Meshes/Props/SM_TreePit",
                            [M("M_Soil"), M("M_Metal_Dark")], False, False)
    grate = await make_group("GRP_CITY_Grates", "/Game/City/Meshes/Props/SM_Grate",
                             [M("M_Metal_Dark"), M("M_Metal_Black")], False, False)

    # streetlights along Market and avenues
    def light(x, y, yaw):
        add(lights, x, y, PODIUM_Z, yaw)
    for x in (-10500, -6500, -4500, -2500, 2500, 4500, 6500, 10500):
        light(x, -1000, 90)
        light(x, 1000, -90)
    for ax in (-8500, 0, 8500):
        for y in (-4500, 4500):
            light(ax - 950, y, 0)
            light(ax + 950, y, 180)
    # a few actual point lights at key corners
    for x, y in ((-8500, -1000), (0, -1000), (8500, 1000), (0, 4500), (-4500, -1000), (4500, 1000)):
        pl = ue.spawn_actor(unreal.PointLight, (x, y, PODIUM_Z + 850),
                            (0, 0, 0), "CITY_LIGHT_" + str(x) + "_" + str(y), "City/Lights")
        c = pl.light_component
        c.set_editor_property("intensity", 1200.0)
        c.set_editor_property("attenuation_radius", 1800.0)
        c.set_editor_property("light_color", unreal.Color(r=255, g=206, b=150, a=255))
        try:
            c.set_editor_property("cast_shadows", False)
        except Exception:
            pass

    # trees on sidewalks and in the park
    tree_positions = []
    for x in (-10000, -8000, -6000, -4000, -2000, 2000, 4000, 6000, 8000, 10000):
        tree_positions.append((x, -1180, 0))
        tree_positions.append((x, 1180, 0))
    for ax in (-8500, 0, 8500):
        for y in (-5600, -3600, 3600, 5600):
            tree_positions.append((ax - 1080, y, 0))
            tree_positions.append((ax + 1080, y, 0))
    park_rng = random.Random(77)
    for i in range(18):
        x = 4425 + park_rng.uniform(-2500, 2500)
        y = -4075 + park_rng.uniform(-2500, 2500)
        if abs(x - 4425) < 900 and abs(y + 4075) < 900:
            continue
        tree_positions.append((x, y, 1))
    for i, (x, y, park) in enumerate(tree_positions):
        group = (tree_a, tree_b, tree_c)[i % 3]
        add(group, x, y, PODIUM_Z, 0)
        if not park:
            add(pits, x, y, PODIUM_Z + 1, 0)
    # tree grates on Market
    for x in (-9000, -7000, -5000, 5000, 7000, 9000):
        add(grate, x, -1180, PODIUM_Z + 1.2, 0)

    # benches and furniture around the core
    bench_positions = [
        (-3200, -1120, 0), (3200, -1120, 0), (-3200, 1120, 180), (3200, 1120, 180),
        (1800, -2600, 90), (6800, -2600, 90), (1800, 2600, -90), (6800, 2600, -90),
        (-3600, -3000, 0), (-3600, -1800, 0), (5800, -4200, 0), (3200, -3800, 0),
    ]
    for x, y, yaw in bench_positions:
        add(bench, x, y, PODIUM_Z, yaw)
    for x, y in [(-1800, -1200), (1800, -1200), (-1800, 1200), (1800, 1200),
                 (-7600, -1200), (7600, 1200), (1800, -7000), (-1800, 7000)]:
        add(trash, x, y, PODIUM_Z, 0)
    for x, y in [(-1600, -1000), (1600, -1000), (-1600, 1000), (1600, 1000)]:
        add(hyd, x, y, PODIUM_Z, 0)
    for x, y in [(-2600, -780), (-5000, -780), (2600, -780), (5000, -780),
                 (-2600, 780), (5000, 780)]:
        add(meter, x, y, PODIUM_Z, 0)
    for x, y in [(-1500, -1000), (1500, -1000), (-1500, 1000), (1500, 1000)]:
        add(boll, x, y, PODIUM_Z, 0)
    for x, y in [(-3000, -1150), (3000, 1150), (-7600, -4000), (7600, 4000)]:
        add(plant, x, y, PODIUM_Z, 0)
    for x, y, yaw in [(-2400, -1120, 0), (2400, 1120, 180), (4700, -1120, 0), (-4700, 1120, 180)]:
        add(news, x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(-4200, -1120, 0), (4200, 1120, 180)]:
        add(mail, x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(-6000, -1150, 0), (6000, 1150, 180)]:
        add(bus, x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(2900, -4300, 0), (3700, -4300, 0), (3300, -4900, 0),
                      (-3300, -2100, 0), (5200, -2100, 0)]:
        add(cafe, x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(-3600, -5600, 0), (6100, -5600, 0), (-6000, 3600, 0), (3000, 5600, 0)]:
        add(dump, x, y, PODIUM_Z, yaw)

    # fountain + pavilion surroundings
    fountain_mesh = "/Game/City/Meshes/Props/SM_Fountain"
    if unreal.EditorAssetLibrary.does_asset_exist(fountain_mesh):
        ue.spawn_static_mesh(fountain_mesh, (4425, -4075, PODIUM_Z + 15), (0, 0, 0),
                             "CITY_Prop_Fountain", folder="City/Park")

    # parked cars
    paints = ["M_Paint_Silver", "M_Paint_Black", "M_Paint_White", "M_Paint_Red",
              "M_Paint_Blue", "M_Paint_Taxi"]
    cars = ["SM_Car_Sedan", "SM_Car_SUV", "SM_Car_Taxi", "SM_Car_Van", "SM_Car_Red", "SM_Car_Blue"]
    # Lane centres: Market parking lanes are y=+-650; central avenue x=+-605;
    # the outer avenues' kerb lanes are x=+-7895.  Face with the traffic on
    # that side (right-hand traffic).
    parked = [
        (-6800, -650, 0), (-4600, -650, 0), (-2800, -650, 0),
        (2800, -650, 0), (4800, -650, 0), (6800, -650, 0),
        (-7000, 650, 180), (-5000, 650, 180), (-3000, 650, 180),
        (3000, 650, 180), (5000, 650, 180), (7000, 650, 180),
        (-7895, -3600, 90), (-7895, 2500, 90),
        (7895, -3600, -90), (7895, 2500, -90),
        (-605, -4800, -90), (605, 4800, 90),
    ]
    for i, (x, y, yaw) in enumerate(parked):
        car_name = cars[i % len(cars)]
        actor = ue.spawn_static_mesh("/Game/City/Meshes/Vehicles/" + car_name,
                                     (x, y, 0), (0, yaw, 0), "CITY_Car_" + str(i),
                                     folder="City/ParkedCars")
        actor.static_mesh_component.set_material(0, M(paints[i % len(paints)]))
    ue.save_level()
    return "street scene built"


if __name__ == "__main__":
    print(build_ground())
