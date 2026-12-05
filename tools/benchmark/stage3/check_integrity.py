import hashlib
import json
from pathlib import Path

ROOT = Path(r"F:\Projects\Unreal Projects\CitySandbox")
MAN = Path(r"F:\Projects\Git\ue-city-test\tools\benchmark\asset_manifest.json")
m = json.loads(MAN.read_text(encoding="utf-8"))
checks = [
    ("original", ROOT / r"Content\City\Levels\Lvl_CitySandbox.umap",
     m["stage3"]["validation"]["original_city"]["sha256"]),
    ("stage1", ROOT / r"Content\City\Benchmark\Levels\Lvl_StreetCorner_Benchmark_v4.umap",
     m["stage3"]["validation"]["stage1_benchmark"]["sha256"]),
    ("stage2", ROOT / r"Content\City\Stage2\Levels\Lvl_DowntownBlock_Stage2.umap",
     m["stage3"]["validation"]["stage2_level"]["sha256"]),
    ("stage3", ROOT / r"Content\City\Stage3\Levels\Lvl_DowntownBlock_Stage3.umap",
     m["stage3"]["level_file"]["sha256"]),
]
for name, path, expected in checks:
    actual = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    print("HASH", name, "OK" if actual == expected else "MISMATCH", actual)

actual_ini = hashlib.sha256((ROOT / r"Config\DefaultEngine.ini").read_bytes()).hexdigest().upper()
print("DEFAULT_ENGINE", "OK" if actual_ini == m["stage3"]["validation"]["startup_map"]["default_engine_ini_sha256"] else "MISMATCH")
print("STARTUP_MAP", m["stage3"]["validation"]["startup_map"]["editor_startup_map"])
print("STAGE3_KEYS", sorted(m["stage3"].keys()))
print("ASSETS_ADDED", len(m["stage3"]["assets_added"]))
print("CAPTURE_FILES", len(m["stage3"]["validation"]["captures"]["beauty"]),
      len(m["stage3"]["validation"]["captures"]["gameplay"]))
