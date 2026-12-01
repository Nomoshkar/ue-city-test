"""Build the single-corner city benchmark (v4).

Assembles City Sample hero buildings together with their Level01 podium, adds a
proper street layout, Poly Haven props, City Sample vehicles and a third-person
PlayerStart. The original Lvl_CitySandbox is never touched.
"""
import math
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

# One-shot builder: EditorLevelSubsystem.new_level returns False if the level
# already exists, and run() aborts without touching the currently open level.
# Change this name (or delete the old level) before rebuilding.
LEVEL = "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4"
HERO = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/BPP_Bldg_Hero_CHA_A01_N1"
HERO_BASE = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/BPP_Bldg_Hero_CHA_A01_Level01_N1"
TOWER = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHA_Ref_N1"
TOWER_BASE = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHA_Ref_Level01_N1"
MAT = "/Game/City/Benchmark/Materials"
PH = "/Game/City/Benchmark/Imported/PolyHaven/Props"

HERO_POS = (3915, 6196, 15)
TOWER_POS = (-9000, 7000, 15)
GROUND_Z = 15.0

ASSETS = {}


def log(*a):
    print("[BUILD]", *a)


def find_asset(name, roots=None):
    if name in ASSETS:
        return ASSETS[name]
    roots = roots or ["/Game/CitySampleBuildings", "/Game/Deko_MatrixDemo",
                      "/Game/CitySampleVehicles", PH]
    for root in roots:
        assets = unreal.EditorAssetLibrary.list_assets(root, recursive=True, include_folder=False)
        for p in assets:
            if p.split(".")[-1] == name:
                ASSETS[name] = p
                return p
    return None


def load_mi(name):
    return unreal.EditorAssetLibrary.load_asset(MAT + "/" + name)


def ism_z_range(actor):
    lo = 1e9
    hi = -1e9
    count = 0
    for comp in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh:
            continue
        bounds = mesh.get_bounds()
        mmin = bounds.origin.z - bounds.box_extent.z
        mmax = bounds.origin.z + bounds.box_extent.z
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            s = t.scale3d
            lo = min(lo, t.translation.z + mmin * s.z)
            hi = max(hi, t.translation.z + mmax * s.z)
            count += 1
    return lo, hi, count


def spawn_prefab(path, loc, yaw=0.0, label=None, scale=1.0):
    bp = unreal.EditorAssetLibrary.load_asset(path)
    if not bp:
        log("prefab missing", path)
        return None
    actor = ue.spawn_actor(bp.generated_class(), loc, (0, yaw, 0),
                           label or path.split("/")[-1].split(".")[0], "City/Benchmark")
    if scale != 1.0:
        actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return actor


def align_pair(main, base, ground_z=GROUND_Z):
    """Shift a level-instance building so its Level01 podium sits on the street."""
    lo, hi, n = ism_z_range(base)
    delta = ground_z - lo
    for actor in (main, base):
        p = actor.get_actor_location()
        actor.set_actor_location(unreal.Vector(p.x, p.y, p.z + delta), False, False)
    mlo, mhi, mn = ism_z_range(main)
    log("pair", main.get_actor_label(), "base_z", round(lo + delta, 1), round(hi + delta, 1),
        "main_z", round(mlo, 1), round(mhi, 1), "instances", n, mn)
    return delta


def spawn_mesh(path, loc, yaw=0.0, scale=1.0, label=None, materials=None, ground=True):
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    if not mesh:
        log("mesh missing", path)
        return None
    actor = ue.spawn_actor(unreal.StaticMeshActor, loc, (0, yaw, 0),
                           label or mesh.get_name(), "City/Benchmark")
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if materials:
        for i, m in enumerate(materials):
            if m:
                comp.set_material(i, m)
    actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if ground:
        b = mesh.get_bounds()
        actor.set_actor_location(
            unreal.Vector(loc[0], loc[1], loc[2] + (b.box_extent.z - b.origin.z) * scale),
            False, False)
    return actor


