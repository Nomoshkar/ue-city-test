"""Second-pass HISM population.

The Unreal HISM component drops instances added in the same editor tick in
which the group actor was created.  This module runs in a later tick and fills
the already-created groups.  It is deliberately kept separate from city.py so
the two phases are explicit and reliable.
"""
import random
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.city as city
import unreal_city.buildings as bld
importlib.reload(city)
importlib.reload(bld)

EAS = city.EAS
HISM = city.HISM
PODIUM_Z = city.PODIUM_Z


def find(label):
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == label:
            return a.get_component_by_class(HISM)
    return None


def clear_all():
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("GRP_CITY_"):
            comp = a.get_component_by_class(HISM)
            if comp:
                comp.clear_instances()


def facade_groups():
    return {k: find("GRP_CITY_" + k) for k in (
        "WinRes_Dark", "WinRes_Warm", "WinRes_Cool", "WinOff_Dark", "WinOff_Lit",
        "Storefronts", "Doors", "AwnRed", "AwnGreen", "AwnBlue", "AwnCream",
        "Balconies", "FireEscapes", "ACUnits", "WaterTowers", "RoofHVAC", "Antennas")}


def populate_facades():
    g = facade_groups()
    for comp in g.values():
        if comp:
            comp.clear_instances()
    rng = random.Random(20261129)
    counts = {k: 0 for k in g}
    for spec in bld.SPECS:
        plan = bld.plan_windows(spec, rng)
        for win in plan["windows"]:
            wx, wy, wz = city.world(spec, win["x"], win["y"], win["z"])
            wyaw = spec.get("rot", 0) + win["yaw"]
            if win["type"] == "res":
                key = "WinRes_Dark"
                if win["lit"]:
                    key = "WinRes_Warm" if rng.random() < 0.6 else "WinRes_Cool"
            else:
                key = "WinOff_Lit" if win["lit"] else "WinOff_Dark"
            if g.get(key):
                city.add(g[key], wx, wy, wz, wyaw)
                counts[key] += 1
        for item in plan["storefronts"]:
            if g["Storefronts"]:
                wx, wy, _ = city.world(spec, item["x"], item["y"], 0)
                city.add(g["Storefronts"], wx, wy, PODIUM_Z, spec.get("rot", 0) + item["yaw"])
                counts["Storefronts"] += 1
        for item in plan["doors"]:
            if g["Doors"]:
                wx, wy, _ = city.world(spec, item["x"], item["y"], 0)
                city.add(g["Doors"], wx, wy, PODIUM_Z, spec.get("rot", 0) + item["yaw"])
                counts["Doors"] += 1
        for item in plan["awnings"]:
            key = {"M_Fabric_Red": "AwnRed", "M_Fabric_Green": "AwnGreen",
                   "M_Fabric_Blue": "AwnBlue", "M_Fabric_Cream": "AwnCream"}.get(item["color"], "AwnRed")
            if g[key]:
                wx, wy, wz = city.world(spec, item["x"], item["y"], item["z"])
                city.add(g[key], wx, wy, wz, spec.get("rot", 0) + item["yaw"])
                counts[key] += 1
        for item in plan["balconies"]:
            if g["Balconies"]:
                wx, wy, wz = city.world(spec, item["x"], item["y"], item["z"])
                city.add(g["Balconies"], wx, wy, wz, spec.get("rot", 0) + item["yaw"])
                counts["Balconies"] += 1
        for item in plan["fire"]:
            if g["FireEscapes"]:
                wx, wy, wz = city.world(spec, item["x"], item["y"], item["z"])
                city.add(g["FireEscapes"], wx, wy, wz, spec.get("rot", 0) + item["yaw"])
                counts["FireEscapes"] += 1
        for item in plan["acs"]:
            if g["ACUnits"]:
                wx, wy, wz = city.world(spec, item["x"], item["y"], item["z"])
                city.add(g["ACUnits"], wx, wy, wz, spec.get("rot", 0) + item["yaw"])
                counts["ACUnits"] += 1
        H = spec["ground_h"] + max(0, spec["floors"] - 1) * spec["floor_h"]
        for item in bld.plan_roof(spec, rng):
            key = {"SM_WaterTower": "WaterTowers", "SM_HVAC": "RoofHVAC",
                   "SM_Antenna": "Antennas"}[item["type"]]
            if g[key]:
                wx, wy, _ = city.world(spec, item["x"], item["y"], 0)
                city.add(g[key], wx, wy, PODIUM_Z + H + 100 + item["z"],
                         spec.get("rot", 0) + item["yaw"])
                counts[key] += 1
    unreal.EditorAssetLibrary.save_asset("/Game/City/Levels/Lvl_CitySandbox")
    city.ue.save_level()
    return ", ".join(k + "=" + str(v) for k, v in counts.items() if v)


