"""Inspect the Stage 1 road base actor, mesh, materials and bounds."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
for a in EAS.get_all_level_actors():
    if a.get_actor_label() in ("ROAD_Base", "SIDEWALK_NW", "CURB_NW_S"):
        comp = a.static_mesh_component
        mesh = comp.get_editor_property("static_mesh")
        print("ACTOR", a.get_actor_label(), "loc", a.get_actor_location(),
              "scale", a.get_actor_scale3d(),
              "mesh", mesh.get_name() if mesh else None)
        if mesh:
            b = mesh.get_bounds()
            print("  mesh origin", b.origin, "extent", b.box_extent,
                  "materials", [m.get_name() if m else None for m in
                                (sm.get_editor_property("material_interface")
                                 for sm in mesh.get_editor_property("static_materials"))])
        for i in range(4):
            mat = comp.get_material(i)
            if mat:
                print("  comp mat", i, mat.get_path_name())
