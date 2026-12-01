"""Download CC0 Poly Haven textures for the benchmark road and sidewalk."""
import json
import os
import urllib.request

OUT = r"F:\Projects\Unreal Projects\CitySandbox\SourceAssets\Benchmark\PolyHaven\textures"
ASSETS = {
    "asphalt_02": ["Diffuse", "nor_gl", "Rough", "AO"],
    "concrete_floor_worn_001": ["Diffuse", "nor_gl", "Rough", "AO"],
}


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "CitySandboxBenchmark/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("SKIP", path)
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
    for asset, maps in ASSETS.items():
        data = get_json(f"https://api.polyhaven.com/files/{asset}")
        for m in maps:
            try:
                jpg = data[m]["4k"]["jpg"]
            except Exception as exc:
                print("MAP_MISS", asset, m, exc)
                continue
            name = os.path.basename(jpg["url"])
            download(jpg["url"], os.path.join(OUT, asset, name))
        print("ASSET_DONE", asset)


if __name__ == "__main__":
    main()
