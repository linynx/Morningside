"""Rebuild the local CC0 scan library. Run from project root only to refresh assets."""

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageStat

base = Path("data/pbr")
cache = Path("references/golden")
base.mkdir(parents=True, exist_ok=True)
cache.mkdir(parents=True, exist_ok=True)
sources = {
    "brick": ("red_brick", 1.4),
    "limestone": ("sandstone_blocks_04", 3),
    "pavers": ("red_brick_pavers", 1.8),
    "grass": ("leafy_grass", 2),
    "concrete": ("concrete_floor_01", 2),
    "asphalt": ("asphalt_01", 2.08),
    "wood": ("wood_table", 1),
    "bark": ("bark_platanus", 1.5),
    "marble": ("marble_01", 1.5),
    "sky": ("qwantani_late_afternoon_puresky", 0),
    "clouds": ("evening_road_01_puresky", 0),
}


def fetch(url, path, checksum=None):
    def valid(p):
        return (
            p.exists()
            and p.stat().st_size
            and (not checksum or hashlib.md5(p.read_bytes()).hexdigest() == checksum)
        )

    if valid(path):
        return
    tmp = path.with_suffix(path.suffix + ".part")
    subprocess.run(
        [
            "curl",
            "-fsSL",
            "--retry",
            "3",
            "--max-time",
            "100",
            "-A",
            "Morningside-3D/1.0",
            url,
            "-o",
            str(tmp),
        ],
        check=True,
    )
    if not valid(tmp):
        raise ValueError(path)
    tmp.replace(path)


def source(k):
    slug, meters = sources[k]
    info = cache / (slug + ".json")
    fetch("https://api.polyhaven.com/files/" + slug, info)
    tree = json.loads(info.read_bytes())
    record = {
        "id": slug,
        "url": "https://polyhaven.com/a/" + slug,
        "repeat_m": meters,
        "files": {},
    }
    if not meters:
        fmt, res = "hdr", "4k"
        maps = {"": "hdri"}
    else:
        fmt = "jpg"
        res = (
            "2k" if k in ["brick", "pavers", "limestone", "concrete", "grass"] else "1k"
        )
        maps = {"_color": "Diffuse", "_normal": "nor_gl", "_roughness": "Rough"}
    for suffix, t in maps.items():
        obj = tree[t][res][fmt]
        path = base / (k + suffix + "." + fmt)
        fetch(obj["url"], path, obj["md5"])
        record["files"][path.name] = obj
        if suffix == "_color":
            with Image.open(path) as img:
                record["rgb"] = [round(v) for v in ImageStat.Stat(img).mean]
    print(k, record.get("rgb", ""), flush=True)
    return record


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        records = dict(zip(sources, pool.map(source, sources)))
    (base / "sources.json").write_text(json.dumps(records, indent=2) + "\n")
