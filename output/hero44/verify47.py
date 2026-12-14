"""Read UE gameplay captures and verify mesh loading, contact probes and camera pairing."""
from pathlib import Path
import json
import hashlib
import re
import numpy as np
from PIL import Image

base = Path(__file__).resolve().parents[1]/"field47"
names = ("lawn lawnLow turf path bench field south butler entry colonnade order around "
         "return sundial bronze pedestal above dusk evening").split()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def log(name):
    data = (base/(name+".log")).read_text(errors="replace")
    for token in ("fatal error", "failed to compile material", "default material will be used",
                  "ensure condition failed", "logtemp: error:", "failed to load '/game/field47"):
        check(token not in data.lower(), name+" log contains "+token)
    if name == "before":
        check("-Classic47" in data and "Field47 ready" not in data, "baseline flags")
    else:
        for key in ("Field47 ready seats=8 top=16 retired=264", "Turf47 facets=4412 cells=1052",
                    "Hedge47 beds=4", "Butler47 lawn reflection sampled", "Turf47 streaming active=",
                    "north blocks=404 clear bays=15", "Dial47 bronze=24 plates=2 letters=96"):
            check(key in data, name+" missing "+key)
    return data


def frame(group, key, resolution):
    src = base/group/(key+".png")
    with Image.open(src) as im:
        check(im.size == resolution and im.format == "PNG", str(src))
        rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
        check(rgb.std() > 7, "flat capture "+key)
        if group == "south" and key == "lawn":
            # Warm-up failures have produced the engine checker on the center lawn.
            area = rgb[650:815,665:775]
            check((area[:,:,1]-area[:,:,0]).mean() > 9, "unshaded Butler Lawn")
    return hashlib.sha256(src.read_bytes()).hexdigest()


def survey(group):
    text = log(group)
    views = re.findall(r"Survey46 frame=(\d+) index=(\d+) view=(\w+) hour=([\d.]+)",text)
    check([r[2] for r in views] == names and "Survey46 completed 19 views" in text, group+" cameras")
    return views, {name:frame(group, name, (1440,900)) for name in names}


def verify():
    control = json.loads((base/"control.json").read_text())
    check(control["seating_m"]["fit"]["count"] == 8 and
          abs(control["native_lawns"]["plan_m2"] - 5945.39) < .01, "source plan")
    v0, a = survey("before")
    v1, b = survey("south")
    check(v0==v1 and all(a[k]!=b[k] for k in names), "camera, time or duplicate capture")
    text = log("seats")
    for i in range(8):
        phases = re.findall(fr"Seat47 bench={i} f=\d+ stage=(\d+)",text)
        check(phases==list("123450"), f"bench {i} phases {phases}")
    check(len(re.findall(r"Seat47 seated bench=",text))==8, "dwell")
    metrics = re.search(r"Seat47 results contacts=(\d+) top=([\d.]+) foot=([\d.]+) "
                        r"drift=([\d.]+) pelvis=([\d.]+) frameTravel=([\d.]+) exit=([\d.]+)",text)
    check(metrics and "Seat47 PASS benches=8 steps=5 view=1" in text, "seat round trips")
    measured = list(map(float,metrics.groups()))
    count, height, shoe, slip, hip, travel, walk = measured
    check(count>=125 and height<=.25 and shoe<=.55 and slip<=.4 and hip<=1. and
          travel<=12 and walk>=392, "contact tolerance")
    keys = [f"s{i}-rest" for i in range(8)] + ["s0-"+k for k in
            ("approach","brace","lower","profile","rise","view","hands")] + ["s1-brace","s1-lower","s1-rise"]
    rest = {k:frame("seats", k, (1280,800)) for k in keys}
    check(len(set(rest.values()))==len(rest), "duplicate seated photograph")
    result = {"views":v1, "before":a, "south":b, "seats":rest, "seat_count":8,
              "contact_samples":int(count),"max_top_error_cm":height, "max_shoe_probe_gap_cm":shoe,
              "max_heel_drift_cm":slip, "max_hip_target_error_cm":hip,
              "max_pelvis_step_cm":travel,"total_walk_away_cm":walk}
    (base/"verified.json").write_text(json.dumps(result, indent=2)+"\n")
    print(f"{len(v1)} camera pairs, 8 seat cycles, {len(rest)} interaction captures, {int(count)} contact samples.")
    print("Joint and geometry checks do not certify fabric fit or a physical survey.")


if __name__ == "__main__":
    verify()
