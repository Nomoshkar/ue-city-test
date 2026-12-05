"""Unreal-native modular city kit.

Every mesh here is generated from GeometryScript primitives inside Unreal and
baked to a StaticMesh asset.  Dimensions are centimetres.
"""
import math
import importlib
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
importlib.reload(ue)

MAT_INST = ue.MAT_ROOT + "/Instances"
PROPS = ue.MESH_ROOT + "/Props"
VEHICLES = ue.MESH_ROOT + "/Vehicles"


def M(name):
    return unreal.EditorAssetLibrary.load_asset(MAT_INST + "/" + name)


def finish(name, dm, materials, folder=PROPS, collision=True):
    mesh = ue.bake_static_mesh(dm, name, folder, enable_collision=collision,
                               collision_mode=unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
    ue.set_static_mesh_materials(mesh, materials)
    return mesh


def box(dm, x, y, z, sx, sy, sz, mat=0, rot=(0, 0, 0)):
    ue.append_box(dm, (x, y, z), (sx, sy, sz), mat, rot)


def cyl(dm, x, y, z, radius, height, mat=0, rot=(0, 0, 0)):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", mat)
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_cylinder(
        dm, opts, xf, float(radius), float(height), 12, 0, True,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)


def cone(dm, x, y, z, r0, r1, height, mat=0, rot=(0, 0, 0)):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", mat)
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_cone(
        dm, opts, xf, float(r0), float(r1), float(height), 12, 0, True,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)


def sphere(dm, x, y, z, r, mat=0):
    opts = unreal.GeometryScriptPrimitiveOptions()
    opts.set_editor_property("material_id", mat)
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(0, 0, 0),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_sphere_lat_long(
        dm, opts, xf, float(r), 12, 8,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)


# ---------------------------------------------------------------- windows
def make_windows():
    # Residential punched window: origin at wall plane, protrudes toward -Y.
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -6, 0, 160, 12, 210, 0)
    box(dm, 0, -13, 0, 136, 3, 176, 1)
    # four frame bars over the glass
    box(dm, 0, -14, 94, 160, 8, 12, 0)
    box(dm, 0, -14, -94, 160, 8, 12, 0)
    box(dm, -74, -14, 0, 12, 8, 188, 0)
    box(dm, 74, -14, 0, 12, 8, 188, 0)
    box(dm, 0, -13, 45, 136, 7, 7, 0)
    box(dm, 0, -10, -102, 180, 18, 12, 2)  # sill
    box(dm, 0, -7, 104, 180, 14, 14, 2)   # lintel
    finish("SM_Window_Residential", dm,
           [M("M_Metal_Black"), M("M_Glass_Office"), M("M_Trim_LightStone")],
           collision=False)

    # Office window, wider with central mullion and spandrel.
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -6, 0, 240, 12, 220, 0)
    box(dm, -59, -13, 8, 110, 3, 185, 1)
    box(dm, 59, -13, 8, 110, 3, 185, 1)
    box(dm, 0, -14, 8, 12, 8, 196, 0)
    box(dm, 0, -14, 105, 240, 8, 12, 0)
    box(dm, 0, -14, -94, 240, 8, 14, 0)
    box(dm, -115, -14, 8, 12, 8, 196, 0)
    box(dm, 115, -14, 8, 12, 8, 196, 0)
    box(dm, 0, -5, -120, 240, 10, 20, 2)  # spandrel band
    finish("SM_Window_Office", dm,
           [M("M_Metal_Dark"), M("M_Glass_Office"), M("M_Trim_DarkStone")],
           collision=False)

    # Large storefront bay.
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -6, 150, 400, 12, 300, 0)
    box(dm, 0, 40, 150, 380, 4, 280, 2)  # dark interior backing
    box(dm, 0, -13, 150, 372, 3, 270, 1)
    box(dm, 0, -14, 150, 12, 8, 280, 0)
    box(dm, -192, -14, 150, 14, 8, 280, 0)
    box(dm, 192, -14, 150, 14, 8, 280, 0)
    box(dm, 0, -14, 18, 400, 8, 24, 0)   # kickplate
    box(dm, 0, -14, 248, 400, 8, 30, 0)  # transom
    box(dm, 0, -14, 280, 400, 8, 10, 0)
    finish("SM_Window_Storefront", dm,
           [M("M_Metal_Black"), M("M_Glass_Storefront"), M("M_Roof_Dark")],
           collision=False)

    # Recessed double entrance door. Origin at the bottom of the frame.
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -5, 135, 210, 12, 270, 0)
    box(dm, 0, -13, 135, 180, 3, 240, 1)
    box(dm, 0, -14, 135, 10, 8, 250, 0)
    box(dm, 0, -14, 253, 200, 8, 12, 0)
    box(dm, 0, -14, 13, 200, 8, 12, 0)
    box(dm, -95, -14, 135, 12, 8, 240, 0)
    box(dm, 95, -14, 135, 12, 8, 240, 0)
    box(dm, 0, -17, 165, 8, 6, 60, 2)  # push bar
    finish("SM_Door_Storefront", dm,
           [M("M_Metal_Black"), M("M_Glass_Storefront"), M("M_Chrome")],
           collision=False)

    # Arched bank door surround (simple classical frame, no arch). Origin at bottom.
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -10, 170, 280, 20, 340, 0)
    box(dm, 0, -22, 170, 220, 10, 300, 1)
    box(dm, 0, -30, 310, 300, 12, 30, 0)
    box(dm, -120, -30, 170, 36, 12, 300, 0)
    box(dm, 120, -30, 170, 36, 12, 300, 0)
    finish("SM_Door_Grand", dm,
           [M("M_Trim_LightStone"), M("M_Glass_Storefront")],
           collision=False)

    # Awning
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -70, 30, 320, 150, 8, 0, rot=(8, 0, 0))
    box(dm, 0, -144, -2, 320, 8, 26, 0)
    box(dm, -158, -70, -2, 8, 150, 26, 0)
    box(dm, 158, -70, -2, 8, 150, 26, 0)
    box(dm, 0, -8, 42, 320, 6, 6, 1)
    box(dm, -150, -80, 38, 6, 150, 6, 1)
    box(dm, 150, -80, 38, 6, 150, 6, 1)
    finish("SM_Awning", dm, [M("M_Fabric_Red"), M("M_Metal_Black")], collision=False)

    # Balcony
    dm = ue.new_dynamic_mesh()
    box(dm, 0, -70, 0, 300, 150, 16, 0)
    for x in (-145, 0, 145):
        box(dm, x, -145, 55, 6, 6, 100, 1)
    for y in (-70, -120):
        box(dm, -145, y, 55, 6, 6, 100, 1)
        box(dm, 145, y, 55, 6, 6, 100, 1)
    box(dm, 0, -145, 105, 300, 8, 8, 1)
    box(dm, -145, -70, 105, 8, 160, 8, 1)
    box(dm, 145, -70, 105, 8, 160, 8, 1)
    finish("SM_Balcony", dm, [M("M_Trim_LightStone"), M("M_Metal_Black")], collision=False)

    # Fire escape (three landings)
    dm = ue.new_dynamic_mesh()
    for z in (0, 320, 640):
        box(dm, 0, -75, z, 320, 150, 10, 0)
        for x in (-150, -75, 0, 75, 150):
            box(dm, x, -148, z + 55, 5, 5, 100, 0)
        box(dm, 0, -148, z + 105, 320, 6, 6, 0)
        box(dm, -150, -75, z + 105, 6, 150, 6, 0)
        box(dm, 150, -75, z + 105, 6, 150, 6, 0)
    # ladder/stairs between landings
    box(dm, 0, -100, 160, 60, 10, 330, 0, rot=(22, 0, 0))
    box(dm, 0, -100, 480, 60, 10, 330, 0, rot=(22, 0, 0))
    box(dm, 0, -125, 160, 10, 40, 330, 0, rot=(22, 0, 0))
    box(dm, 0, -125, 480, 10, 40, 330, 0, rot=(22, 0, 0))
    finish("SM_FireEscape", dm, [M("M_Metal_Black")], collision=False)
    return "windows built"


