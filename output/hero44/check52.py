"""Run and audit the Amsterdam/W 114 St routes, vehicle, lights and paired cameras."""
import argparse
import json
import re

import check50 as common

OUT = common.ROOT / "output/sinai52"
FRAMES = "avenue sign cross bridge walk glass entrance east side amsterdam west court tower roofs end dusk night portal clark westwing gap"
TESTS = {
    "before": (1344, "-Views52 -Classic52", "Views52 completed=21", FRAMES),
    "street": (1088, "-Hospital52 -Walk52 -RideHUD", "Walk52 PASS legs=13 .*air=0",
               "corner west south across clark clinic research pavilion return north span main door"),
    "drive": (1088, "-Hospital52 -Walk52 -Car52 -RideHUD", "Car52 PASS .*air=0 entered=1 exited=1 floor=1",
              "corner westbridge entrance sedan board rolling blocked exit standing"),
    "views": (1344, "-Views52 -WriteStreet52", "Views52 completed=21", FRAMES),
}


def signals(data):
    # N in the game log is the lane coordinate. The eastbound loop uses
    # easting, while the southbound loop uses northing.
    lines = {"1": (11165, 32, 56), "-1": (-15360, 0, 28)}
    waiting, released, passed = set(), set(), set()
    count = 0
    for action, car, sign, pos, phase, lane in re.findall(
        r"Traffic51 (stop|go|pass) st=114 J=(\d+) S=(-?1) N=(-?[\d.]+) phase=([\d.]+) lane=(\w+)", data
    ):
        mark, start, end = lines[sign]
        key, t = (sign, car), float(phase)
        green = start <= t < end
        if lane != "loop" or abs(float(pos) - mark) > 1.:
            raise ValueError(f"Wrong W114 approach or stop line: {key} {lane} {pos}")
        if action == "stop":
            if green or key in waiting:
                raise ValueError(f"Unexpected stop {key} phase {t}")
            waiting.add(key)
        elif action == "go":
            if not green or key not in waiting:
                raise ValueError(f"Unexpected release {key} phase {t}")
            waiting.remove(key)
            released.add(sign)
        else:
            # A committed vehicle can clear the junction on amber.
            if not start <= t < end + 3. or key in waiting:
                raise ValueError(f"Crossed red {key} phase {t}")
            passed.add(sign)
            count += 1
    if released != set(lines) or passed != set(lines):
        raise ValueError(f"Incomplete stop/release record {released}, {passed}")
    print(f"  {count} passages, both approaches stopped and resumed")


def verify_drive(data):
    events = [
        "Drive37 approach bay=18 ", "Drive37 reach ", "Drive37 seated after ",
        "Car52 parked delta=", "Drive37 exit blocked at ", "Car52 retained at obstruction ",
        "Car52 retry delta=", "Drive37 braking complete, safe standing area ",
        "Drive37 landed ", "Car52 PASS ",
    ]
    offsets = [data.find(e) for e in events]
    if offsets != sorted(offsets) or any(data.count(e) != 1 for e in events):
        raise ValueError(f"Missing or repeated vehicle event: {list(zip(events, offsets))}")
    retry = re.search(r"Car52 retry delta=([\d.]+)m N=(-?[\d.]+)", data)
    after = re.search(r"Car52 PASS .* postExit=([\d.]+)cm", data)
    if (not retry or float(retry[1]) < 3.17 or float(retry[2]) > -16610 or
            not after or float(after[1]) < 150 or not re.search(r"Drive37 landed .* pawn collision 1", data)):
        raise ValueError("Failed to clear the kerb, leave the car and walk away")
    print(f"  Exit blocked, advanced {retry[1]} m and walked {after[1]} cm after landing")