async def recreate_facades():
    """Recreate facade HISM groups after the mesh assets gained materials.

    The original groups were created while the window/prop meshes had empty
    material slots, so their cached mesh data was stale.  Fresh groups pick up
    the repaired assets; a later call fills them.
    """
    specs = [
        ("WinRes_Dark", "/Game/City/Meshes/Props/SM_Window_Residential",
         [city.M("M_Trim_LightStone"), city.M("M_Glass_Office"), city.M("M_Trim_LightStone")], False, False),
        ("WinRes_Warm", "/Game/City/Meshes/Props/SM_Window_Residential",
         [city.M("M_Trim_LightStone"), city.M("M_WindowLit_Warm"), city.M("M_Trim_LightStone")], False, False),
        ("WinRes_Cool", "/Game/City/Meshes/Props/SM_Window_Residential",
         [city.M("M_Trim_LightStone"), city.M("M_WindowLit_Cool"), city.M("M_Trim_LightStone")], False, False),
        ("WinOff_Dark", "/Game/City/Meshes/Props/SM_Window_Office",
         [city.M("M_Metal_Dark"), city.M("M_Glass_Office"), city.M("M_Trim_DarkStone")], False, False),
        ("WinOff_Lit", "/Game/City/Meshes/Props/SM_Window_Office",
         [city.M("M_Metal_Dark"), city.M("M_WindowLit_Office"), city.M("M_Trim_DarkStone")], False, False),
        ("Storefronts", "/Game/City/Meshes/Props/SM_Window_Storefront",
         [city.M("M_Metal_Black"), city.M("M_Glass_Storefront"), city.M("M_Roof_Dark")], False, False),
        ("Doors", "/Game/City/Meshes/Props/SM_Door_Storefront",
         [city.M("M_Metal_Black"), city.M("M_Glass_Storefront"), city.M("M_Chrome")], False, False),
        ("AwnRed", "/Game/City/Meshes/Props/SM_Awning",
         [city.M("M_Fabric_Red"), city.M("M_Metal_Black")], False, True),
        ("AwnGreen", "/Game/City/Meshes/Props/SM_Awning",
         [city.M("M_Fabric_Green"), city.M("M_Metal_Black")], False, True),
        ("AwnBlue", "/Game/City/Meshes/Props/SM_Awning",
         [city.M("M_Fabric_Blue"), city.M("M_Metal_Black")], False, True),
        ("AwnCream", "/Game/City/Meshes/Props/SM_Awning",
         [city.M("M_Fabric_Cream"), city.M("M_Metal_Black")], False, True),
        ("Balconies", "/Game/City/Meshes/Props/SM_Balcony",
         [city.M("M_Trim_LightStone"), city.M("M_Metal_Black")], False, False),
        ("FireEscapes", "/Game/City/Meshes/Props/SM_FireEscape",
         [city.M("M_Metal_Black")], False, False),
        ("ACUnits", "/Game/City/Meshes/Props/SM_HVAC",
         [city.M("M_Metal_Dark"), city.M("M_Metal_Black")], False, False),
        ("WaterTowers", "/Game/City/Meshes/Props/SM_WaterTower",
         [city.M("M_Metal_Dark"), city.M("M_Roof_Dark")], True, True),
        ("RoofHVAC", "/Game/City/Meshes/Props/SM_HVAC",
         [city.M("M_Metal_Dark"), city.M("M_Metal_Black")], True, True),
        ("Antennas", "/Game/City/Meshes/Props/SM_Antenna",
         [city.M("M_Metal_Dark")], False, True),
    ]
    for key, mesh_path, mats, collision, shadows in specs:
        await city.make_group("GRP_CITY_" + key, mesh_path, mats,
                              collision=collision, shadows=shadows)
    return "facade groups recreated: " + str(len(specs))