# ---------------------------------------------------------------- street furniture
def make_street():
    # Streetlight: base, 8m pole, 4m arm, lamp head
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 25, 22, 50, 0)
    cyl(dm, 0, 0, 420, 11, 800, 0)
    # arm (approximate curve with three segments)
    cyl(dm, 55, 0, 810, 8, 120, 0, rot=(90, 0, 0))
    cyl(dm, 145, 0, 840, 8, 80, 0, rot=(78, 0, 0))
    cyl(dm, 230, 0, 860, 8, 100, 0, rot=(68, 0, 0))
    box(dm, 285, 0, 855, 90, 34, 22, 0)
    box(dm, 285, 0, 840, 70, 26, 6, 1)
    finish("SM_Streetlight", dm, [M("M_Metal_Green"), M("M_Lamp_Warm")])

    # Traffic signal: front faces +X, arm extends +Y.
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 30, 24, 60, 0)
    cyl(dm, 0, 0, 300, 12, 600, 0)
    box(dm, 0, 290, 585, 18, 580, 18, 0)  # mast arm
    box(dm, 0, 585, 560, 38, 40, 130, 0)  # housing
    # lenses on the front (+X) face, red top
    for z, mat in ((600, 1), (560, 2), (520, 3)):
        cyl(dm, 22, 585, z, 12, 6, mat, rot=(90, 0, 0))
        box(dm, 38, 585, z + 18, 30, 28, 4, 4)  # visor
    box(dm, 0, 585, 634, 44, 48, 8, 4)
    finish("SM_TrafficSignal", dm,
           [M("M_Metal_Black"), M("M_Signal_RedOff"), M("M_Signal_YellowOff"),
            M("M_Signal_GreenOff"), M("M_Roof_Dark")])

    # Bench
    dm = ue.new_dynamic_mesh()
    for i in range(5):
        box(dm, -90 + i * 36, 0, 45, 32, 150, 5, 0)
    for i in range(3):
        box(dm, -90 + i * 90, 0, 45, 32, 150, 5, 0)
    box(dm, -90, -68, 85, 32, 5, 85, 0, rot=(8, 0, 0))
    box(dm, 90, -68, 85, 32, 5, 85, 0, rot=(8, 0, 0))
    box(dm, 0, -68, 115, 200, 5, 12, 0)
    box(dm, -90, 0, 22, 8, 140, 44, 1)
    box(dm, 90, 0, 22, 8, 140, 44, 1)
    finish("SM_Bench", dm, [M("M_Wood_Bench"), M("M_Metal_Black")])

    # Trash can
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 42, 30, 84, 0)
    cyl(dm, 0, 0, 84, 32, 5, 1)
    cyl(dm, 0, 0, 90, 10, 8, 1)
    finish("SM_TrashCan", dm, [M("M_Metal_Dark"), M("M_Metal_Black")])

    # Hydrant
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 30, 13, 60, 0)
    cyl(dm, 0, 0, 66, 16, 12, 0)
    sphere(dm, 0, 0, 74, 12, 0)
    cyl(dm, 0, 0, 38, 7, 34, 0, rot=(0, 0, 90))
    cyl(dm, 0, 0, 12, 18, 12, 0)
    finish("SM_Hydrant", dm, [M("M_Hydrant_Red"), M("M_Metal_Dark")])

    # Parking meter
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 50, 4, 100, 0)
    box(dm, 0, 0, 112, 22, 14, 34, 0)
    box(dm, 0, -8, 116, 14, 2, 16, 1)
    finish("SM_ParkingMeter", dm, [M("M_Metal_Black"), M("M_Metal_Dark")])

    # Bollard
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 45, 9, 90, 0)
    sphere(dm, 0, 0, 90, 9, 0)
    finish("SM_Bollard", dm, [M("M_Metal_Black")])

    # Planter with shrub
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 25, 90, 90, 50, 0)
    box(dm, 0, 0, 48, 78, 78, 6, 1)
    sphere(dm, 0, 0, 75, 38, 2)
    sphere(dm, 20, 10, 88, 28, 2)
    sphere(dm, -18, -8, 85, 26, 2)
    finish("SM_Planter", dm, [M("M_Concrete_Gray"), M("M_Soil"), M("M_Leaves")])

    # Newspaper box
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 55, 50, 44, 90, 0)
    box(dm, 0, -23, 65, 38, 3, 55, 1)
    box(dm, 0, 0, 102, 50, 44, 5, 0)
    finish("SM_NewspaperBox", dm, [M("M_Paint_Blue"), M("M_Glass_Clear")])

    # Mailbox
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 82, 58, 44, 46, 0)
    box(dm, 0, 0, 110, 58, 44, 10, 0)
    cyl(dm, 0, 0, 55, 6, 55, 1)
    finish("SM_Mailbox", dm, [M("M_Paint_Blue"), M("M_Metal_Black")])

    # Cafe table and umbrella
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 36, 42, 5, 0)
    cyl(dm, 0, 0, 20, 5, 40, 1)
    box(dm, 0, 0, 76, 75, 75, 4, 0)
    cyl(dm, 0, 0, 130, 4, 110, 1)
    cone(dm, 0, 0, 205, 120, 10, 50, 2)
    finish("SM_CafeTable", dm, [M("M_Metal_Black"), M("M_Metal_Dark"), M("M_Fabric_Cream")])

    # Bus shelter
    dm = ue.new_dynamic_mesh()
    for x in (-220, 220):
        for y in (-95, 95):
            box(dm, x, y, 140, 8, 8, 280, 0)
    box(dm, 0, 0, 282, 460, 210, 8, 0)
    box(dm, 0, -100, 160, 440, 4, 240, 1)
    box(dm, 0, 0, 45, 300, 60, 8, 2)
    finish("SM_BusShelter", dm, [M("M_Metal_Black"), M("M_Glass_Clear"), M("M_Wood_Bench")])

    # Dumpster
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 62, 180, 100, 110, 0)
    box(dm, 0, 0, 120, 184, 104, 8, 1)
    box(dm, 0, 0, 6, 184, 104, 6, 1)
    finish("SM_Dumpster", dm, [M("M_Dumpster_Green"), M("M_Metal_Black")])

    # Water tower (rooftop)
    dm = ue.new_dynamic_mesh()
    for x, y in ((-120, -120), (120, -120), (-120, 120), (120, 120)):
        box(dm, x, y, 120, 12, 12, 240, 0)
    cyl(dm, 0, 0, 360, 170, 240, 0)
    cone(dm, 0, 0, 500, 180, 10, 90, 1)
    box(dm, 0, 0, 240, 300, 12, 12, 0)
    finish("SM_WaterTower", dm, [M("M_Metal_Dark"), M("M_Roof_Dark")])

    # Rooftop HVAC
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 40, 160, 90, 80, 0)
    cyl(dm, 0, -46, 55, 28, 6, 1, rot=(0, 0, 90))
    box(dm, 0, 0, 82, 150, 80, 6, 0)
    finish("SM_HVAC", dm, [M("M_Metal_Dark"), M("M_Metal_Black")])

    # Antenna
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 180, 5, 360, 0)
    for z in (120, 220, 300):
        box(dm, 0, 0, z, 90, 5, 5, 0)
    finish("SM_Antenna", dm, [M("M_Metal_Dark")])

    # Trash / subway grate
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 1, 90, 50, 2, 0)
    for i in range(6):
        box(dm, -36 + i * 14, 0, 3, 4, 46, 2, 1)
    finish("SM_Grate", dm, [M("M_Metal_Dark"), M("M_Metal_Black")], collision=False)

    # Tree pit with a metal edge and grate slats
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 1, 150, 150, 2, 0)
    for i in range(5):
        box(dm, -56 + i * 28, 0, 3, 6, 146, 2, 1)
    box(dm, 0, 73, 3, 160, 14, 4, 1)
    box(dm, 0, -73, 3, 160, 14, 4, 1)
    box(dm, 73, 0, 3, 14, 132, 4, 1)
    box(dm, -73, 0, 3, 14, 132, 4, 1)
    finish("SM_TreePit", dm, [M("M_Soil"), M("M_Metal_Dark")], collision=False)

    # Park fountain
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 33, 360, 66, 0)
    cyl(dm, 0, 0, 64, 330, 6, 1)
    cyl(dm, 0, 0, 130, 75, 160, 0)
    cyl(dm, 0, 0, 218, 160, 18, 0)
    cyl(dm, 0, 0, 228, 140, 5, 1)
    cyl(dm, 0, 0, 240, 20, 40, 0)
    finish("SM_Fountain", dm, [M("M_Trim_LightStone"), M("M_Water")], collision=True)

    return "street furniture built"


