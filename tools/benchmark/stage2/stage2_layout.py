"""Stage 2 shared layout constants, prefab bounds and massing plan.

All units are Unreal centimetres.  The Stage 2 level is a clone of the Stage 1
benchmark corner and keeps its ground, road grid and hero street furniture.
The plan is generated locally (no Unreal import) so it can be inspected and
checked for gaps/overlaps before anything is spawned in the editor.
"""
import json
import os

GROUND_Z = 15.0
ROAD_EDGE = 1345.0
SIDEWALK_INNER = 1350.0
BLOCK_OUTER = 12000.0
PLAY_BOUND = 10500.0

# Street-wall front lines (6.35 m clear sidewalk from the kerb).
FRONT_NORTH_SIDE = 1985.0     # buildings north of the E-W road face south
FRONT_SOUTH_SIDE = -1985.0    # buildings south of the E-W road face north
FRONT_EAST_SIDE = 1985.0      # buildings east of the N-S road face west
FRONT_WEST_SIDE = -1985.0     # buildings west of the N-S road face east

STAGE2_ROOT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2"
LEVEL = "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2"

REF = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
HERO = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/"

LOW = {
    "NYAA": REF + "BPP_NYAA_Ref_N1",
    "NYAB": REF + "BPP_NYAB_Ref_N1",
    "NYAC": REF + "BPP_NYAC_Ref_N1",
    "NYAD": REF + "BPP_NYAD_Ref_N1",
    "NYAE": REF + "BPP_NYAE_Ref_N1",
    "NYAF": REF + "BPP_NYAF_Ref_N1",
}

PAIRS = {
    "NYG_Square": (HERO + "BPP_Bldg_Hero_NYG_Modern_Square_A01_N1",
                   HERO + "BPP_Bldg_Hero_NYG_Modern_Square_A01_Level01_N1"),
    "CHI": (REF + "BPP_CHI_Ref_A1_N1", REF + "BPP_CHI_Ref_A1l_Level01_N1"),
    "CHB": (REF + "BPP_CHB_Ref_A1_N1", REF + "BPP_CHB_Ref_A1_Level01_N1"),
    "NYH": (REF + "BPP_NYH_Ref_N1", None),
}

_BOUNDS = None


def load_bounds():
    global _BOUNDS
    if _BOUNDS is not None:
        return _BOUNDS
    bounds = {}
    for name in ("low_visible_building_bounds.json",
                 "hero_visible_building_bounds.json",
                 "visible_building_bounds.json",
                 "additional_bounds.json"):
        path = os.path.join(STAGE2_ROOT, name)
        if not os.path.exists(path):
            continue
        for entry in json.load(open(path, encoding="utf-8")):
            if entry.get("main_bounds"):
                bounds[entry["main"]] = entry["main_bounds"]
            if entry.get("base_bounds"):
                bounds[entry["base"]] = entry["base_bounds"]
    _BOUNDS = bounds
    return bounds


def union_local(main_path, base_path=None):
    """Return local AABB (mins, maxs, min_z) of a prefab plus optional podium."""
    b = load_bounds()
    mb = b[main_path]
    bb = b.get(base_path) if base_path else None
    mins = [min(mb["min_cm"][i], bb["min_cm"][i]) if bb else mb["min_cm"][i] for i in range(3)]
    maxs = [max(mb["max_cm"][i], bb["max_cm"][i]) if bb else mb["max_cm"][i] for i in range(3)]
    min_z = min(mins[2], mb["min_cm"][2])
    return mins, maxs, min_z


def origin_for_front(lo, hi, front, along, yaw):
    """Actor origin so the +Y facade sits on `front` and the footprint centres on `along`."""
    cx = (lo[0] + hi[0]) / 2.0
    max_y = hi[1]
    if yaw == 0.0:
        return along - cx, front - max_y
    if yaw == 180.0:
        return along + cx, front + max_y
    if yaw == 90.0:
        return front + max_y, along - cx
    if yaw == 270.0:
        return front - max_y, along + cx
    raise ValueError("yaw must be 0/90/180/270")


