"""Print Stage 1 benchmark prop locations to avoid overlapping Stage 2 furniture."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
seen = set()
for a in EAS.get_all_level_actors():
    label = a.get_actor_label()
    if not label.startswith("BENCH_"):
        continue
    if any(k in label for k in ("Bench_A_", "Bench_B_")):
        key = "bench"
    else:
        key = label
    if key in seen:
        continue
    seen.add(key)
    loc = a.get_actor_location()
    print("%-24s %.0f %.0f %.0f" % (label, loc.x, loc.y, loc.z))
