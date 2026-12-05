import json
from pathlib import Path

p = Path(r"F:\Projects\Git\ue-city-test\tools\benchmark\stage3\scalability_presets.json")
d = json.loads(p.read_text(encoding="utf-8"))
for v in d.values():
    cmd = "r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1024"
    if cmd not in v["commands"]:
        v["commands"].insert(0, cmd)
p.write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
for k, v in d.items():
    print(k, v["screen_percentage"], v["commands"][:2])
