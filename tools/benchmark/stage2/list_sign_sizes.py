"""Report sign/lamp/awning mesh bounds so placements can be corrected."""
import json

d = json.load(open(r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\prop_bounds.json", encoding="utf-8"))
for e in d:
    name = e.get("name", "")
    if "Sign" in name or "Lamp_Wall" in name or "Awning" in name or "AC_Window" in name or "Firehose" in name:
        print("%-40s size=%s origin=%s" % (name, [round(v, 1) for v in e.get("size", [])],
                                           [round(v, 1) for v in e.get("origin", [])]))