def verify_route(label, data):
    probes = re.findall(r"Path51 route=(\d+) samples=(\d+) contacts=(\d+) missing=(\d+)", data)
    if probes != [("11", "1185", "0", "0"), ("12", "1418", "0", "0"), ("13", "597", "0", "0")]:
        raise ValueError(f"Unexpected or obstructed pedestrian routes {probes}")
    markers = re.findall(r"Walk52 (start|reached)=(\w+)(?: dir=(-?\d+))? phase=([\d.]+)", data)
    legs = TESTS[label][-1].split()
    if label == "drive":
        legs = legs[:4]
    if [(event, name) for event, name, _, _ in markers] != [
        (event, name) for name in legs for event in ("start", "reached")
    ]:
        raise ValueError(f"{label} route incomplete: {markers}")
    print(f"  {len(legs)} legs, 3,200 supported sidewalk probes, no contacts")
    if label == "drive":
        verify_drive(data)
        return
    walk = re.search(r"Walk52 PASS legs=13 walked=([\d.]+)m .*door=([\d.]+)cm", data)
    if not walk or not 285 < float(walk[1]) < 290 or not 80 < float(walk[2]) < 115:
        raise ValueError("Route length or closed doorway distance changed")
    crossings = {"west": "1", "south": "-1", "across": "1", "north": "-1"}
    for event, name, direction, phase in markers:
        if event == "start" and direction != crossings.get(name, "0"):
            raise ValueError(f"Unexpected crossing direction {name} {direction}")
        if name in crossings:
            low, high = (32., 56.) if crossings[name] == "1" else (0., 28.)
            if not low <= float(phase) < high:
                raise ValueError(f"Out-of-phase crossing {event} {name} {phase}")
    signals(data)


def verify(label):
    data = (OUT / (label + ".log")).read_text(errors="replace")
    frames = re.findall(r'Tracing Screenshot "(\w+)"', data)
    if frames != TESTS[label][-1].split():
        raise ValueError(f"{label} frame order {frames}")
    if label == "before":
        if "-Classic52" not in data or "Hospital52 retired=" in data or "Grade52 samples=" in data:
            raise ValueError("Comparison did not use the previous streetscape")
    else:
        for header in [
            "Grade52 samples=574 N134=-212.0 N128=-189.0",
            "Trees52 grounded=17 shifted=3 planted=3 sprays=102 beds=22",
            "Amsterdam52 grade=7814 fronts=0 new=53852",
            "Hospital52 retired=17707 faces=166754 grade144=-309.0",
            "Signals52 Amsterdam W114 masts=4 crooks=2 roadway=6 walk=8 cycle=60",
            "Fleet52 standing=9 driveable=19",
            "113th fleet 19 cars, 3730746 triangles, 19 clear, 76 independent wheels",
            "Hospital52 walkers=14 loops=3",
        ]:
            if header not in data:
                raise ValueError(f"{label} missing {header}")
    if label in ("drive", "street"):
        verify_route(label, data)
    else:
        if label == "views" and not re.search(r"WriteStreet52 faces=[1-9]\d+", data):
            raise ValueError("No web street geometry exported")
        shots = re.findall(r"View52 shot=(\w+) eye=(.+)", data)
        if [key for key, _ in shots] != FRAMES.split():
            raise ValueError(f"{label} missing camera traces")
        return shots


def gallery():
    html = (OUT / "index.html").read_text()
    sections, _ = json.JSONDecoder().raw_decode(html.split("const sections=", 1)[1].lstrip())
    expected = {(d, n) for d in ("views", "street", "drive") for n in TESTS[d][-1].split()}
    files = [(d, item.split(" ", 1)[0]) for _, d, items in sections for item in items.split("|")]
    if set(files) != expected or len(files) != len(expected):
        raise ValueError(f"Missing, extra or duplicate gallery entries: {set(files) ^ expected}")
    print(f"gallery  {len(files)} images with {len(FRAMES.split())} matching before/after views")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("passes", nargs="*", help=", ".join(TESTS))
    args = parser.parse_args()
    common.OUT = OUT
    common.TESTS = TESTS
    shots = {}
    for task in args.passes or TESTS:
        if task not in TESTS:
            parser.error("Unknown pass: " + task)
        common.run(task, args.verify_only)
        shots[task] = verify(task)
    if "before" in shots and "views" in shots and shots["before"] != shots["views"]:
        raise ValueError("Camera, lens or time differs between versions")
    if not args.passes:
        gallery()
