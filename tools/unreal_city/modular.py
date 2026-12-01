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
    cyl(dm, 55, 0, 810, 8, 120, 0, rot=(0, 90, 0))
    cyl(dm, 145, 0, 840, 8, 80, 0, rot=(0, 78, 0))
    cyl(dm, 230, 0, 860, 8, 100, 0, rot=(0, 68, 0))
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
        cyl(dm, 22, 585, z, 12, 6, mat, rot=(0, 0, 90))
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
    cyl(dm, 0, 0, 38, 7, 34, 0, rot=(0, 90, 0))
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
    cyl(dm, 0, -46, 55, 28, 6, 1, rot=(90, 0, 0))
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
    box(dm, 110, 0, 2.0, 60, 18, 1, 0, rot=(0, 35, 0))
    box(dm, 110, 0, 2.0, 60, 18, 1, 0, rot=(0, -35, 0))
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
def make_car(name, length, width, height, cabin_h, cab_x, cab_len, paint, suv=False, taxi=False, van=False):
    dm = ue.new_dynamic_mesh()
    # main body
    box(dm, 0, 0, 42, length, width, 52, 0)
    # lower sides
    box(dm, 0, 0, 28, length - 20, width + 4, 26, 0)
    # cabin
    cab_z = 74 + cabin_h * 0.5
    box(dm, cab_x, 0, cab_z, cab_len, width - 16, cabin_h, 0)
    # windows on both sides and front/back
    box(dm, cab_x, (width - 14) / 2, cab_z + 4, cab_len - 20, 3, cabin_h - 20, 1)
    box(dm, cab_x, -(width - 14) / 2, cab_z + 4, cab_len - 20, 3, cabin_h - 20, 1)
    box(dm, cab_x + cab_len / 2 - 2, 0, cab_z + 4, 3, width - 24, cabin_h - 22, 1)
    box(dm, cab_x - cab_len / 2 + 2, 0, cab_z + 4, 3, width - 24, cabin_h - 22, 1)
    # hood/trunk slope hints
    if not van:
        box(dm, length * 0.37, 0, 66, length * 0.22, width - 10, 12, 0, rot=(0, -8, 0))
        box(dm, -length * 0.38, 0, 66, length * 0.2, width - 10, 12, 0, rot=(0, 8, 0))
    # wheels
    wheel_r = 34 if not suv else 38
    for x in (-length * 0.31, length * 0.31):
        for y in (-width / 2 + 10, width / 2 - 10):
            cyl(dm, x, y, wheel_r, wheel_r, 22, 2, rot=(90, 0, 0))
            cyl(dm, x, y, wheel_r, wheel_r * 0.55, 24, 3, rot=(90, 0, 0))
    # lights
    for y in (-width / 2 + 20, width / 2 - 20):
        box(dm, length / 2 + 2, y, 55, 6, 18, 10, 4)
        box(dm, -length / 2 - 2, y, 55, 6, 18, 10, 5)
    # grille / bumpers
    box(dm, length / 2 + 3, 0, 38, 5, width - 26, 18, 3)
    box(dm, -length / 2 - 3, 0, 38, 5, width - 26, 18, 3)
    if taxi:
        box(dm, cab_x, 0, cab_z + cabin_h / 2 + 16, 50, 22, 14, 0)
    finish(name, dm, [paint, M("M_Glass_Office"), M("M_Tire"), M("M_Chrome"),
                      M("M_Headlight"), M("M_Taillight")], folder=VEHICLES)


def make_vehicles():
    make_car("SM_Car_Sedan", 460, 185, 60, 52, -10, 210, M("M_Paint_Silver"))
    make_car("SM_Car_SUV", 490, 200, 66, 70, -10, 240, M("M_Paint_Black"), suv=True)
    make_car("SM_Car_Taxi", 460, 185, 60, 52, -10, 210, M("M_Paint_Taxi"), taxi=True)
    make_car("SM_Car_Van", 540, 205, 70, 95, -20, 300, M("M_Paint_White"), van=True)
    make_car("SM_Car_Red", 450, 185, 60, 50, -10, 205, M("M_Paint_Red"))
    make_car("SM_Car_Blue", 450, 185, 60, 50, -10, 205, M("M_Paint_Blue"))
    return "vehicles built"


def build_all():
    a = make_windows()
    b = make_street()
    c = make_nature()
    d = make_road()
    e = make_vehicles()
    return " | ".join([a, b, c, d, e])