def cube(label, center, size, mat, folder="City/Benchmark/Ground", collision=True):
    actor = ue.spawn_actor(unreal.StaticMeshActor, center, (0, 0, 0), label, folder)
    comp = actor.static_mesh_component
    comp.set_static_mesh(unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube"))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if mat:
        comp.set_material(0, mat)
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    if not collision:
        actor.set_actor_enable_collision(False)
    return actor


def strip(label, x, y, z, sx, sy, mat, yaw=0.0):
    return cube(label, (x, y, z), (sx, sy, 2.0), mat, "City/Benchmark/Markings", collision=False)


def build_ground():
    asphalt = load_mi("MI_Bench_Asphalt")
    sidewalk = load_mi("MI_Bench_Sidewalk")
    white = load_mi("MI_Bench_Paint_White")
    yellow = load_mi("MI_Bench_Paint_Yellow")
    dark = load_mi("MI_Bench_Paint_Dark")
    curb = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Curb")

    # Four 106.5 m blocks around a 27 m road grid.
    cube("ROAD_Base", (0, 0, -5), (24000, 24000, 10), asphalt)
    for name, cx, cy in (("NE", 6675, 6675), ("NW", -6675, 6675),
                         ("SE", 6675, -6675), ("SW", -6675, -6675)):
        cube("SIDEWALK_" + name, (cx, cy, 7.5), (10650, 10650, 15), sidewalk)

    # Curbs: 20 cm wide, 15 cm high, on the eight block edges.
    for side, cx, cy, sx, sy in (
        ("NE_W", 1345, 6675, 20, 10650), ("NE_S", 6675, 1345, 10650, 20),
        ("NW_E", -1345, 6675, 20, 10650), ("NW_S", -6675, 1345, 10650, 20),
        ("SE_W", 1345, -6675, 20, 10650), ("SE_N", 6675, -1345, 10650, 20),
        ("SW_E", -1345, -6675, 20, 10650), ("SW_N", -6675, -1345, 10650, 20),
    ):
        cube("CURB_" + side, (cx, cy, 7.5), (sx, sy, 15), curb)

    # Centre lines (stop at the intersection).
    for y in (-15, 15):
        for x0, x1 in ((-11000, -1650), (1650, 11000)):
            strip("PaintYellowEW", (x0 + x1) / 2, y, 0.25, x1 - x0, 12, yellow)
    for x in (-15, 15):
        for y0, y1 in ((-11000, -1650), (1650, 11000)):
            strip("PaintYellowNS", x, (y0 + y1) / 2, 0.25, 12, y1 - y0, yellow)

    # One dashed lane divider each side of the centre line.
    for y in (-350, 350):
        for x0, x1 in ((-11000, -1650), (1650, 11000)):
            x = x0 + 150
            while x < x1:
                strip("PaintWhiteDashEW", x, y, 0.25, 300, 12, white)
                x += 900
    for x in (-350, 350):
        for y0, y1 in ((-11000, -1650), (1650, 11000)):
            y = y0 + 150
            while y < y1:
                strip("PaintWhiteDashNS", x, y, 0.25, 12, 300, white)
                y += 900

    # Edge lines along the kerb.
    for y in (-1250, 1250):
        for x0, x1 in ((-11000, -1650), (1650, 11000)):
            strip("PaintEdgeEW", (x0 + x1) / 2, y, 0.25, x1 - x0, 12, white)
    for x in (-1250, 1250):
        for y0, y1 in ((-11000, -1650), (1650, 11000)):
            strip("PaintEdgeNS", x, (y0 + y1) / 2, 0.25, 12, y1 - y0, white)

    # Continental crosswalks inside each edge of the intersection.  The bars
    # stop short of the corner squares so the two crossings do not form a plus.
    # North/south crossings: stripes run along Y, repeat across X.
    for tag, cy in (("N", 1150), ("S", -1150)):
        for i in range(15):
            x = -910 + i * 130
            strip("Crosswalk2_" + tag + "_" + str(i), x, cy, 0.35, 55, 400, white)
    # East/west crossings: stripes run along X, repeat across Y.
    for tag, cx in (("E", 1150), ("W", -1150)):
        for i in range(15):
            y = -910 + i * 130
            strip("Crosswalk2_" + tag + "_" + str(i), cx, y, 0.35, 400, 55, white)

    # Sidewalk score lines on the hero frontage.
    for i in range(8):
        x = 2100 + i * 500
        strip("JointFront", x, 1600, 15.15, 12, 500, dark)
    for y in (1500, 1700):
        strip("JointSide", 3800, y, 15.15, 3600, 12, dark)


def build_glass_overrides():
    MEL = unreal.MaterialEditingLibrary
    sources = {
        "WallGlass": "/Game/CitySampleBuildings/Building/CH/A/Kit_Bldg_CHa_L1_A/Material/MI/MI_CHA_L01_A_Wall_01_2",
        "EntranceGlass": "/Game/CitySampleBuildings/Building/CH/A/Kit_Bldg_CHa_L1_A/Material/MI/MI_CHA_L01_A_Entrance_01_1",
    }
    out = {}
    for key, src_path in sources.items():
        src = unreal.EditorAssetLibrary.load_asset(src_path)
        if not src:
            log("glass source missing", src_path)
            continue
        name = "MI_Bench_L01_" + key
        path = MAT + "/" + name
        ue.delete_asset(path)
        factory = unreal.MaterialInstanceConstantFactoryNew()
        mi = ue.AT.create_asset(name, MAT, unreal.MaterialInstanceConstant, factory)
        MEL.set_material_instance_parent(mi, src)
        MEL.set_material_instance_scalar_parameter_value(mi, "Exposure", 0.7)
        MEL.set_material_instance_scalar_parameter_value(mi, "BlindsBrightness", 0.9)
        MEL.update_material_instance(mi)
        ue.save_asset(path)
        out[key] = mi
        log("glass", name)
    return out


def apply_glass(actor, overrides):
    for comp in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh:
            continue
        for i in range(mesh.get_num_sections(0)):
            mat = comp.get_material(i)
            if not mat:
                continue
            name = mat.get_name()
            if "Wall_01_2" in name and "WallGlass" in overrides:
                comp.set_material(i, overrides["WallGlass"])
            elif "Entrance_01_1" in name and "EntranceGlass" in overrides:
                comp.set_material(i, overrides["EntranceGlass"])


def blocker(label, center, size):
    """Invisible block-all box for a prefab whose per-mesh collision is spotty."""
    actor = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", center, (0, 0, 0),
                                 label, folder="City/Benchmark/Collision")
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    actor.set_actor_hidden(True)
    actor.set_actor_hidden_in_game(True)
    comp = actor.static_mesh_component
    comp.set_collision_profile_name("BlockAll")
    comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    return actor


