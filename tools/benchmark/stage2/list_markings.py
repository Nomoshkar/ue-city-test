"""List every StaticMeshActor with its mesh name to locate road markings."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows = []
for a in EAS.get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    comp = a.static_mesh_component
    mesh = comp.get_editor_property("static_mesh")
    rows.append((a.get_actor_label(), a.get_folder_path() if hasattr(a, "get_folder_path") else "",
                 mesh.get_name() if mesh else "?"))
for label, folder, mesh in sorted(rows, key=lambda r: r[2]):
    if any(k in mesh.lower() for k in ("paint", "stripe", "cross", "arrow", "mark", "line", "decal")):
        print(folder, "|", label, "|", mesh)
print("TOTAL", len(rows))