def populate_markings():
    white = find("GRP_CITY_PaintWhite")
    yellow = find("GRP_CITY_PaintYellow")
    cross = find("GRP_CITY_Crosswalk")
    arrows = find("GRP_CITY_Arrows")
    mh = find("GRP_CITY_Manholes")
    dr = find("GRP_CITY_Drains")
    for c in (white, yellow, cross, arrows, mh, dr):
        if c:
            c.clear_instances()
    add_line = city.add_line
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
        for side in (-1000, 1000):
            for yy in range(-750, 751, 300):
                city.add(cross, cx + side, yy, 1.4, 0.0, (1.0, 1.0, 1.0))
            for xx in range(-750, 751, 300):
                city.add(cross, cx + xx, side, 1.4, 90.0, (1.0, 1.0, 1.0))
        city.add(white, cx - 1400, -425, 1.4, 90.0, (850 / 300.0, 2.0, 1.0))
        city.add(white, cx + 1400, 425, 1.4, 90.0, (850 / 300.0, 2.0, 1.0))
        city.add(white, cx + 425, -1400, 1.4, 0.0, (850 / 300.0, 2.0, 1.0))
        city.add(white, cx - 425, 1400, 1.4, 0.0, (850 / 300.0, 2.0, 1.0))
        city.add(arrows, cx - 2500, -450, 1.6, 0.0, (1.2, 1.2, 1.0))
        city.add(arrows, cx + 2500, 450, 1.6, 180.0, (1.2, 1.2, 1.0))
        city.add(arrows, cx + 450, -2500, 1.6, 90.0, (1.2, 1.2, 1.0))
        city.add(arrows, cx - 450, 2500, 1.6, -90.0, (1.2, 1.2, 1.0))
    for x in (-10500, -6500, -3500, 3500, 6500, 10500):
        city.add(mh, x, 0, 1.2)
    for ax in (-8500, 0, 8500):
        for y in (-5000, 5000):
            city.add(mh, ax, y, 1.2)
    for cx in (-8500, 0, 8500):
        city.add(dr, cx - 700, -850, 1.4, 0)
        city.add(dr, cx + 700, 850, 1.4, 180)
        city.add(dr, cx + 850, 700, 1.4, 90)
        city.add(dr, cx - 850, -700, 1.4, -90)
    city.ue.save_level()
    return "markings populated"