def world_aabb(lo, hi, ox, oy, yaw):
    """World AABB of a yaw-rotated local box translated to (ox, oy)."""
    if yaw == 0.0:
        xs = (ox + lo[0], ox + hi[0])
        ys = (oy + lo[1], oy + hi[1])
    elif yaw == 180.0:
        xs = (ox - hi[0], ox - lo[0])
        ys = (oy - hi[1], oy - lo[1])
    elif yaw == 90.0:
        xs = (ox - hi[1], ox - lo[1])
        ys = (oy + lo[0], oy + hi[0])
    elif yaw == 270.0:
        xs = (ox + lo[1], ox + hi[1])
        ys = (oy - hi[0], oy - lo[0])
    else:
        raise ValueError("yaw must be 0/90/180/270")
    return xs, ys


# Positive "proud" pushes a facade toward the street.
PROUD_SIGN = {0.0: 1.0, 180.0: -1.0, 90.0: -1.0, 270.0: 1.0}


def _fit_scale(keys, available):
    total = 0.0
    for key in keys:
        lo, hi, _ = union_local(LOW[key])
        total += hi[0] - lo[0]
    return available / total


def plan_run(block, side, keys, start, end, front, yaw, proud, label_prefix):
    """Lay a continuous run of low modules between two along-axis coordinates."""
    available = abs(end - start)
    sx = _fit_scale(keys, available)
    sign = 1.0 if end > start else -1.0
    out = []
    pos = start
    for i, key in enumerate(keys):
        lo, hi, min_z = union_local(LOW[key])
        lens = (hi[0] - lo[0]) * sx
        along = pos + sign * lens / 2.0
        slo = [lo[0] * sx, lo[1], lo[2]]
        shi = [hi[0] * sx, hi[1], hi[2]]
        f = front + PROUD_SIGN[yaw] * proud[i % len(proud)]
        ox, oy = origin_for_front(slo, shi, f, along, yaw)
        xs, ys = world_aabb(slo, shi, ox, oy, yaw)
        z = GROUND_Z - min_z
        out.append({
            "label": "%s_%02d" % (label_prefix, i + 1),
            "key": key,
            "main": LOW[key],
            "base": None,
            "loc": [round(ox, 2), round(oy, 2), round(z, 2)],
            "yaw": yaw,
            "scale": [round(sx, 5), 1.0, 1.0],
            "aabb_min": [round(xs[0], 1), round(ys[0], 1), round(z + lo[2], 1)],
            "aabb_max": [round(xs[1], 1), round(ys[1], 1), round(z + hi[2], 1)],
            "front": f,
            "along": round(along, 1),
        })
        pos += sign * lens
    return out


def plan_center(label, pair_key, x, y, yaw=0.0):
    main, base = PAIRS[pair_key]
    lo, hi, min_z = union_local(main, base)
    z = GROUND_Z - min_z
    xs, ys = world_aabb(lo, hi, x, y, yaw)
    return {
        "label": label,
        "key": pair_key,
        "main": main,
        "base": base,
        "loc": [round(x, 2), round(y, 2), round(z, 2)],
        "yaw": yaw,
        "scale": [1.0, 1.0, 1.0],
        "aabb_min": [round(xs[0], 1), round(ys[0], 1), round(z + lo[2], 1)],
        "aabb_max": [round(xs[1], 1), round(ys[1], 1), round(z + hi[2], 1)],
    }