# ---------------------------------------------------------------- nature
def make_tree(name, seed):
    import random
    rng = random.Random(seed)
    dm = ue.new_dynamic_mesh()
    h = 420 + rng.random() * 80
    cyl(dm, 0, 0, h * 0.5, 18, h, 0)
    # branches
    for i in range(4):
        ang = rng.uniform(0, 360)
        bx = math.cos(math.radians(ang)) * 40
        by = math.sin(math.radians(ang)) * 40
        cyl(dm, bx * 0.5, by * 0.5, h * 0.72, 6, 140, 0, rot=(20, ang, 0))
    # canopy clusters
    for i in range(6):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(20, 110)
        x = math.cos(ang) * rad
        y = math.sin(ang) * rad
        z = h + 70 + rng.uniform(-30, 80)
        sphere(dm, x, y, z, rng.uniform(85, 135), 1)
    finish(name, dm, [M("M_Bark"), M("M_Leaves")], collision=False)


def make_nature():
    make_tree("SM_Tree_A", 11)
    make_tree("SM_Tree_B", 22)
    make_tree("SM_Tree_C", 33)
    return "trees built"


# ---------------------------------------------------------------- road kit
def make_road():
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 0.5, 300, 15, 1, 0)
    finish("SM_RoadPaint_White", dm, [M("M_RoadPaint_White")], collision=False)
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 0.5, 300, 15, 1, 0)
    finish("SM_RoadPaint_Yellow", dm, [M("M_RoadPaint_Yellow")], collision=False)
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 0.5, 300, 60, 1, 0)
    finish("SM_CrosswalkStripe", dm, [M("M_RoadPaint_White")], collision=False)
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 0.6, 300, 60, 1, 0)
    box(dm, 110, 0, 2.0, 60, 18, 1, 0, rot=(0, 0, 35))
    box(dm, 110, 0, 2.0, 60, 18, 1, 0, rot=(0, 0, -35))
    finish("SM_RoadArrow", dm, [M("M_RoadPaint_White")], collision=False)
    dm = ue.new_dynamic_mesh()
    cyl(dm, 0, 0, 1, 42, 2, 0)
    finish("SM_Manhole", dm, [M("M_Metal_Dark")], collision=False)
    dm = ue.new_dynamic_mesh()
    box(dm, 0, 0, 1, 90, 55, 2, 0)
    for i in range(5):
        box(dm, -34 + i * 17, 0, 2.2, 6, 50, 1, 1)
    finish("SM_StormDrain", dm, [M("M_Metal_Dark"), M("M_Metal_Black")], collision=False)
    return "road kit built"