def populate_street():
    groups = {k: find("GRP_CITY_" + k) for k in (
        "Streetlights", "Benches", "Trash", "Hydrants", "Meters", "Bollards",
        "Planters", "News", "Mail", "BusShelters", "CafeTables", "Dumpsters",
        "TreeA", "TreeB", "TreeC", "TreePits", "Grates")}
    for c in groups.values():
        if c:
            c.clear_instances()
    lights = groups["Streetlights"]
    for x in (-10500, -6500, -4500, -2500, 2500, 4500, 6500, 10500):
        city.add(lights, x, -1000, PODIUM_Z, 90)
        city.add(lights, x, 1000, PODIUM_Z, -90)
    for ax in (-8500, 0, 8500):
        for y in (-4500, 4500):
            city.add(lights, ax - 950, y, PODIUM_Z, 0)
            city.add(lights, ax + 950, y, PODIUM_Z, 180)
    tree_positions = []
    for x in (-10000, -8000, -6000, -4000, -2000, 2000, 4000, 6000, 8000, 10000):
        tree_positions += [(x, -1180, 0), (x, 1180, 0)]
    for ax in (-8500, 0, 8500):
        for y in (-5600, -3600, 3600, 5600):
            tree_positions += [(ax - 1080, y, 0), (ax + 1080, y, 0)]
    park_rng = random.Random(77)
    for i in range(18):
        x = 4425 + park_rng.uniform(-2500, 2500)
        y = -4075 + park_rng.uniform(-2500, 2500)
        if abs(x - 4425) < 900 and abs(y + 4075) < 900:
            continue
        tree_positions.append((x, y, 1))
    for i, (x, y, park) in enumerate(tree_positions):
        key = ("TreeA", "TreeB", "TreeC")[i % 3]
        if groups[key]:
            city.add(groups[key], x, y, PODIUM_Z, 0)
        if not park and groups["TreePits"]:
            city.add(groups["TreePits"], x, y, PODIUM_Z + 1, 0)
    for x in (-9000, -7000, -5000, 5000, 7000, 9000):
        city.add(groups["Grates"], x, -1180, PODIUM_Z + 1.2, 0)
    for x, y, yaw in [(-3200, -1120, 0), (3200, -1120, 0), (-3200, 1120, 180), (3200, 1120, 180),
                      (1800, -2600, 90), (6800, -2600, 90), (1800, 2600, -90), (6800, 2600, -90),
                      (-3600, -3000, 0), (-3600, -1800, 0), (5800, -4200, 0), (3200, -3800, 0)]:
        city.add(groups["Benches"], x, y, PODIUM_Z, yaw)
    for x, y in [(-1800, -1200), (1800, -1200), (-1800, 1200), (1800, 1200),
                 (-7600, -1200), (7600, 1200), (1800, -7000), (-1800, 7000)]:
        city.add(groups["Trash"], x, y, PODIUM_Z, 0)
    for x, y in [(-1600, -1000), (1600, -1000), (-1600, 1000), (1600, 1000)]:
        city.add(groups["Hydrants"], x, y, PODIUM_Z, 0)
    for x, y in [(-2600, -780), (-5000, -780), (2600, -780), (5000, -780),
                 (-2600, 780), (5000, 780)]:
        city.add(groups["Meters"], x, y, PODIUM_Z, 0)
    for x, y in [(-1500, -1000), (1500, -1000), (-1500, 1000), (1500, 1000)]:
        city.add(groups["Bollards"], x, y, PODIUM_Z, 0)
    for x, y in [(-3000, -1150), (3000, 1150), (-7600, -4000), (7600, 4000)]:
        city.add(groups["Planters"], x, y, PODIUM_Z, 0)
    for x, y, yaw in [(-2400, -1120, 0), (2400, 1120, 180), (4700, -1120, 0), (-4700, 1120, 180)]:
        city.add(groups["News"], x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(-4200, -1120, 0), (4200, 1120, 180)]:
        city.add(groups["Mail"], x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(-6000, -1150, 0), (6000, 1150, 180)]:
        city.add(groups["BusShelters"], x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(2900, -4300, 0), (3700, -4300, 0), (3300, -4900, 0),
                      (-3300, -2100, 0), (5200, -2100, 0)]:
        city.add(groups["CafeTables"], x, y, PODIUM_Z, yaw)
    for x, y, yaw in [(-3600, -5600, 0), (6100, -5600, 0), (-6000, 3600, 0), (3000, 5600, 0)]:
        city.add(groups["Dumpsters"], x, y, PODIUM_Z, yaw)
    city.ue.save_level()
    counts = {k: (c.get_instance_count() if c else -1) for k, c in groups.items()}
    return ", ".join(k + "=" + str(v) for k, v in counts.items())


if __name__ == "__main__":
    print(populate_facades())
    print(populate_markings())
    print(populate_street())
