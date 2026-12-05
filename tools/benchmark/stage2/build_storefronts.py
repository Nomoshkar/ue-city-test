"""Add a generated retail/storefront layer to every Stage 2 street-wall unit (v2).

The City Sample NYA kits have blank service-style ground floors.  This script
adds a thin, instanced storefront band (reflective glass, mullion grid, doors,
plinth, lintel, awnings, blade signs, wall lamps and upper-floor details)
3-40 cm proud of each facade.  Everything is HISM-instanced.

v2 corrections after street-level review:
  * reflective M_Glass_Storefront instead of flat office glass
  * plinth/lintel/transom mullions break up the 3.3 m glazing
  * awnings lowered from the blank wall band to the shopfront head
  * glass tint / lit-bay variation through four shop material instances
  * doors get frames, kick plates, handles and a glazed transom
"""
import json
import os
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2")

import stage2_layout as L
import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
BP_GROUP = "/Game/City/Blueprints/BP_CityInstanceGroup"
PLAN_PATH = os.path.join(L.STAGE2_ROOT, "stage2_plan.json")
FOLDER = "City/Stage2/Storefronts"
DEKO = "/Game/Deko_MatrixDemo/City/Meshes/"
MI_DIR = "/Game/City/Stage2/Materials"

FRAME_Z0, FRAME_Z1 = 15.0, 45.0          # plinth
KICK_Z1 = 120.0                          # dark kick panel under glazing
GLASS_Z0, GLASS_Z1 = 45.0, 355.0         # shop opening
LINTEL_Z0, LINTEL_Z1 = 355.0, 395.0      # head band
FASCIA_Z0, FASCIA_Z1 = 395.0, 445.0      # sign fascia
AWNING_Z = 350.0                          # mounting height (geometry rises)
LAMP_Z = 320.0
SIGN_Z = 430.0
AC_Z = 790.0
HOSE_Z = 105.0


def log(*a):
    print("[ST2F]", *a, flush=True)


def mi(name, base_color, roughness, metallic, emissive=None, strength=0.0):
    path = MI_DIR + "/" + name
    parent = EAL.load_asset("/Game/City/Materials/M_City_Surface")
    if EAL.does_asset_exist(path):
        asset = EAL.load_asset(path)
    else:
        factory = unreal.MaterialInstanceConstantFactoryNew()
        asset = AT.create_asset(name, MI_DIR, unreal.MaterialInstanceConstant, factory)
    asset.set_editor_property("parent", parent)
    MEL.set_material_instance_vector_parameter_value(asset, "BaseColor",
                                                     unreal.LinearColor(*base_color))
    MEL.set_material_instance_scalar_parameter_value(asset, "Roughness", roughness)
    MEL.set_material_instance_scalar_parameter_value(asset, "Metallic", metallic)
    if emissive:
        MEL.set_material_instance_vector_parameter_value(asset, "EmissiveColor",
                                                         unreal.LinearColor(*emissive))
        MEL.set_material_instance_scalar_parameter_value(asset, "EmissiveStrength", strength)
    MEL.update_material_instance(asset)
    EAL.save_loaded_asset(asset)
    return asset


def shop_materials():
    return {
        "glass": mi("M_ShopGlass_Dark", (0.005, 0.012, 0.022, 1.0), 0.10, 0.0),
        "blue": mi("M_ShopGlass_Blue", (0.010, 0.026, 0.045, 1.0), 0.06, 0.08),
        "green": mi("M_ShopGlass_Green", (0.007, 0.028, 0.024, 1.0), 0.08, 0.05),
        "bronze": mi("M_ShopGlass_Bronze", (0.038, 0.022, 0.012, 1.0), 0.08, 0.15),
        "lit_warm": mi("M_ShopLit_Warm", (0.90, 0.78, 0.58, 1.0), 0.45, 0.0,
                       (1.0, 0.70, 0.40, 1.0), 1.0),
        "lit_cool": mi("M_ShopLit_Cool", (0.78, 0.84, 0.90, 1.0), 0.45, 0.0,
                       (0.70, 0.82, 1.0, 1.0), 0.8),
        "frame": mi("M_ShopFrame_Dark", (0.030, 0.029, 0.028, 1.0), 0.45, 0.1),
        "stone": mi("M_ShopStone_Base", (0.075, 0.062, 0.052, 1.0), 0.55, 0.0),
        "metal": EAL.load_asset("/Game/City/Materials/Instances/M_Metal_Black"),
    }


GROUPS = {}


def remove_prefix(prefix):
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:
            continue
        if label.startswith(prefix):
            EAS.destroy_actor(a)
            n += 1
    return n


def group(label, mesh_path, material=None, shadows=True, collision=False):
    if label in GROUPS:
        return GROUPS[label]
    remove_prefix(label)
    bp = EAL.load_asset(BP_GROUP)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path(FOLDER)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    mesh = EAL.load_asset(mesh_path)
    if not mesh:
        raise RuntimeError("missing mesh " + mesh_path)
    hism.set_static_mesh(mesh)
    if material is not None:
        hism.set_material(0, material)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION if not collision
                               else unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    try:
        hism.set_editor_property("cast_shadow", bool(shadows))
    except Exception:
        pass
    try:
        hism.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    GROUPS[label] = hism
    return hism