# ---------------------------------------------------------------- vehicles
# Car meshes are built from an extruded side silhouette, so the body, roof and
# wheel arches are one continuous shape instead of stacked boxes.  Rotation
# helpers below take (pitch, yaw, roll) and always use keyword Rotator
# construction; the older box()/cyl() helpers disagree on tuple order.
VEHICLE_MATS = [
    "M_Paint_Silver",  # 0 paint (overridden per actor)
    "M_Car_Glass",     # 1 two-sided glass
    "M_Tire",          # 2 tyre
    "M_Chrome",        # 3 chrome
    "M_Headlight",     # 4 headlight
    "M_Taillight",     # 5 taillight
    "M_Metal_Black",   # 6 dark trim / grille
    "M_Paint_White",   # 7 plates / sign face
]


def _ensure_car_materials():
    path = ue.MAT_ROOT + "/Instances/M_Car_Glass"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        parent = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/M_City_Foliage")
        ue.create_material_instance(
            "M_Car_Glass", parent, base_color=(0.012, 0.038, 0.065, 1.0),
            roughness=0.055, metallic=0.25,
            folder=ue.MAT_ROOT + "/Instances")
    mi = unreal.EditorAssetLibrary.load_asset(path)
    if mi:
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi, "Roughness", 0.24)
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi, "Metallic", 0.0)
        unreal.MaterialEditingLibrary.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_asset(path)


