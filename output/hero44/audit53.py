"""Check native driver telemetry after check50.run has verified the captures."""
import re
from pathlib import Path


BAYS = {"roadster": 6, "sport": 2, "suv": 1, "estate": 18, "night": 6, "cruise": 18}
CAB = "chase cockpit shoulder mirror console forward rear turn throttle brake parked"
CRUISE = "ready pull second third braking reverse halt"


def _fields(line):
    # UE appends units to several numbers, e.g. split=8.781deg.
    return {key: float(value) for key, value in re.findall(r"\b(\w+)=(-?\d+(?:\.\d+)?)", line)}


def check(label, out):
    if label not in BAYS:
        return
    data = (Path(out) / f"{label}.log").read_text(errors="replace")
    bay, cruise = BAYS[label], label == "cruise"

    def require(ok, message):
        if not ok:
            raise ValueError(f"{label} {message}")

    def one(prefix):
        lines = re.findall(re.escape(prefix) + r".*", data)
        require(len(lines) == 1, f"expected one {prefix} record, found {len(lines)}")
        return _fields(lines[0])

    drive = (CRUISE if cruise else CAB).split()
    expected = ["kerb", "latch", "seat", "close", *drive, "release", "landing", "resume"]
    rows = re.findall(r"Wheel53 frame=(\w+) (.*)", data)
    require([name for name, _ in rows] == expected, "missing, repeated or out-of-order driver frames")
    frames = {name: _fields(line) for name, line in rows}
    ticks = [f["t"] for f in frames.values()]
    require(ticks == sorted(set(ticks)), "driver frames did not advance")
    modes = [0, 2, 2, 2] + [3] * len(drive) + [5, 5, 0]
    for name, mode in zip(expected, modes):
        f = frames[name]
        require(f["mode"] == mode, f"wrong driving mode at {name}")
        if mode in (0, 3):
            require(abs(f["door"]) < 1, f"open door at {name}")
    door = {name: f["door"] for name, f in frames.items()}
    require(5 < door["latch"] < door["seat"] > door["close"] > 5 and door["seat"] > 45,
            "entry door did not open and start closing")
    require(door["release"] > 45 and abs(door["landing"]) < 2, "exit door did not cycle")
    require(abs(frames[drive[-1]]["v"]) < 1 and frames["release"]["gear"] == 0,
            "driver left before parking")
    require(re.search(r"Drive37 landed .*pawn collision 1\b", data), "pawn collision not restored")
    actor, result = one("Align53 resume "), one("Wheel53 PASS ")
    require(frames["resume"]["hidden"] == 0 and actor["visible"] == actor["rendered"] == 1,
            "pedestrian invisible after leaving car")
    require(result["bay"] == bay and result["classic"] == 0 and result["walk"] >= 30 and
            result["entered"] == result["exited"] == result["enabled"] == 1, "failed return to walking")

    park = one("Chassis53 park ")
    require(park["bay"] == bay and park["contacts"] == 0 and "Chassis53 contact " not in data,
            "unexpected vehicle or impact")
    require(park["supportError"] < 1 and 0 < park["grip"] <= 9.551, "wheel support or grip limit")
    samples = [_fields(line) for line in re.findall(r"Chassis53 t=.*", data)]
    require(samples and abs(samples[-1]["odometer"] - park["trip"]) < .02, "missing final wheel trace")
    # At full lock the inside front wheel steers further, and the outside
    # wheels cover longer arcs. Bay 18 pulls right, the other routes pull left.
    turn = max(samples, key=lambda s: s["right"] - s["left"])
    sign = 1 if bay == 18 else -1
    split = turn["right"] - turn["left"]
    require(5 < split <= park["split"] + .01 and sign * turn["rack"] > 20 and
            turn["left"] < turn["rack"] < turn["right"], "incorrect Ackermann steering")
    require(sign * (turn["fl"] - turn["fr"]) > .01 and sign * (turn["rl"] - turn["rr"]) > .01,
            "inner and outer wheels did not travel different distances")

    if cruise:
        route = one("Cruise53 braking=")
        require(route["third"] == 1 and [frames[n]["gear"] for n in ("pull", "second", "third")] == [1, 2, 3],
                "missing automatic upshift")
        require(0 < route["braking"] <= 25 and frames["braking"]["a"] < -5 and
                any(s["v"] == 0 and s["odometer"] > frames["braking"]["trip"] and s["gear"] == 1
                    for s in samples), "did not brake to a stop before reversing")
        require(2.32 <= route["reverse"] <= 4.5 and frames["reverse"]["gear"] == -1 and
                frames["reverse"]["v"] <= -100, "reverse gear or distance")
    else:
        require(frames["throttle"]["a"] > 0 and frames["brake"]["a"] < -5, "pedal response")
        for name in drive:
            require(frames[name]["first"] == int(name not in ("chase", "rear", "parked")),
                    f"wrong camera at {name}")
        require(one("Gauges53 mounted ")["bay"] == bay, "dashboard mounted in wrong car")
        require(re.search(r"Mirror53 sampler=\S+ centre=\d+x\d+ wings=\d+x\d+", data),
                "missing mirror targets")
        batches = [_fields(line) for line in re.findall(r"Mirror53 exposures .*", data)]
        for mirror in ("centre", "left", "right"):
            require(any(b[mirror] > 0 for b in batches), f"{mirror} mirror never refreshed")
    print(f"  {len(frames)} frames, {park['trip']:.2f} m, {split:.2f}° sampled steering split, walk restored")
