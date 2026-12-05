import unreal
world = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
    if a.get_actor_label().startswith("S3_Traffic_"):
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        mesh = comp.get_editor_property("static_mesh")
        print("CAR", a.get_actor_label(), "mesh", mesh.get_name() if mesh else None,
              "lods", mesh.get_num_lods() if mesh else None,
              "forced", comp.get_editor_property("forced_lod_model") if hasattr(comp, "forced_lod_model") else "?")
        try:
            comp.set_editor_property("forced_lod_model", 2)
            print("  SET_LOD2")
        except Exception as exc:
            print("  LODERR", repr(exc))
        try:
            comp.set_cast_shadow(False)
        except Exception:
            pass
        try:
            comp.set_cull_distance(9000.0)
        except Exception:
            pass
print("DONE")