def add(hism, x, y, z, yaw=0.0, scale=(1, 1, 1)):
    hism.add_instance(unreal.Transform(location=unreal.Vector(x, y, z),
                                       rotation=unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0),
                                       scale=unreal.Vector(*scale)), world_space=False)


def front_geometry(b):
    yaw = b["yaw"]
    if yaw in (0.0, 180.0):
        return "x", b["aabb_min"][0], b["aabb_max"][0], b["front"], L.PROUD_SIGN[yaw]
    return "y", b["aabb_min"][1], b["aabb_max"][1], b["front"], L.PROUD_SIGN[yaw]


def place_box(hism, axis, along, front, out, z, width, depth, height, yaw):
    """Box centred at (along, out) on the facade; depth is facade-normal."""
    if axis == "x":
        add(hism, along, front + out, z, yaw, (width / 100.0, depth / 100.0, height / 100.0))
    else:
        add(hism, front + out, along, z, yaw, (width / 100.0, depth / 100.0, height / 100.0))


def add_sign(hism, axis, along, front, sign, z, yaw, scale):
    out = sign * 15.0
    if axis == "x":
        add(hism, along, front + out, z, yaw, (scale, 1.0, scale))
    else:
        add(hism, front + out, along, z, yaw, (scale, 1.0, scale))


