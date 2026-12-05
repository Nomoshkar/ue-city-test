"""List gameplay-volume actors (boundaries, kill volumes, triggers)."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    folder = a.get_folder_path() if hasattr(a, "get_folder_path") else ""
    if "Gameplay" not in str(folder):
        continue
    cls = a.get_class().get_name()
    label = a.get_actor_label()
    loc = a.get_actor_location()
    comps = a.get_components_by_class(unreal.BrushComponent)
    size = None
    if comps:
        b = comps[0].bounds
        o, e = b.origin, b.box_extent
        size = (round(e.x * 2), round(e.y * 2), round(e.z * 2))
        loc = o
    print("ACT", label, "|", cls, "| loc", round(loc.x), round(loc.y), round(loc.z),
          "| size", size, "| actor_scale", a.get_actor_scale3d())
