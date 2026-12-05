"""Park City Sample vehicles along the Stage 2 kerbs as HISM batches.

One BP_CityInstanceGroup per vehicle model keeps each model at roughly one
draw call per material section, regardless of how many instances are placed.
Vehicles face the flow of traffic on their side of the street and avoid the
Stage 1 cars at (2700,-1000), (6100,-1000) and the Stage 1 van at (-1000,3400).
"""
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2")

import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
BP_GROUP = "/Game/City/Blueprints/BP_CityInstanceGroup"
FOLDER = "City/Stage2/Vehicles"
VEH = "/Game/CitySampleVehicles/"

MODELS = {
    "Car02": VEH + "vehicle02_Car/Mesh/SM_vehCar_vehicle02_LOD",
    "Car03": VEH + "vehicle03_Car/Mesh/SM_vehCar_vehicle03_LOD",
    "Car05": VEH + "vehicle05_Car/Mesh/SM_vehCar_vehicle05_LOD",
    "Car06": VEH + "vehicle06_Car/Mesh/SM_vehCar_vehicle06_LOD",
    "Car12": VEH + "vehicle12_Car/Mesh/SM_vehCar_vehicle12_LOD",
    "Car13": VEH + "vehicle13_Car/Mesh/SM_vehCar_vehicle13_LOD",
    "Van01": VEH + "vehicle01_Van/Mesh/SM_vehVan_vehicle01_LOD",
    "Van09": VEH + "vehicle09_Van/Mesh/SM_vehVan_vehicle09_LOD",
    "Bus10": VEH + "vehicle10_Bus/Mesh/SM_vehBus_vehicle10_LOD",
}

# Street-side lanes: centre of the parking lane, direction of traffic.
# (axis, fixed, yaw): x = run along X at fixed Y; y = run along Y at fixed X.
LANES = {
    "EW_N": ("x", 1180.0, 180.0),   # north kerb, westbound
    "EW_S": ("x", -1180.0, 0.0),    # south kerb, eastbound
    "NS_E": ("y", 1180.0, 270.0),   # east kerb, southbound
    "NS_W": ("y", -1180.0, 90.0),   # west kerb, northbound
}

# (lane, along, model)
SPOTS = [
    ("EW_N", -10600, "Car05"), ("EW_N", -8800, "Car12"), ("EW_N", -7000, "Car02"),
    ("EW_N", -5200, "Car06"), ("EW_N", 2900, "Van09"), ("EW_N", 4700, "Car03"),
    ("EW_N", 6500, "Car13"), ("EW_N", 8300, "Car05"), ("EW_N", 10100, "Car12"),
    ("EW_S", -10300, "Car03"), ("EW_S", -8500, "Car13"), ("EW_S", -6700, "Car05"),
    ("EW_S", -4900, "Car12"), ("EW_S", 3250, "Car02"), ("EW_S", 7400, "Car06"),
    ("EW_S", 9200, "Car03"), ("EW_S", 11000, "Car13"),
    ("NS_E", -10300, "Car06"), ("NS_E", -8500, "Car12"), ("NS_E", -6700, "Car03"),
    ("NS_E", -4900, "Car05"), ("NS_E", -3100, "Car02"), ("NS_E", 2900, "Car13"),
    ("NS_E", 4700, "Car06"), ("NS_E", 6500, "Car12"), ("NS_E", 8300, "Car02"),
    ("NS_E", 10100, "Car05"),
    ("NS_W", -10300, "Car02"), ("NS_W", -8500, "Car05"), ("NS_W", -6700, "Car06"),
    ("NS_W", -4900, "Car13"), ("NS_W", -3100, "Car12"), ("NS_W", 5000, "Car03"),
    ("NS_W", 6800, "Car05"), ("NS_W", 8600, "Car02"), ("NS_W", 10400, "Car06"),
]

# Bus at the eastbound shelter, van at the westbound shelter.
EXTRA = [("EW_S", 4300, "Bus10"), ("EW_N", -7400, "Van01")]

GROUPS = {}


def log(*a):
    print("[ST2V]", *a, flush=True)


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ST2_Veh_"):
                EAS.destroy_actor(a)
                n += 1
        except Exception:
            pass
    return n


def group(label, mesh_path):
    if label in GROUPS:
        return GROUPS[label]
    bp = EAL.load_asset(BP_GROUP)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    actor.set_actor_label(label)
    actor.set_folder_path(FOLDER)
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    mesh = EAL.load_asset(mesh_path)
    if not mesh:
        raise RuntimeError("missing mesh " + mesh_path)
    hism.set_static_mesh(mesh)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    try:
        hism.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:
        pass
    GROUPS[label] = hism
    return hism


def run():
    removed = remove()
    counts = {}
    for lane, along, model in SPOTS + EXTRA:
        axis, fixed, yaw = LANES[lane]
        label = "ST2_Veh_" + model
        hism = group(label, MODELS[model])
        if axis == "x":
            x, y = float(along), fixed
        else:
            x, y = fixed, float(along)
        hism.add_instance(unreal.Transform(location=unreal.Vector(x, y, 0.0),
                                           rotation=unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0),
                                           scale=unreal.Vector(1.0, 1.0, 1.0)),
                          world_space=False)
        counts[model] = counts.get(model, 0) + 1
    ue.save_level()
    log("removed", removed, "vehicles", sum(counts.values()), counts)
    for label, hism in GROUPS.items():
        log("GROUP", label, hism.get_instance_count())
    log("SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())