def _opts(mat):
    o = unreal.GeometryScriptPrimitiveOptions()
    o.set_editor_property("material_id", int(mat))
    return o


def _box(dm, x, y, z, sx, sy, sz, mat=0, pitch=0.0, yaw=0.0, roll=0.0):
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(pitch=pitch, yaw=yaw, roll=roll),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_box(
        dm, _opts(mat), xf, float(sx), float(sy), float(sz), 0, 0, 0,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)


def _cyl(dm, x, y, z, radius, height, mat=0, pitch=0.0, yaw=0.0, roll=0.0, sides=20):
    xf = unreal.Transform(location=unreal.Vector(x, y, z),
                          rotation=unreal.Rotator(pitch=pitch, yaw=yaw, roll=roll),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_cylinder(
        dm, _opts(mat), xf, float(radius), float(height), int(sides), 0, True,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)


def _side_poly(dm, points, width, mat=0, y=0.0):
    """Extrude a closed (x,z) polygon across the car's width.

    append_simple_extrude_polygon recentres the polygon on its own bounds, so
    pass it centred coordinates and put the profile centre back in the
    transform. Without this the cabin sinks into the body.
    """
    xs = [float(p[0]) for p in points]
    zs = [float(p[1]) for p in points]
    cx = (min(xs) + max(xs)) * 0.5
    cz = (min(zs) + max(zs)) * 0.5
    xf = unreal.Transform(location=unreal.Vector(cx, y, cz),
                          rotation=unreal.Rotator(pitch=0.0, yaw=0.0, roll=90.0),
                          scale=unreal.Vector(1, 1, 1))
    verts = [unreal.Vector2D(float(px) - cx, float(pz) - cz) for px, pz in points]
    unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
        dm, _opts(mat), xf, verts, float(width), 0, True,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)


