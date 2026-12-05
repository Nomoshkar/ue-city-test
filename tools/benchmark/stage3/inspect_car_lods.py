import unreal
w = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    label = a.get_actor_label()
    if label.startswith("S3_Traffic_"):
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        mesh = comp.get_editor_property("static_mesh")
        print("CAR", label, "lods", mesh.get_num_lods() if mesh else None,
              "forced", comp.get_editor_property("forced_lod_model"))
    if label.startswith("S3_Ped_"):
        print("PED", label, a.get_actor_location())