def build(plan):
    mats = shop_materials()
    glass_g = group("ST2_Store_Glass", "/Engine/BasicShapes/Cube", mats["glass"])
    blue_g = group("ST2_Store_GlassBlue", "/Engine/BasicShapes/Cube", mats["blue"])
    green_g = group("ST2_Store_GlassGreen", "/Engine/BasicShapes/Cube", mats["green"])
    bronze_g = group("ST2_Store_GlassBronze", "/Engine/BasicShapes/Cube", mats["bronze"])
    lit_w_g = group("ST2_Store_LitWarm", "/Engine/BasicShapes/Cube", mats["lit_warm"])
    lit_c_g = group("ST2_Store_LitCool", "/Engine/BasicShapes/Cube", mats["lit_cool"])
    frame_g = group("ST2_Store_Frame", "/Engine/BasicShapes/Cube", mats["frame"])
    stone_g = group("ST2_Store_Stone", "/Engine/BasicShapes/Cube", mats["stone"])
    metal_g = group("ST2_Store_Metal", "/Engine/BasicShapes/Cube", mats["metal"])

    awnings = {}
    for key in ("A01", "B01", "C01", "D01"):
        awnings[key] = group("ST2_Awning_" + key, DEKO + "SM_BLDG_Prop_BA_Awning_" + key + "_N1")
    sign_a = group("ST2_Sign_Wall_A", DEKO + "SM_BLDG_Prop_BA_Sign_A01_N1")
    sign_b = group("ST2_Sign_Wall_B", DEKO + "SM_BLDG_Prop_BA_Sign_B01_N1")
    sign_c = group("ST2_Sign_Wall_C", DEKO + "SM_BLDG_Prop_BA_Sign_C01_N1")
    sign_d = group("ST2_Sign_Wall_D", DEKO + "SM_BLDG_Prop_BA_Sign_D01_N1")
    lamps = group("ST2_Lamp_Wall", DEKO + "SM_BLDG_Prop_Lamp_Wall_A01_N1")
    acs = group("ST2_AC_Window", DEKO + "SM_BLDG_Prop_AC_Window_A01_N1")
    hoses = group("ST2_Firehose", DEKO + "SM_BLDG_Prop_FirehoseConn_Outlet_A01_N1")

    bays = 0
    doors = 0
    awn = 0
    for bi, b in enumerate(plan["buildings"]):
        axis, lo, hi, front, sign = front_geometry(b)
        length = hi - lo
        usable = length - 180.0
        count = max(1, int(usable / 270.0))
        bay_w = usable / count
        start = lo + 90.0

        mid = (lo + hi) / 2.0
        # continuous plinth, lintel, sign fascia and a narrow cornice
        place_box(stone_g, axis, mid, front, sign * 7.0,
                  (FRAME_Z0 + FRAME_Z1) / 2.0, length - 30.0, 12.0,
                  FRAME_Z1 - FRAME_Z0, b["yaw"])
        place_box(stone_g, axis, mid, front, sign * 8.0,
                  (LINTEL_Z0 + LINTEL_Z1) / 2.0, length - 30.0, 14.0,
                  LINTEL_Z1 - LINTEL_Z0, b["yaw"])
        place_box(stone_g, axis, mid, front, sign * 6.0,
                  (FASCIA_Z0 + FASCIA_Z1) / 2.0, length - 34.0, 8.0,
                  FASCIA_Z1 - FASCIA_Z0, b["yaw"])
        place_box(metal_g, axis, mid, front, sign * 9.0,
                  FASCIA_Z1 + 6.0, length - 34.0, 5.0, 12.0, b["yaw"])

        for i in range(count):
            center = start + bay_w * (i + 0.5)
            left = start + bay_w * i
            glass_w = bay_w - 40.0
            is_door = (i + bi) % 5 == 2
            has_awning = (not is_door) and (i % 3 == 1)
            variant = (bi * 7 + i * 5) % 13

            if is_door:
                doors += 1
                # dark recessed door with stone surround
                place_box(frame_g, axis, center, front, sign * 7.0, 200.0,
                          glass_w + 18.0, 6.0, 310.0, b["yaw"])
                place_box(metal_g, axis, center, front, sign * 10.0, 195.0,
                          145.0, 7.0, 300.0, b["yaw"])
                place_box(glass_g, axis, center, front, sign * 11.5, 292.0,
                          112.0, 4.0, 86.0, b["yaw"])
                place_box(metal_g, axis, center, front, sign * 11.5, 70.0,
                          145.0, 6.0, 50.0, b["yaw"])
                place_box(metal_g, axis, center + 52.0, front, sign * 13.0, 185.0,
                          6.0, 6.0, 80.0, b["yaw"])
            else:
                if variant == 3 or variant == 10:
                    g = lit_w_g if (bi + i) % 2 == 0 else lit_c_g
                elif variant in (1, 8):
                    g = bronze_g
                elif variant in (5, 11):
                    g = green_g
                elif variant == 6:
                    g = blue_g
                else:
                    g = glass_g
                # dark kick panel under the shop glazing
                place_box(stone_g, axis, center, front, sign * 10.0,
                          (KICK_Z1 + 45.0) / 2.0, glass_w, 8.0,
                          KICK_Z1 - 45.0, b["yaw"])
                place_box(g, axis, center, front, sign * 8.0,
                          (KICK_Z1 + GLASS_Z1) / 2.0, glass_w, 4.0,
                          GLASS_Z1 - KICK_Z1, b["yaw"])
                bays += 1

            # vertical mullions at both bay edges; deep enough to cast a shadow line
            for edge in (left, left + bay_w):
                place_box(frame_g, axis, edge, front, sign * 10.0, 205.0,
                          26.0, 15.0, 330.0, b["yaw"])
            # transom + centre mullion on wide bays
            place_box(frame_g, axis, center, front, sign * 11.0, 305.0,
                      glass_w, 18.0, 20.0, b["yaw"])
            if bay_w > 300.0 and not is_door:
                place_box(frame_g, axis, center, front, sign * 11.0,
                          (KICK_Z1 + GLASS_Z1) / 2.0,
                          16.0, 15.0, GLASS_Z1 - KICK_Z1, b["yaw"])

            # awnings above selected non-door bays
            if has_awning:
                awn += 1
                key = ("A01", "B01", "C01", "D01")[(bi + i // 3) % 4]
                if axis == "x":
                    add(awnings[key], center, front + sign * 7.0, AWNING_Z, b["yaw"])
                else:
                    add(awnings[key], front + sign * 7.0, center, AWNING_Z, b["yaw"])

            # blade signage above the shopfront head, skipping awnings
            if not is_door and not has_awning and i % 4 == 3:
                add_sign(sign_a, axis, center, front, sign, SIGN_Z, b["yaw"], 1.2)
            if not is_door and (i + bi) % 9 == 4:
                add_sign(sign_b, axis, center, front, sign, SIGN_Z - 2.0, b["yaw"], 0.6)
            if (i + bi) % 13 == 6:
                add_sign(sign_c, axis, center, front, sign, SIGN_Z - 6.0, b["yaw"], 1.0)
            if (i + bi) % 11 == 8:
                add_sign(sign_d, axis, center, front, sign, SIGN_Z + 4.0, b["yaw"], 1.1)

            # wall lamp under the awning / between bays
            if i % 4 == 2:
                out = sign * 5.0
                if axis == "x":
                    add(lamps, left + 14.0, front + out, LAMP_Z, b["yaw"])
                else:
                    add(lamps, front + out, left + 14.0, LAMP_Z, b["yaw"])
            # upper floor dressing
            if i % 5 == 0:
                out = sign * 12.0
                if axis == "x":
                    add(acs, center, front + out, AC_Z, b["yaw"])
                else:
                    add(acs, front + out, center, AC_Z, b["yaw"])
            if is_door and (i + bi) % 3 == 0:
                out = sign * 8.0
                if axis == "x":
                    add(hoses, left + 30.0, front + out, HOSE_Z, b["yaw"])
                else:
                    add(hoses, front + out, left + 30.0, HOSE_Z, b["yaw"])

    log("glass bays", bays, "doors", doors, "awnings", awn, "groups", len(GROUPS))


def run():
    for prefix in ("ST2_Store_", "ST2_Awning_", "ST2_Sign_", "ST2_Lamp_",
                   "ST2_AC_", "ST2_Firehose"):
        remove_prefix(prefix)
    GROUPS.clear()
    plan = json.load(open(PLAN_PATH, encoding="utf-8"))
    build(plan)
    ue.save_level()
    for label, hism in GROUPS.items():
        log("GROUP", label, hism.get_instance_count())
    log("SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())