def build_buildings():
    hero = spawn_prefab(HERO, HERO_POS, 180.0, "BENCH_Hero_CHA")
    hero_base = spawn_prefab(HERO_BASE, HERO_POS, 180.0, "BENCH_Hero_Base")
    tower = spawn_prefab(TOWER, TOWER_POS, 0.0, "BENCH_Tower_CHA")
    tower_base = spawn_prefab(TOWER_BASE, TOWER_POS, 0.0, "BENCH_Tower_Base")
    log("actors", hero, hero_base, tower, tower_base)
    if hero and hero_base:
        align_pair(hero, hero_base)
    if tower and tower_base:
        align_pair(tower, tower_base)
    glass = build_glass_overrides()
    if hero_base:
        apply_glass(hero_base, glass)
    if tower_base:
        apply_glass(tower_base, glass)
    blocker("BENCH_HeroCollision", (3915, 6196, 2000), (4130, 8692, 4000))
    blocker("BENCH_TowerCollision", (-9000, 7000, 6790), (3910, 4360, 13580))
    return hero, hero_base, tower, tower_base


def bench(x, y, yaw, tag):
    parts = ("seat", "seat_back", "legs_single", "legs_double", "arm_rest_01",
             "arm_rest_02", "back_support_l", "back_support_r", "crossbar")
    base = PH + "/modular_street_seating_4k/StaticMeshes/"
    for part in parts:
        spawn_mesh(base + part, (x, y, GROUND_Z), yaw, 1.0,
                   "BENCH_Bench_" + tag + "_" + part, ground=False)