def _side_panel(dm, points, y, mat=0, reverse=False):
    """A filled, zero-thickness side panel (the extruder leaves these open).

    The polygon triangulator also recentres its input, so keep the vertices
    centred and put their centre back on the transform.
    """
    pts = list(points)
    if reverse:
        pts = pts[::-1]
    xs = [float(p[0]) for p in pts]
    zs = [float(p[1]) for p in pts]
    cx = (min(xs) + max(xs)) * 0.5
    cz = (min(zs) + max(zs)) * 0.5
    verts = [unreal.Vector(float(px) - cx, 0.0, float(pz) - cz) for px, pz in pts]
    xf = unreal.Transform(location=unreal.Vector(cx, y, cz),
                          rotation=unreal.Rotator(pitch=0, yaw=0, roll=0),
                          scale=unreal.Vector(1, 1, 1))
    unreal.GeometryScript_Primitives.append_triangulated_polygon3d(
        dm, _opts(mat), xf, verts)


def _double_panel(dm, points, half_width, mat=0):
    """Put a panel on both sides, both windings, so one-sided paint shows."""
    for sy in (1, -1):
        y = sy * (half_width + 0.12)
        _side_panel(dm, points, y, mat, reverse=False)
        _side_panel(dm, points, sy * (half_width + 0.2), mat, reverse=True)


def _side_windows(dm, poly, y, mat=1):
    """Two stacked glass boxes approximate a trapezoid side window."""
    bottom = poly[:2]
    top = poly[2:]
    z0 = min(p[1] for p in poly)
    z1 = max(p[1] for p in poly)
    zm = (z0 + z1) * 0.5
    bx0 = min(p[0] for p in bottom)
    bx1 = max(p[0] for p in bottom)
    tx0 = min(p[0] for p in top)
    tx1 = max(p[0] for p in top)
    _box(dm, (bx0 + bx1) * 0.5, y, (z0 + zm) * 0.5,
         bx1 - bx0, 2.2, zm - z0, mat)
    _box(dm, (tx0 + tx1) * 0.5, y, (zm + z1) * 0.5,
         tx1 - tx0, 2.2, z1 - zm, mat)


def _sloped_panel(dm, a, b, width, thickness, mat=1):
    """A thin glass panel across the car, built from its (x,z) cross-section."""
    ax, az = a
    bx, bz = b
    vx, vz = bx - ax, bz - az
    length = math.hypot(vx, vz)
    if length < 1e-3:
        return
    nx, nz = vz / length * thickness, -vx / length * thickness
    pts = [(ax, az), (bx, bz), (bx + nx, bz + nz), (ax + nx, az + nz)]
    area = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1]
               for i in range(4))
    if area < 0:
        pts = pts[::-1]
    _side_poly(dm, pts, width, mat, 0)


def _arch(ax, cz, rx, rz, steps=12):
    return [(ax + rx * math.cos(math.pi - math.pi * i / steps),
             cz + rz * math.sin(math.pi - math.pi * i / steps))
            for i in range(steps + 1)]


def _arch_band(ax, cz, rx_out, rz_out, rx_in, rz_in, steps=12):
    outer = _arch(ax, cz, rx_out, rz_out, steps)
    inner = _arch(ax, cz, rx_in, rz_in, steps)[::-1]
    return outer + inner


def _wheels(dm, width, axle, radius, bottom):
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = sx * axle
            cy = sy * (width / 2 - 9)
            _cyl(dm, cx, cy, radius, radius, 25, 2, roll=90, sides=20)
            _cyl(dm, cx, sy * (width / 2 + 3), radius * 0.58, 2.2, 3, roll=90, sides=20)
            _cyl(dm, cx, sy * (width / 2 + 4.3), radius * 0.17, 1.2, 6, roll=90, sides=12)
            # dark arch surround, proud of the painted body side
            _double_panel(dm, _arch_band(sx * axle, bottom, radius + 19, radius + 25,
                                         radius + 11, radius + 18),
                          width / 2 + 0.5, 6)


def _lights(dm, length, width, head_z, tail_z, grille_z, bottom):
    half = length / 2
    for sy in (-1, 1):
        _box(dm, half + 1.5, sy * (width / 2 - 34), head_z, 4, 36, 12, 4)
        _box(dm, -half - 1.5, sy * (width / 2 - 32), tail_z, 4, 32, 12, 5)
    _box(dm, half + 1, 0, grille_z, 5, width - 74, 17, 6)
    _box(dm, half + 2.2, 0, grille_z + 7, 2, width - 84, 3, 3)
    _box(dm, half + 1, 0, bottom + 10, 10, width - 26, 12, 6)
    _box(dm, -half - 1, 0, bottom + 10, 10, width - 26, 12, 6)
    _box(dm, half + 2.6, 0, bottom + 17, 2, 30, 9, 7)
    _box(dm, -half - 2.6, 0, bottom + 17, 2, 30, 9, 7)
    # exhaust
    _cyl(dm, -half - 3.5, -width / 2 + 30, bottom + 5, 4.2, 10, 3, pitch=90, sides=12)


