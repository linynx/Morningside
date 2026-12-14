"""Check the native captures, shared geometric inputs and round-trip door traces."""
from pathlib import Path
import hashlib
import json
import re

from PIL import Image, ImageStat

root = Path(__file__).resolve().parents[1] / "plaza46"
views = ("spawn front bond dedication doors sprig cherry steps wing garden portico frieze walk "
         "terrace axis overlook afternoon evening night columns lamps").split()


def check(what, reason):
    if not what:
        raise ValueError(reason)


def log(name):
    s = (root / f"{name}.log").read_text(errors="replace")
    for bad in ("failed to compile material", "default material will be used", "fatal error",
                "logtemp: error:", "ensure condition failed", "failed to load '/game/plaza46"):
        check(bad not in s.lower(), f"{name} contains {bad}")
    if name != "legacy":
        for mark in ("risers=739 bevels=739 treads=739", "Plaza46 inward stringer faces=20",
                     "Plaza46 McKim inlay triangles=", "Plaza46 sky registered",
                     "Garden46 trees=432 anchors=6251", "lowFans=12700 shoots=2302",
                     "mature=36 lateralTwigs=", "LowDoor46 paired leaves=2 faces=784 pulls=4",
                     "Plaza46 clocked lights=17"):
            check(mark in s, f"{name} missing {mark}")
    else:
        check("-Classic46" in s and "Plaza46 sky registered" not in s, "expected baseline")
    return s


def capture(run, view):
    path = root / run / f"{view}.png"
    with Image.open(path) as im:
        im.load()
        check(im.format == "PNG" and im.width >= 1280 and im.height >= 800, str(path))
        values = ImageStat.Stat(im).stddev
        check(max(values[:3]) > 4., f"empty capture {path}")
        return {"size": list(im.size), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def survey(run):
    s = log(run)
    shots = re.findall(r"Survey46 frame=(\d+) index=(\d+) view=(\w+) hour=([\d.]+)", s)
    check([v[2] for v in shots] == views and "Survey46 completed 21 views" in s, run)
    return shots, {k: capture(run, k) for k in views}


def main():
    base, a = survey("legacy")
    active, b = survey("sky")
    check(base == active, "mismatched capture sequence or lighting time")
    for k in views:
        check(a[k]["size"] == b[k]["size"] and a[k]["sha256"] != b[k]["sha256"], k)
    doors = log("entrance")
    check(re.findall(r"CheckDoors46 closed stage=(\d+)", doors) == ["0", "3", "5"], "door closure")
    check(re.findall(r"CheckDoors46 crossing=(\d+)", doors) == ["1", "2"], "door travel")
    samples = re.search(r"CheckDoors46 PASS crossings=2 closed=3 hold=1 photos=4 frames=(\d+) "
                        r"probes=(\d+) movingFrames=(\d+) gapCm=([\d.]+) peakSyncErrorCm=([\d.]+)", doors)
    check(samples, "missing round trip")
    frames, probes, moving, width, error = map(float, samples.groups())
    check(probes == 2*frames and moving > 8 and width > 350 and error <= .5, "door contact")
    images = {k: capture("entrance", k) for k in ("closed", "swing", "threshold", "return")}
    check(len(set(x["sha256"] for x in images.values())) == 4, "duplicate door capture")
    summary = dict(views=active, legacy=a, current=b, door=images,
                   probes=int(probes), min_clearance_cm=width, peak_collider_error_cm=error)
    (root / "verified.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(f"Checked {len(active)} matched views and {len(images)} door views. {int(probes)} door probes.")
    print("Image hashes verify file identity. Geometry accuracy and image quality still need human review.")


if __name__ == "__main__":
    main()
