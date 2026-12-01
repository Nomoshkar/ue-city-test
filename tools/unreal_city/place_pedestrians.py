"""Create pedestrian waypoints and spawn 18 NavMesh pedestrians."""
import sys
import random
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
importlib.reload(ue)
EAS = ue.EAS
BP = "/Game/City/Blueprints/BP_Pedestrian"
WAYPOINTS = []


def build_waypoints():
    pts = []
    for x in (-7000, -4000, -2000, 2000, 4000, 7000):
        pts += [(x, -1100, 20), (x, 1100, 20)]
    for y in (-5000, -2500, 2500, 5000):
        pts += [(-1000, y, 20), (1000, y, 20)]
    for x in (-9500, -7500, 7500, 9500):
        for y in (-4000, 4000):
            pts.append((x, y, 20))
    pts += [(3000, -3000, 20), (4500, -3000, 20), (3000, -5000, 20), (4500, -5000, 20)]
    for cx in (-8500, 0, 8500):
        pts += [(cx, -500, 5), (cx, 500, 5), (cx - 500, 0, 5), (cx + 500, 0, 5)]
    # dedupe
    seen = set()
    out = []
    for p in pts:
        key = (round(p[0]), round(p[1]))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def place():
    global WAYPOINTS
    WAYPOINTS = build_waypoints()
    bp = unreal.EditorAssetLibrary.load_asset(BP)
    if not bp:
        return "pedestrian BP missing"
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("CITY_PedWaypoint") or a.get_actor_label().startswith("CITY_Ped_"):
            EAS.destroy_actor(a)
    for i, (x, y, z) in enumerate(WAYPOINTS):
        wp = EAS.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
        wp.set_actor_label("CITY_PedWaypoint_" + str(i))
        wp.set_folder_path("City/Pedestrians/Waypoints")
        wp.set_editor_property("tags", [unreal.Name("PedWaypoint")])
    rng = random.Random(4242)
    manny = unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    quinn = unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
    abp = unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed").generated_class()
    mats = [unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Materials/Manny/" + n)
            for n in ("MI_Manny_01_New", "MI_Manny_02_New")]
    mats += [unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Materials/Quinn/" + n)
             for n in ("MI_Quinn_01", "MI_Quinn_02")]
    spawn_points = list(WAYPOINTS)
    rng.shuffle(spawn_points)
    made = 0
    for i in range(18):
        x, y, z = spawn_points[i % len(spawn_points)]
        loc = unreal.Vector(x + rng.uniform(-120, 120), y + rng.uniform(-120, 120), 110)
        actor = EAS.spawn_actor_from_class(bp.generated_class(), loc,
                                           unreal.Rotator(pitch=0, yaw=rng.uniform(0, 360), roll=0))
        actor.set_actor_label("CITY_Ped_" + str(i))
        actor.set_folder_path("City/Pedestrians")
        actor.set_actor_scale3d(unreal.Vector(rng.uniform(0.92, 1.06), rng.uniform(0.92, 1.06), rng.uniform(0.96, 1.05)))
        mesh = actor.get_component_by_class(unreal.SkeletalMeshComponent)
        mesh.set_editor_property("skeletal_mesh_asset", manny if i % 2 == 0 else quinn)
        mesh.set_editor_property("anim_class", abp)
        mesh.set_material(0, mats[i % len(mats)])
        made += 1
    ue.save_level()
    return "pedestrians placed: " + str(made) + " / waypoints " + str(len(WAYPOINTS))


if __name__ == "__main__":
    print(place())
