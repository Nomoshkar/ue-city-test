"""Procedural Unreal-native downtown buildings and district data."""
import math
import random
import importlib
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.modular as mod
importlib.reload(ue)
importlib.reload(mod)

MAT_INST = ue.MAT_ROOT + "/Instances"
BUILDING_MESHES = ue.MESH_ROOT + "/Buildings"

# World units: centimetres.  Streets: Market y=0 (18m wide), avenues x=-8500,0,8500 (16m wide).
# Sidewalk top: z=15cm.  Building bases sit at z=15cm.
PODIUM_Z = 15.0

# name, cx, cy, w, d, rotation_yaw, style, floors, ground_h, floor_h, front_sides,
# storefronts, balconies, fire_escapes, roof, accent
SPECS = [
    dict(name="B01_CityNationalBank", cx=-6300, cy=2450, w=2000, d=1900, rot=0,
         style="bank", floors=5, ground_h=560, floor_h=390, front=["S", "E"],
         storefronts=False, balconies=False, fire=False, roof="hvac", crown=True,
         sign="CITY NATIONAL BANK", sign_color=(1.0, 0.82, 0.55)),
    dict(name="B02_MercerBuilding", cx=-4500, cy=2250, w=1400, d=1500, rot=0,
         style="brick", floors=4, ground_h=480, floor_h=360, front=["S"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=False,
         sign="MERCER & CO.", sign_color=(0.95, 0.55, 0.35)),
    dict(name="B03_ApexTower", cx=-2500, cy=2500, w=2400, d=2000, rot=0,
         style="office", floors=12, ground_h=520, floor_h=370, front=["S", "E"],
         storefronts=True, balconies=False, fire=False, roof="antenna", crown=True,
         sign="APEX", sign_color=(0.6, 0.85, 1.0)),
    dict(name="B04_ElmCourt", cx=-5950, cy=5250, w=2500, d=3000, rot=0,
         style="apartment", floors=7, ground_h=450, floor_h=335, front=["W", "N"],
         storefronts=True, balconies=True, fire=True, roof="water", crown=False,
         sign="ELM COURT", sign_color=(1.0, 0.62, 0.38)),
    dict(name="B05_CommerceHouse", cx=-2900, cy=5300, w=3200, d=2900, rot=0,
         style="stone", floors=8, ground_h=480, floor_h=360, front=["E", "W"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=True,
         sign="COMMERCE HOUSE", sign_color=(0.9, 0.9, 0.8)),

    dict(name="B06_GrandHotel", cx=2550, cy=2550, w=2100, d=2100, rot=0,
         style="hotel", floors=10, ground_h=560, floor_h=380, front=["S", "W"],
         storefronts=True, balconies=False, fire=False, roof="water", crown=True,
         sign="THE GRAND HOTEL", sign_color=(1.0, 0.78, 0.45)),
    dict(name="B07_MarketBooks", cx=4700, cy=2300, w=1800, d=1600, rot=0,
         style="brick", floors=3, ground_h=480, floor_h=360, front=["S"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=False,
         sign="MARKET ST. BOOKS", sign_color=(0.9, 0.55, 0.3)),
    dict(name="B08_Eastgate", cx=6550, cy=2600, w=1500, d=2200, rot=0,
         style="office", floors=9, ground_h=500, floor_h=360, front=["S", "E"],
         storefronts=True, balconies=False, fire=False, roof="antenna", crown=True,
         sign="EASTGATE", sign_color=(0.55, 0.9, 1.0)),
    dict(name="B09_QuinnLofts", cx=2550, cy=5350, w=2100, d=2900, rot=0,
         style="apartment", floors=7, ground_h=450, floor_h=340, front=["W", "N"],
         storefronts=True, balconies=True, fire=True, roof="water", crown=False,
         sign="QUINN LOFTS", sign_color=(1.0, 0.7, 0.45)),
    dict(name="B10_UnionModern", cx=5600, cy=5350, w=3400, d=2900, rot=0,
         style="modern", floors=6, ground_h=520, floor_h=350, front=["S", "E"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=False,
         sign="UNION", sign_color=(0.55, 0.95, 0.8)),

    dict(name="B11_HalsteadStore", cx=-5600, cy=-4150, w=3400, d=5300, rot=0,
         style="deco", floors=5, ground_h=550, floor_h=420, front=["N", "W"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=True,
         sign="HALSTEAD & SONS", sign_color=(1.0, 0.7, 0.35)),
    dict(name="B12_Warehouse", cx=-3050, cy=-2900, w=1300, d=2800, rot=0,
         style="brick", floors=4, ground_h=470, floor_h=360, front=["N"],
         storefronts=True, balconies=False, fire=True, roof="water", crown=False,
         sign="FULTON WORKS", sign_color=(0.9, 0.5, 0.3)),
    dict(name="B13_CentralTrust", cx=-2550, cy=-5700, w=2300, d=2200, rot=0,
         style="stone", floors=8, ground_h=480, floor_h=350, front=["N", "E"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=True,
         sign="CENTRAL TRUST", sign_color=(0.9, 0.88, 0.72)),
    dict(name="B14_CornerCafe", cx=-1800, cy=-2900, w=800, d=2800, rot=0,
         style="brick", floors=2, ground_h=460, floor_h=380, front=["N", "E"],
         storefronts=True, balconies=False, fire=False, roof="hvac", crown=False,
         sign="CAFE ROMA", sign_color=(0.95, 0.5, 0.28)),

    dict(name="B15_Pavilion", cx=3100, cy=-4600, w=1200, d=1200, rot=0,
         style="pavilion", floors=1, ground_h=420, floor_h=350, front=["S", "N"],
         storefronts=False, balconies=False, fire=False, roof="none", crown=False,
         sign="", sign_color=(1, 1, 1)),

    # Context block beyond the playable district
    dict(name="B16_EastTower", cx=10250, cy=3300, w=2500, d=3000, rot=0,
         style="glass_context", floors=18, ground_h=500, floor_h=360, front=[],
         storefronts=False, balconies=False, fire=False, roof="antenna", crown=True,
         sign="", sign_color=(1, 1, 1)),
    dict(name="B17_WestMidrise", cx=-10200, cy=-3600, w=2400, d=3400, rot=0,
         style="stone", floors=9, ground_h=480, floor_h=350, front=[],
         storefronts=False, balconies=False, fire=False, roof="hvac", crown=False,
         sign="", sign_color=(1, 1, 1)),
    dict(name="B18_ContextBrick", cx=10200, cy=6500, w=2400, d=2800, rot=0,
         style="brick", floors=6, ground_h=460, floor_h=350, front=[],
         storefronts=False, balconies=False, fire=False, roof="water", crown=False,
         sign="", sign_color=(1, 1, 1)),
]


def mat(name):
    return unreal.EditorAssetLibrary.load_asset(MAT_INST + "/" + name)


def style_materials(style):
    """Returns [primary, base, trim, roof, glass, metal, accent]."""
    if style in ("bank", "deco", "hotel"):
        return [mat("M_Limestone_Cream"), mat("M_Trim_DarkStone"), mat("M_Trim_LightStone"),
                mat("M_Roof_Dark"), mat("M_Glass_Office"), mat("M_Metal_Bronze"),
                mat("M_Copper_Patina")]
    if style in ("office", "glass_context"):
        return [mat("M_Metal_Dark"), mat("M_Trim_DarkStone"), mat("M_Metal_Black"),
                mat("M_Roof_Dark"), mat("M_Glass_Office"), mat("M_Metal_Black"),
                mat("M_Copper_Patina")]
    if style == "stone":
        return [mat("M_Limestone_Gray"), mat("M_Trim_DarkStone"), mat("M_Trim_LightStone"),
                mat("M_Roof_Dark"), mat("M_Glass_Office"), mat("M_Metal_Black"),
                mat("M_Copper_Patina")]
    if style == "apartment":
        return [mat("M_Brick_Brown"), mat("M_Trim_DarkStone"), mat("M_Trim_LightStone"),
                mat("M_Roof_Dark"), mat("M_Glass_Office"), mat("M_Metal_Black"),
                mat("M_Terracotta")]
    if style == "modern":
        return [mat("M_Concrete_White"), mat("M_Trim_DarkStone"), mat("M_Metal_Dark"),
                mat("M_Roof_Gravel"), mat("M_Glass_Green"), mat("M_Metal_Black"),
                mat("M_Painted_Navy")]
    if style == "pavilion":
        return [mat("M_Trim_LightStone"), mat("M_Trim_DarkStone"), mat("M_Wood_Bench"),
                mat("M_Roof_Dark"), mat("M_Glass_Clear"), mat("M_Metal_Black"),
                mat("M_Copper_Patina")]
    # brick
    return [mat("M_Brick_Red"), mat("M_Trim_DarkStone"), mat("M_Trim_LightStone"),
            mat("M_Roof_Dark"), mat("M_Glass_Office"), mat("M_Metal_Black"),
            mat("M_Painted_Green")]


def add_ring(dm, z, height, w, d, thickness, mat_id, proj=0.0):
    # front / back
    mod.box(dm, 0, -(d / 2 + proj / 2), z, w + 2 * proj, thickness + proj, height, mat_id)
    mod.box(dm, 0, (d / 2 + proj / 2), z, w + 2 * proj, thickness + proj, height, mat_id)
    # left / right
    mod.box(dm, -(w / 2 + proj / 2), 0, z, thickness + proj, d, height, mat_id)
    mod.box(dm, (w / 2 + proj / 2), 0, z, thickness + proj, d, height, mat_id)


def build_shell(spec):
    name = spec["name"]
    w = spec["w"]
    d = spec["d"]
    floors = spec["floors"]
    gh = spec["ground_h"]
    fh = spec["floor_h"]
    style = spec["style"]
    H = gh + max(0, floors - 1) * fh
    dm = ue.new_dynamic_mesh()

    # mass
    mod.box(dm, 0, 0, H / 2, w, d, H, 0)
    # rusticated base
    mod.box(dm, 0, 0, 60, w + 26, d + 26, 120, 1)
    # ground-floor dark metal recess band on the public sides
    if spec.get("storefronts"):
        for side in spec.get("front", []):
            if side == "S":
                mod.box(dm, 0, -(d / 2 + 5), gh * 0.55, w - 100, 10, gh - 100, 5)
            elif side == "N":
                mod.box(dm, 0, (d / 2 + 5), gh * 0.55, w - 100, 10, gh - 100, 5)
            elif side == "E":
                mod.box(dm, (w / 2 + 5), 0, gh * 0.55, 10, d - 100, gh - 100, 5)
            elif side == "W":
                mod.box(dm, -(w / 2 + 5), 0, gh * 0.55, 10, d - 100, gh - 100, 5)

    # floor bands
    for f in range(1, max(1, floors)):
        z = gh + (f - 1) * fh
        if f == 1:
            continue
        add_ring(dm, z, 22, w, d, 20, 2, 6)
    # sign band above the ground floor
    if spec.get("sign"):
        add_ring(dm, gh - 55, 78, w, d, 18, 6, 10)
    # top cornice
    add_ring(dm, H - 45, 90, w, d, 34, 2, 42)
    # dentils (only for masonry styles)
    if style in ("bank", "deco", "hotel", "stone", "brick", "apartment"):
        bx = int(w / 70)
        by = int(d / 70)
        for i in range(max(4, bx)):
            x = -w / 2 + 35 + i * (w - 70) / max(1, bx - 1)
            mod.box(dm, x, -(d / 2 + 26), H - 112, 18, 25, 24, 2)
            mod.box(dm, x, (d / 2 + 26), H - 112, 18, 25, 24, 2)
        for i in range(max(4, by)):
            y = -d / 2 + 35 + i * (d - 70) / max(1, by - 1)
            mod.box(dm, -(w / 2 + 26), y, H - 112, 25, 18, 24, 2)
            mod.box(dm, (w / 2 + 26), y, H - 112, 25, 18, 24, 2)
    # parapet
    add_ring(dm, H + 45, 90, w, d, 28, 2, 4)
    # roof slab
    mod.box(dm, 0, 0, H + 4, w - 50, d - 50, 8, 3)
    # roof access bulkhead
    if style != "pavilion":
        mod.box(dm, w * 0.22, -d * 0.18, H + 120, 320, 260, 240, 0)
        mod.box(dm, w * 0.22, -d * 0.18 - 134, H + 60, 90, 6, 210, 5)
        mod.box(dm, w * 0.22, -d * 0.18, H + 246, 350, 300, 12, 2)
    # pilasters on public sides
    if style in ("bank", "deco", "stone", "brick", "apartment", "hotel") and floors > 1:
        bay = 360 if style in ("office",) else 420
        for side in spec.get("front", []):
            if side in ("S", "N"):
                n = max(2, int((w - 160) / bay))
                for i in range(n + 1):
                    x = -w / 2 + 80 + i * (w - 160) / max(1, n)
                    y = -(d / 2 + 8) if side == "S" else (d / 2 + 8)
                    mod.box(dm, x, y, (H + gh) / 2, 34, 16, H - gh, 2)
            else:
                n = max(2, int((d - 160) / bay))
                for i in range(n + 1):
                    y = -d / 2 + 80 + i * (d - 160) / max(1, n)
                    x = -(w / 2 + 8) if side == "W" else (w / 2 + 8)
                    mod.box(dm, x, y, (H + gh) / 2, 16, 34, H - gh, 2)
    # corner quoins for classical styles
    if style in ("bank", "deco", "hotel"):
        z = 100
        while z < H - 300:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    mod.box(dm, sx * (w / 2 - 20), sy * (d / 2 - 20), z, 52, 52, 85, 2)
            z += 170
    # glass curtain wall for office / glass_context
    if style in ("office", "glass_context"):
        bay = 280
        for side in ("S", "N", "E", "W"):
            if side in ("S", "N"):
                n = max(2, int(w / bay))
                for f in range(1, max(1, floors)):
                    z = gh + (f - 0.5) * fh
                    for i in range(n):
                        x = -w / 2 + bay / 2 + i * (w / max(1, n))
                        y = -(d / 2 + 7) if side == "S" else (d / 2 + 7)
                        mod.box(dm, x, y, z, w / n - 14, 8, fh - 26, 4)
                    mod.box(dm, 0, -(d / 2 + 10) if side == "S" else (d / 2 + 10),
                            z - fh / 2, w, 12, 26, 5)
            else:
                n = max(2, int(d / bay))
                for f in range(1, max(1, floors)):
                    z = gh + (f - 0.5) * fh
                    for i in range(n):
                        y = -d / 2 + bay / 2 + i * (d / max(1, n))
                        x = -(w / 2 + 7) if side == "W" else (w / 2 + 7)
                        mod.box(dm, x, y, z, 8, d / n - 14, fh - 26, 4)
                    mod.box(dm, -(w / 2 + 10) if side == "W" else (w / 2 + 10),
                            0, z - fh / 2, 12, d, 26, 5)
        # vertical mullions
        for side in ("S", "N", "E", "W"):
            if side in ("S", "N"):
                n = max(2, int(w / bay))
                for i in range(n + 1):
                    x = -w / 2 + i * (w / max(1, n))
                    y = -(d / 2 + 10) if side == "S" else (d / 2 + 10)
                    mod.box(dm, x, y, (H + gh) / 2, 8, 10, H - gh + 40, 5)
            else:
                n = max(2, int(d / bay))
                for i in range(n + 1):
                    y = -d / 2 + i * (d / max(1, n))
                    x = -(w / 2 + 10) if side == "W" else (w / 2 + 10)
                    mod.box(dm, x, y, (H + gh) / 2, 10, 8, H - gh + 40, 5)

    # Portico / steps for bank & hotel
    if style in ("bank", "hotel", "deco"):
        for idx, (sw, sd, zz) in enumerate(((520, 80, 10), (460, 60, 30), (400, 40, 50))):
            mod.box(dm, 0, -(d / 2 + 60 + idx * 50), zz, sw, sd, 20, 2)
        # columns
        for x in (-170, 170):
            mod.cyl(dm, x, -(d / 2 + 80), gh * 0.55, 28, gh - 60, 2)

    # Crown / roof feature
    if spec.get("crown"):
        cw = w * 0.62
        cd = d * 0.62
        ch = 280
        mod.box(dm, 0, 0, H + 90 + ch / 2, cw, cd, ch, 0)
        add_ring(dm, H + 90, 45, cw, cd, 22, 2, 8)
        add_ring(dm, H + 90 + ch - 20, 30, cw, cd, 20, 2, 10)
        # rooftop sign frame
        if spec.get("sign"):
            mod.box(dm, 0, 0, H + 90 + ch + 80, cw * 0.7, 25, 150, 5)

    mats = style_materials(style)
    mesh = mod.finish(name, dm, mats, folder=BUILDING_MESHES, collision=True)
    return mesh


def build_batch(start, stop):
    made = []
    for spec in SPECS[start:stop]:
        try:
            sm = build_shell(spec)
            made.append(spec["name"])
        except Exception as exc:
            made.append(spec["name"] + " ERROR " + repr(exc))
    return " | ".join(made)


# ---------------------------------------------------------------- window and prop placement data
def local_to_world(spec, x, y, z):
    b = math.radians(spec.get("rot", 0))
    wx = spec["cx"] + math.cos(b) * x - math.sin(b) * y
    wy = spec["cy"] + math.sin(b) * x + math.cos(b) * y
    return (wx, wy, PODIUM_Z + z)


def side_yaw(side):
    return {"S": 0.0, "E": 90.0, "N": 180.0, "W": -90.0}[side]


def plan_windows(spec, rng):
    """Return window instances and other facade props in local space."""
    w, d = spec["w"], spec["d"]
    floors, gh, fh = spec["floors"], spec["ground_h"], spec["floor_h"]
    style = spec["style"]
    out = {"windows": [], "balconies": [], "fire": [], "acs": [], "storefronts": [], "doors": [], "awnings": []}
    if style in ("office", "glass_context", "pavilion"):
        return out
    # choose window type
    if style in ("apartment", "hotel"):
        wtype = "res"
        bay = 330
        win_w = 160
    elif style in ("bank", "deco"):
        wtype = "office"
        bay = 440
        win_w = 240
    else:
        wtype = "office"
        bay = 360
        win_w = 240
    front = set(spec.get("front", []))
    for side in ("S", "N", "E", "W"):
        if side in ("S", "N"):
            span = w
            plane = d / 2
        else:
            span = d
            plane = w / 2
        if span < bay * 1.2:
            continue
        n = max(1, int((span - 220) / bay))
        for f in range(1, floors):
            z = gh + (f - 0.5) * fh
            for i in range(n):
                pos = -span / 2 + (span - (n - 1) * bay) / 2 + i * bay
                # skip some windows on non-public sides
                if side not in front and rng.random() < 0.18:
                    continue
                x = pos if side in ("S", "N") else (plane + 2 if side == "E" else -(plane + 2))
                y = -(plane + 2) if side == "S" else ((plane + 2) if side == "N" else pos)
                if side in ("S", "N"):
                    y = -(plane + 2) if side == "S" else (plane + 2)
                else:
                    x = (plane + 2) if side == "E" else -(plane + 2)
                lit = rng.random() < (0.16 if style in ("apartment", "hotel") else 0.12)
                out["windows"].append(dict(type=wtype, x=x, y=y, z=z,
                                          yaw=side_yaw(side), side=side, lit=lit,
                                          scale=1.0 if wtype == "res" else 1.0))
                if style == "apartment" and side in front and f % 2 == 0 and rng.random() < 0.45:
                    out["balconies"].append(dict(x=x, y=y, z=z - 110, yaw=side_yaw(side)))
                if side not in front and rng.random() < 0.08:
                    out["acs"].append(dict(x=x, y=y, z=z - 80, yaw=side_yaw(side)))
    # fire escape on a non-public side of apartments
    if spec.get("fire"):
        side = "W" if "W" not in front else "E"
        plane = w / 2 if side == "E" else -w / 2
        y = -d * 0.15
        for f in (2, 5):
            z = gh + (f - 0.5) * fh
            out["fire"].append(dict(x=plane + (2 if side == "E" else -2), y=y, z=z - 100,
                                    yaw=side_yaw(side)))
    # ground floor storefronts / doors / awnings
    if spec.get("storefronts"):
        for side in spec.get("front", []):
            if side in ("S", "N"):
                span = w
            else:
                span = d
            n = max(1, int((span - 120) / 420))
            for i in range(n):
                pos = -span / 2 + (span - (n - 1) * 420) / 2 + i * 420
                if side in ("S", "N"):
                    x = pos
                    y = -(d / 2 + 4) if side == "S" else (d / 2 + 4)
                    plane = d / 2
                else:
                    x = (w / 2 + 4) if side == "E" else -(w / 2 + 4)
                    y = pos
                door = (i == n // 2) or (n > 3 and i == 1)
                if door:
                    out["doors"].append(dict(x=x, y=y, z=35, yaw=side_yaw(side)))
                else:
                    out["storefronts"].append(dict(x=x, y=y, z=35, yaw=side_yaw(side)))
                if not door and (i % 2 == 0 or n <= 3):
                    out["awnings"].append(dict(x=x, y=y, z=320, yaw=side_yaw(side),
                                               color=rng.choice(["M_Fabric_Red", "M_Fabric_Green",
                                                                 "M_Fabric_Blue", "M_Fabric_Cream"])))
    return out


def plan_roof(spec, rng):
    items = []
    if spec["style"] in ("pavilion",):
        return items
    # local roof position and yaw
    if spec["roof"] == "water":
        items.append(dict(type="SM_WaterTower", x=spec["w"] * 0.18, y=-spec["d"] * 0.2,
                          z=0, yaw=rng.choice([0, 90, 180, -90])))
    elif spec["roof"] == "hvac":
        items.append(dict(type="SM_HVAC", x=spec["w"] * 0.2, y=-spec["d"] * 0.2, z=0, yaw=0))
        items.append(dict(type="SM_HVAC", x=-spec["w"] * 0.25, y=spec["d"] * 0.18, z=0, yaw=90))
    elif spec["roof"] == "antenna":
        items.append(dict(type="SM_Antenna", x=0, y=0, z=0, yaw=0))
        items.append(dict(type="SM_HVAC", x=spec["w"] * 0.25, y=-spec["d"] * 0.2, z=0, yaw=0))
    if spec["style"] in ("bank", "deco", "hotel") and spec.get("crown"):
        items.append(dict(type="SM_Antenna", x=0, y=0, z=300, yaw=0))
    return items


def build_plan():
    rng = random.Random(20261129)
    plan = []
    for spec in SPECS:
        entry = dict(spec)
        entry["windows_plan"] = plan_windows(spec, rng)
        entry["roof_plan"] = plan_roof(spec, rng)
        plan.append(entry)
    return plan


if __name__ == "__main__":
    print(build_batch(0, 4))