def build_props():
    lamp = PH + "/street_lamp_01_4k/StaticMeshes/street_lamp_01_4k"
    hydrant = PH + "/fire_hydrant_4k/StaticMeshes/fire_hydrant"
    trash = PH + "/metal_trash_can_4k/StaticMeshes/metal_trash_can"
    tree = PH + "/tree_small_02_4k/StaticMeshes/tree_small_02_4k"

    for i, (x, y) in enumerate(((1900, 1450), (5700, 1450))):
        spawn_mesh(lamp, (x, y, GROUND_Z), 0.0, 1.0, "BENCH_Lamp_" + str(i))
    spawn_mesh(hydrant, (1750, 1520, GROUND_Z), 0.0, 1.0, "BENCH_Hydrant")
    for i, (x, y) in enumerate(((3350, 1480), (5050, 1480))):
        spawn_mesh(trash, (x, y, GROUND_Z), 0.0, 1.1, "BENCH_Trash_" + str(i))

    for i, (x, y, s) in enumerate(((2300, 1450, 1.35), (4200, 1450, 1.5), (5550, 1450, 1.3))):
        spawn_mesh(tree, (x, y, GROUND_Z), 25 + i * 55, s, "BENCH_Tree_" + str(i))
        cube("BENCH_TreePit_" + str(i), (x, y, 15.4), (170, 170, 2),
             load_mi("MI_Bench_Paint_Dark"), "City/Benchmark/Props", collision=False)

    bench(3000, 1700, 180.0, "A")
    bench(4800, 1700, 180.0, "B")

    clock = find_asset("SM_BLDG_Prop_Clock_Corner_A01_N1", ["/Game/Deko_MatrixDemo"])
    if clock:
        spawn_mesh(clock, (1650, 1660, GROUND_Z), 45.0, 1.0, "BENCH_CornerClock")

    sign = find_asset("SM_CTY_StreetSign_A01_N1", ["/Game/Deko_MatrixDemo"])
    if sign:
        pole_mat = unreal.EditorAssetLibrary.load_asset("/Game/City/Materials/Instances/M_Metal_Black")
        pole = ue.spawn_static_mesh("/Engine/BasicShapes/Cylinder", (1530, 1530, 165), (0, 0, 0),
                                    "BENCH_SignPole", material_override=[pole_mat],
                                    folder="City/Benchmark/Props")
        pole.set_actor_scale3d(unreal.Vector(0.05, 0.05, 3.0))
        spawn_mesh(sign, (1530, 1530, 330), 45.0, 1.5, "BENCH_StreetSign", ground=False)

    car2 = find_asset("SM_vehCar_vehicle02_LOD", ["/Game/CitySampleVehicles"])
    car3 = find_asset("SM_vehCar_vehicle03_LOD", ["/Game/CitySampleVehicles"])
    van = find_asset("SM_vehVan_vehicle01_LOD", ["/Game/CitySampleVehicles"])
    if car2:
        spawn_mesh(car2, (2700, -1000, 0), 0.0, 1.0, "BENCH_ParkedCar_A")
    if car3:
        spawn_mesh(car3, (6100, -1000, 0), 180.0, 1.0, "BENCH_ParkedCar_B")
    if van:
        spawn_mesh(van, (-1000, 3400, 0), 90.0, 1.0, "BENCH_ParkedVan")