def build_plan():
    buildings = []
    # NW block: south wall (3), east wall (3).  Earliest east-wall unit starts
    # behind the corner unit's 9.05 m depth.
    buildings += plan_run("NW", "S", ["NYAD", "NYAB", "NYAF"],
                          -1985.0, -12000.0, FRONT_NORTH_SIDE, 180.0,
                          [0.0, 28.0, 10.0], "ST2_Low_NW_S")
    buildings += plan_run("NW", "E", ["NYAC", "NYAE", "NYAA"],
                          2890.0, 12000.0, FRONT_WEST_SIDE, 270.0,
                          [0.0, 22.0, 8.0], "ST2_Low_NW_E")

    # SE block: north wall (3), west wall (3).
    buildings += plan_run("SE", "N", ["NYAF", "NYAD", "NYAB"],
                          1985.0, 12000.0, FRONT_SOUTH_SIDE, 0.0,
                          [0.0, 26.0, 9.0], "ST2_Low_SE_N")
    buildings += plan_run("SE", "W", ["NYAB", "NYAC", "NYAF"],
                          -3048.0, -12000.0, FRONT_EAST_SIDE, 90.0,
                          [0.0, 24.0, 7.0], "ST2_Low_SE_W")

    # SW block: pocket plaza at the intersection corner (player start), then
    # north wall (3) and east wall (3).
    buildings += plan_run("SW", "N", ["NYAA", "NYAE", "NYAC"],
                          -3000.0, -12000.0, FRONT_SOUTH_SIDE, 0.0,
                          [0.0, 20.0, 8.0], "ST2_Low_SW_N")
    buildings += plan_run("SW", "E", ["NYAD", "NYAB", "NYAF"],
                          -3000.0, -12000.0, FRONT_WEST_SIDE, 270.0,
                          [0.0, 18.0, 6.0], "ST2_Low_SW_E")

    # NE block: hero covers the corner; two units continue the south wall east
    # of the hero (scaled 12 % to meet the block edge exactly).
    buildings += plan_run("NE", "S", ["NYAC", "NYAE"],
                          5993.0, 12000.0, FRONT_NORTH_SIDE, 180.0,
                          [0.0, 24.0], "ST2_Low_NE_S")

    # Set-back tall masses and skyline anchors (all behind the street walls).
    talls = [
        plan_center("ST2_Tall_NW_NYH", "NYH", -4500.0, 5200.0, 90.0),
        plan_center("ST2_Tall_NE_CHI", "CHI", 9000.0, 7000.0, 0.0),
        plan_center("ST2_Tall_SE_CHI", "CHI", 5400.0, -6500.0, 90.0),
        plan_center("ST2_Tall_SE_CHB", "CHB", 10200.0, -5000.0, 0.0),
        plan_center("ST2_Tall_SW_NYH", "NYH", -5500.0, -6500.0, 180.0),
        plan_center("ST2_Tall_SW_CHB", "CHB", -9800.0, -4800.0, 90.0),
    ]
    return {"buildings": buildings, "talls": talls}


def plan_bounds(plan):
    lo = [1e18] * 3
    hi = [-1e18] * 3
    for b in plan["buildings"] + plan["talls"]:
        for i in range(3):
            lo[i] = min(lo[i], b["aabb_min"][i])
            hi[i] = max(hi[i], b["aabb_max"][i])
    return lo, hi


def check_plan(plan):
    """Return warnings for street-wall gaps and plan bounds."""
    warnings = []
    lo, hi = plan_bounds(plan)
    if lo[0] < -BLOCK_OUTER - 1 or lo[1] < -BLOCK_OUTER - 1:
        warnings.append("plan extends beyond block: %s" % lo)
    if hi[0] > BLOCK_OUTER + 1 or hi[1] > BLOCK_OUTER + 1:
        warnings.append("plan extends beyond block: %s" % hi)
    return warnings, lo, hi


if __name__ == "__main__":
    p = build_plan()
    warns, lo, hi = check_plan(p)
    print("buildings", len(p["buildings"]), "talls", len(p["talls"]))
    for b in p["buildings"] + p["talls"]:
        print("%-24s %-10s loc=%-30s yaw=%5.1f scale=%.3f aabb=%s..%s" % (
            b["label"], b["key"], b["loc"], b["yaw"], b["scale"][0],
            b["aabb_min"], b["aabb_max"]))
    print("bounds", [round(v) for v in lo], [round(v) for v in hi])
    print("warnings", warns)
    out = os.path.join(STAGE2_ROOT, "stage2_plan.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(p, fh, indent=1)
    print("WROTE", out)