def _mirrors(dm, length, width, belt):
    for sy in (-1, 1):
        _box(dm, length / 2 - 138, sy * (width / 2 + 12), belt + 9, 12, 20, 9, 0)
        _box(dm, length / 2 - 138, sy * (width / 2 + 3), belt + 5, 5, 14, 4, 6)


def _side_details(dm, length, width, belt, bottom):
    half = length / 2
    for sy in (-1, 1):
        # chrome beltline, rocker, shut lines, handles
        _box(dm, -5, sy * (width / 2 + 0.6), belt - 1, length - 128, 2, 3, 3)
        _box(dm, 0, sy * (width / 2 - 1.5), bottom + 7, length - 150, 4, 10, 6)
        for x in (half - 195, half - 265, half - 355):
            _box(dm, x, sy * (width / 2 + 1.0), bottom + 37, 2, 1.4, 58, 6)
        for x in (half - 205, half - 330):
            _box(dm, x, sy * (width / 2 + 2.2), belt - 10, 24, 2.4, 4.5, 3)


def _sedan_profile():
    L, W, bottom, belt, axle, radius = 470.0, 182.0, 17.0, 92.0, 145.0, 34.0
    half, rx, rz = L / 2, 50.0, 59.0
    pts = [(-half, bottom), (-axle - rx, bottom)]
    pts += _arch(-axle, bottom, rx, rz)
    pts += [(axle - rx, bottom)]
    pts += _arch(axle, bottom, rx, rz)
    pts += [(half, bottom), (half, 30), (half - 3, 48), (half - 14, 66),
            (half - 38, 79), (half - 82, 85), (half - 120, 89), (half - 130, belt),
            (-half + 130, belt), (-half + 108, 87), (-half + 65, 83),
            (-half + 34, 75), (-half + 14, 68), (-half + 3, 52), (-half, 36)]
    return dict(L=L, W=W, bottom=bottom, belt=belt, axle=axle, radius=radius,
                lower=pts, body_w=W, green_w=158.0,
                green=[(-120, belt - 2), (108, belt - 2), (78, 128), (42, 146),
                       (-70, 146), (-94, 134), (-116, 102)],
                front_glass=[(-4, 94), (96, 94), (48, 141), (-6, 141)],
                rear_glass=[(-118, 94), (-12, 94), (-10, 141), (-88, 141)],
                shield=((108, 0, 93), (42, 0, 145)),
                rear=((-118, 0, 93), (-70, 0, 145)),
                head_z=66, tail_z=70, grille_z=44, roof=146)


def _suv_profile():
    L, W, bottom, belt, axle, radius = 492.0, 192.0, 22.0, 104.0, 150.0, 38.0
    half, rx, rz = L / 2, 56.0, 64.0
    pts = [(-half, bottom), (-axle - rx, bottom)]
    pts += _arch(-axle, bottom, rx, rz)
    pts += [(axle - rx, bottom)]
    pts += _arch(axle, bottom, rx, rz)
    pts += [(half, bottom), (half, 36), (half - 3, 54), (half - 14, 72),
            (half - 40, 86), (half - 86, 94), (half - 124, 100), (half - 132, belt),
            (-half + 132, belt), (-half + 110, 98), (-half + 70, 94),
            (-half + 38, 86), (-half + 15, 76), (-half + 3, 58), (-half, 42)]
    return dict(L=L, W=W, bottom=bottom, belt=belt, axle=axle, radius=radius,
                lower=pts, body_w=W, green_w=168.0,
                green=[(-150, belt - 2), (112, belt - 2), (84, 140), (58, 176),
                       (44, 182), (-92, 182), (-112, 166), (-138, 130), (-150, 108)],
                front_glass=[(-8, 108), (102, 108), (52, 176), (-10, 176)],
                rear_glass=[(-146, 108), (-16, 108), (-16, 176), (-96, 176)],
                shield=((112, 0, 105), (58, 0, 180)),
                rear=((-150, 0, 105), (-92, 0, 180)),
                head_z=78, tail_z=84, grille_z=54, roof=182)


