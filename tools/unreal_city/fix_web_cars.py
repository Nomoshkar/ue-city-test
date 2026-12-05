import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.modular as mod
EAS=ue.EAS
print("VEH", mod.make_vehicles())
MAT=ue.MAT_ROOT + "/Instances"
M=lambda n: unreal.EditorAssetLibrary.load_asset(MAT+"/"+n)
for a in list(EAS.get_all_level_actors()):
    lab=a.get_actor_label()
    if lab.startswith("CITY_Car_") or lab.startswith("TEST_Car") or lab.startswith("TEST_DBG"):
        EAS.destroy_actor(a)
paints=["M_Paint_Silver","M_Paint_Black","M_Paint_White","M_Paint_Red","M_Paint_Blue","M_Paint_Taxi"]
cars=["SM_Car_Sedan","SM_Car_SUV","SM_Car_Taxi","SM_Car_Van","SM_Car_Red","SM_Car_Blue"]
parked=[
    (-6800,-650,0),(-4600,-650,0),(-2800,-650,0),(2800,-650,0),(4800,-650,0),(6800,-650,0),
    (-7000,650,180),(-5000,650,180),(-3000,650,180),(3000,650,180),(5000,650,180),(7000,650,180),
    (-7895,-3600,90),(-7895,2500,90),(7895,-3600,-90),(7895,2500,-90),
    (-605,-4800,-90),(605,4800,90),
]
made=[]
for i,(x,y,yaw) in enumerate(parked):
    name=cars[i%len(cars)]
    a=ue.spawn_static_mesh("/Game/City/Meshes/Vehicles/"+name,(x,y,0),(0,yaw,0),"CITY_Car_"+str(i),folder="City/ParkedCars")
    a.static_mesh_component.set_material(0,M(paints[i%len(paints)]))
    r=a.get_actor_rotation()
    made.append((a.get_actor_label(),x,y,yaw,r.pitch,r.yaw,r.roll,name))
ue.save_level()
for m in made: print("PARKED",m)
print("COUNT",len(made))
