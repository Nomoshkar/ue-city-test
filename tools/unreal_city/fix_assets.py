"""Repair material slots on every generated StaticMesh asset.

The Geometry Script bake creates section slots but leaves material interfaces
empty.  This pass writes the intended materials into the mesh assets so shells,
roads, props and vehicles render correctly without relying on per-component
overrides.
"""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.modular as mod
import unreal_city.buildings as bld
importlib.reload(ue)
importlib.reload(mod)
importlib.reload(bld)

MAT = ue.MAT_ROOT + "/Instances"
MESH = ue.MESH_ROOT


def M(n):
    return unreal.EditorAssetLibrary.load_asset(MAT + "/" + n)


def set_slots(path, materials):
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    if not mesh:
        return False
    mats = [m for m in materials if m]
    arr = []
    for i, mat in enumerate(mats):
        sm = unreal.StaticMaterial()
        sm.set_editor_property("material_slot_name", unreal.Name("Material_" + str(i)))
        sm.set_editor_property("material_interface", mat)
        arr.append(sm)
    mesh.set_editor_property("static_materials", arr)
    try:
        mesh.post_edit_change()
    except Exception:
        pass
    unreal.EditorAssetLibrary.save_asset(path)
    return True


def repair():
    ok = 0
    fail = []
    # buildings
    for spec in bld.SPECS:
        path = "/Game/City/Meshes/Buildings/" + spec["name"]
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            if set_slots(path, bld.style_materials(spec["style"])):
                ok += 1
            else:
                fail.append(spec["name"])
    # ground
    set_slots("/Game/City/Meshes/City/SM_City_Road", [M("M_Asphalt")]); ok += 1
    set_slots("/Game/City/Meshes/City/SM_City_Block_NW", [M("M_Sidewalk"), M("M_Curb")]); ok += 1
    set_slots("/Game/City/Meshes/City/SM_City_Block_NE", [M("M_Sidewalk"), M("M_Curb")]); ok += 1
    set_slots("/Game/City/Meshes/City/SM_City_Block_SW", [M("M_Sidewalk"), M("M_Curb")]); ok += 1
    set_slots("/Game/City/Meshes/City/SM_City_Block_SE_Paths", [M("M_Grass"), M("M_Sidewalk")]); ok += 1
    # modular props
    props = {
        "SM_Window_Residential": [M("M_Trim_LightStone"), M("M_Glass_Office"), M("M_Trim_LightStone")],
        "SM_Window_Office": [M("M_Metal_Dark"), M("M_Glass_Office"), M("M_Trim_DarkStone")],
        "SM_Window_Storefront": [M("M_Metal_Black"), M("M_Glass_Storefront"), M("M_Roof_Dark")],
        "SM_Door_Storefront": [M("M_Metal_Black"), M("M_Glass_Storefront"), M("M_Chrome")],
        "SM_Door_Grand": [M("M_Trim_LightStone"), M("M_Glass_Storefront")],
        "SM_Awning": [M("M_Fabric_Red"), M("M_Metal_Black")],
        "SM_Balcony": [M("M_Trim_LightStone"), M("M_Metal_Black")],
        "SM_FireEscape": [M("M_Metal_Black")],
        "SM_Streetlight": [M("M_Metal_Green"), M("M_Lamp_Warm")],
        "SM_TrafficSignal": [M("M_Metal_Black"), M("M_Signal_RedOff"), M("M_Signal_YellowOff"),
                              M("M_Signal_GreenOff"), M("M_Roof_Dark")],
        "SM_Bench": [M("M_Wood_Bench"), M("M_Metal_Black")],
        "SM_TrashCan": [M("M_Metal_Dark"), M("M_Metal_Black")],
        "SM_Hydrant": [M("M_Hydrant_Red"), M("M_Metal_Dark")],
        "SM_ParkingMeter": [M("M_Metal_Black"), M("M_Metal_Dark")],
        "SM_Bollard": [M("M_Metal_Black")],
        "SM_Planter": [M("M_Concrete_Gray"), M("M_Soil"), M("M_Leaves")],
        "SM_NewspaperBox": [M("M_Paint_Blue"), M("M_Glass_Clear")],
        "SM_Mailbox": [M("M_Paint_Blue"), M("M_Metal_Black")],
        "SM_CafeTable": [M("M_Metal_Black"), M("M_Metal_Dark"), M("M_Fabric_Cream")],
        "SM_BusShelter": [M("M_Metal_Black"), M("M_Glass_Clear"), M("M_Wood_Bench")],
        "SM_Dumpster": [M("M_Dumpster_Green"), M("M_Metal_Black")],
        "SM_WaterTower": [M("M_Metal_Dark"), M("M_Roof_Dark")],
        "SM_HVAC": [M("M_Metal_Dark"), M("M_Metal_Black")],
        "SM_Antenna": [M("M_Metal_Dark")],
        "SM_Grate": [M("M_Metal_Dark"), M("M_Metal_Black")],
        "SM_TreePit": [M("M_Soil"), M("M_Metal_Dark")],
        "SM_Fountain": [M("M_Trim_LightStone"), M("M_Water")],
        "SM_RoadPaint_White": [M("M_RoadPaint_White")],
        "SM_RoadPaint_Yellow": [M("M_RoadPaint_Yellow")],
        "SM_CrosswalkStripe": [M("M_RoadPaint_White")],
        "SM_RoadArrow": [M("M_RoadPaint_White")],
        "SM_Manhole": [M("M_Metal_Dark")],
        "SM_StormDrain": [M("M_Metal_Dark"), M("M_Metal_Black")],
        "SM_Tree_A": [M("M_Bark"), M("M_Leaves")],
        "SM_Tree_B": [M("M_Bark"), M("M_Leaves")],
        "SM_Tree_C": [M("M_Bark"), M("M_Leaves_Autumn")],
    }
    for name, mats in props.items():
        path = "/Game/City/Meshes/Props/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            if set_slots(path, mats):
                ok += 1
            else:
                fail.append(name)
    cars = {
        "SM_Car_Sedan": M("M_Paint_Silver"), "SM_Car_SUV": M("M_Paint_Black"),
        "SM_Car_Taxi": M("M_Paint_Taxi"), "SM_Car_Van": M("M_Paint_White"),
        "SM_Car_Red": M("M_Paint_Red"), "SM_Car_Blue": M("M_Paint_Blue"),
    }
    lights = [M("M_Glass_Office"), M("M_Tire"), M("M_Chrome"), M("M_Headlight"), M("M_Taillight")]
    for name, paint in cars.items():
        path = "/Game/City/Meshes/Vehicles/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            if set_slots(path, [paint] + lights):
                ok += 1
            else:
                fail.append(name)
    return "repaired " + str(ok) + " meshes; failures=" + str(fail)


if __name__ == "__main__":
    print(repair())