def _van_profile():
    L, W, bottom, belt, axle, radius = 540.0, 200.0, 22.0, 108.0, 168.0, 36.0
    half, rx, rz = L / 2, 57.0, 66.0
    pts = [(-half, bottom), (-axle - rx, bottom)]
    pts += _arch(-axle, bottom, rx, rz)
    pts += [(axle - rx, bottom)]
    pts += _arch(axle, bottom, rx, rz)
    pts += [(half, bottom), (half, 42), (half - 2, 62), (half - 12, 84),
            (half - 34, 100), (half - 72, 110), (half - 120, 116), (half - 135, belt),
            (-half + 120, belt), (-half + 90, 106), (-half + 40, 98),
            (-half + 12, 82), (-half + 2, 55), (-half, 38)]
    return dict(L=L, W=W, bottom=bottom, belt=belt, axle=axle, radius=radius,
                lower=pts, body_w=W, green_w=190.0,
                green=[(-250, belt - 2), (160, belt - 2), (145, 160), (105, 204),
                       (98, 210), (-242, 210), (-252, 180), (-252, 128)],
                front_glass=[(8, 132), (120, 132), (108, 186), (12, 186)],
                rear_glass=None,
                shield=((160, 0, 110), (105, 0, 205)),
                rear=None,
                head_z=82, tail_z=92, grille_z=58, roof=210)


def make_car(name, kind, paint, taxi=False):
    p = {"sedan": _sedan_profile, "suv": _suv_profile, "van": _van_profile}[kind]()
    dm = ue.new_dynamic_mesh()

    # painted lower body and greenhouse, both closed extruded solids
    _side_poly(dm, p["lower"], p["body_w"], 0, 0)
    _side_poly(dm, p["green"][::-1], p["green_w"], 0, 0)
    # the extruder leaves the silhouette caps open; close them explicitly
    _double_panel(dm, p["lower"], p["body_w"] / 2, 0)
    _double_panel(dm, p["green"], p["green_w"] / 2, 0)
    # dark floor pan seen through the wheel openings
    _box(dm, 0, 0, p["bottom"] + 12, p["L"] - 30, p["W"] - 30, 18, 6)

    # side glass sits just proud of the greenhouse caps
    for sy in (1, -1):
        y = sy * (p["green_w"] / 2 + 1.0)
        _side_windows(dm, p["front_glass"], y, 1)
        if p["rear_glass"]:
            _side_windows(dm, p["rear_glass"], y, 1)
    if kind == "van":
        # rear door glass
        _box(dm, -p["L"] / 2 + 2, 0, 178, 3, 130, 32, 1)

    _sloped_panel(dm, (p["shield"][0][0], p["shield"][0][2]),
                  (p["shield"][1][0], p["shield"][1][2]), p["green_w"] - 12, 3.2)
    if p["rear"]:
        _sloped_panel(dm, (p["rear"][0][0], p["rear"][0][2]),
                      (p["rear"][1][0], p["rear"][1][2]), p["green_w"] - 14, 3.2)

    _wheels(dm, p["W"], p["axle"], p["radius"], p["bottom"])
    _lights(dm, p["L"], p["W"], p["head_z"], p["tail_z"], p["grille_z"], p["bottom"])
    _mirrors(dm, p["L"], p["W"], p["belt"])
    _side_details(dm, p["L"], p["W"], p["belt"], p["bottom"])

    if kind == "suv":
        for sy in (-1, 1):
            _box(dm, -20, sy * (p["green_w"] / 2 - 6), p["roof"] + 2,
                 p["L"] - 240, 4, 4, 6)
    if kind == "van":
        _box(dm, 10, 0, p["roof"] + 3, 42, 42, 6, 6)  # roof vent
    if taxi:
        _box(dm, -12, 0, p["roof"] + 8, 52, 24, 14, 0)
        _box(dm, 15, 0, p["roof"] + 8, 3, 18, 8, 4)

    mats = [M(n) for n in VEHICLE_MATS]
    if paint:
        mats[0] = paint if not isinstance(paint, str) else M(paint)
    finish(name, dm, mats, folder=VEHICLES)


def make_vehicles():
    _ensure_car_materials()
    make_car("SM_Car_Sedan", "sedan", "M_Paint_Silver")
    make_car("SM_Car_SUV", "suv", "M_Paint_Black")
    make_car("SM_Car_Taxi", "sedan", "M_Paint_Taxi", taxi=True)
    make_car("SM_Car_Van", "van", "M_Paint_White")
    make_car("SM_Car_Red", "sedan", "M_Paint_Red")
    make_car("SM_Car_Blue", "sedan", "M_Paint_Blue")
    return "vehicles built"


def build_all():
    a = make_windows()
    b = make_street()
    c = make_nature()
    d = make_road()
    e = make_vehicles()
    return " | ".join([a, b, c, d, e])


