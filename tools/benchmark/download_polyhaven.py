"""Download selected CC0 Poly Haven assets for the benchmark.

Files are downloaded as editable glTF + textures, plus one HDR. This keeps the
raw source outside Unreal until the import step.
"""
import json
import os
import urllib.request

OUT = r"F:\Projects\Unreal Projects\CitySandbox\SourceAssets\Benchmark\PolyHaven"
ASSETS = [
    "fire_hydrant",
    "modular_street_seating",
    "metal_trash_can",
    "street_lamp_01",
    "modular_fire_escape",
    "tree_small_02",
]
HDR = "qwantani_late_afternoon_puresky"


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "CitySandboxBenchmark/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("SKIP", path, os.path.getsize(path))
        return
    print("GET", url)
    req = urllib.request.Request(url, headers={"User-Agent": "CitySandboxBenchmark/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
    print("OK", path, os.path.getsize(path))


def main():
    os.makedirs(OUT, exist_ok=True)
    for asset in ASSETS:
        data = get_json(f"https://api.polyhaven.com/files/{asset}")
        entry = data["gltf"]["4k"]["gltf"]
        root = os.path.join(OUT, asset)
        os.makedirs(root, exist_ok=True)
        gltf_name = os.path.basename(entry["url"])
        download(entry["url"], os.path.join(root, gltf_name))
        for rel, info in entry.get("include", {}).items():
            download(info["url"], os.path.join(root, rel))
        print("ASSET_DONE", asset, "gltf", gltf_name)

    hdr = get_json(f"https://api.polyhaven.com/files/{HDR}")["hdri"]["4k"]["hdr"]
    download(hdr["url"], os.path.join(OUT, "hdri", os.path.basename(hdr["url"])))
    print("HDR_DONE", hdr["url"])


if __name__ == "__main__":
    main()