def build_environment():
    ue.setup_environment()
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-38, yaw=90, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 8.0)
            c.set_editor_property("temperature", 5600.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=248, b=235, a=255))
            try:
                c.set_editor_property("forward_shading_priority", 1)
            except Exception:
                pass
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 5.0)
            try:
                c.set_editor_property("real_time_capture", False)
                c.recapture_sky()
            except Exception:
                pass
        elif isinstance(a, unreal.ExponentialHeightFog):
            c = a.component
            c.set_editor_property("fog_density", 0.0035)
            c.set_editor_property("fog_height_falloff", 0.2)
            c.set_editor_property("volumetric_fog_distance", 14000.0)
            c.set_editor_property("volumetric_fog_extinction_scale", 0.15)
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
            s.set_editor_property("auto_exposure_bias", -1.0)
            s.set_editor_property("override_auto_exposure_bias", True)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.3)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.12)
            s.set_editor_property("override_motion_blur_amount", True)
            s.set_editor_property("motion_blur_amount", 0.0)
            a.set_editor_property("settings", s)

    fill = ue.spawn_actor(unreal.DirectionalLight, (0, 0, 3000), (0, 0, 0),
                          "BENCH_FillSun", "City/Benchmark/Lighting")
    fill.set_actor_rotation(unreal.Rotator(pitch=-20, yaw=0, roll=0), False)
    c = fill.light_component
    try:
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception:
        pass
    c.set_editor_property("intensity", 2.0)
    c.set_editor_property("light_color", unreal.Color(r=155, g=180, b=230, a=255))
    try:
        c.set_editor_property("cast_shadows", False)
        c.set_editor_property("atmosphere_sun_light", False)
        c.set_editor_property("forward_shading_priority", 0)
    except Exception:
        pass


def build_player_and_bounds():
    ue.spawn_actor(unreal.PlayerStart, (-1800, -1800, 100), (0, 45, 0),
                   "BENCH_PlayerStart", "City/Benchmark/Gameplay")
    for name, loc, scale in (
        ("N", (0, 10500, 500), (210, 5, 10)),
        ("S", (0, -10500, 500), (210, 5, 10)),
        ("E", (10500, 0, 500), (5, 210, 10)),
        ("W", (-10500, 0, 500), (5, 210, 10)),
    ):
        a = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", loc, (0, 0, 0),
                                 "BENCH_Boundary_" + name, folder="City/Benchmark/Gameplay")
        a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_hidden(True)
        a.set_actor_hidden_in_game(True)
        a.set_actor_enable_collision(True)


def _post_process_volume():
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            return a
    return None


def _set_capture_exposure(pp):
    # Beauty stills use the brighter capture exposure; gameplay keeps manual -1 EV.
    s = pp.get_editor_property("settings")
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
    s.set_editor_property("override_auto_exposure_min_brightness", True)
    s.set_editor_property("auto_exposure_min_brightness", 0.85)
    s.set_editor_property("override_auto_exposure_max_brightness", True)
    s.set_editor_property("auto_exposure_max_brightness", 0.85)
    s.set_editor_property("auto_exposure_bias", 1.0)
    s.set_editor_property("override_auto_exposure_bias", False)
    pp.set_editor_property("settings", s)


def _set_game_exposure(pp):
    s = pp.get_editor_property("settings")
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("auto_exposure_bias", -1.0)
    s.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("settings", s)


def run():
    ok = ue.LES.new_level(LEVEL, False)
    log("new_level", ok)
    if not ok:
        return "ABORT: could not create benchmark level; city untouched"
    build_environment()
    build_ground()
    build_buildings()
    build_props()
    build_player_and_bounds()
    ue.save_level()

    pp = _post_process_volume()
    if pp:
        _set_capture_exposure(pp)

    shots = []
    for name, loc, target, fov in [
        ("benchmark_final_hero", (-500, -2200, 650), (3500, 4000, 950), 52.0),
        ("benchmark_final_street", (-300, -1200, 190), (2600, 2000, 450), 58.0),
        ("benchmark_final_corner", (900, -200, 190), (2500, 1800, 350), 58.0),
        ("benchmark_final_south", (3915, -2500, 500), (3915, 5000, 500), 60.0),
        ("benchmark_final_aerial", (-7000, -9000, 4000), (3000, 4000, 600), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            log("capture error", name, exc)
    log("shots", shots)
    if pp:
        _set_game_exposure(pp)
    ue.save_level()
    return shots


if __name__ == "__main__":
    print(run())
