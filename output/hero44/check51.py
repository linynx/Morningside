"""Exercise both sides of 116 St and the playable link with Cathedral Parkway."""
import argparse
import json
import re
import struct

import check50 as common

OUT = common.ROOT / "output/college51"
TESTS = {
    "views": (1792, "-College51", "College51 views=40",
              "college gate northwest reid southwest brooks metro campus rexor ice cross barnard portico earl "
              "sulzberger station horizon quad corner store avenue sidewalk columbia island median dusk evening "
              "lamps night entry garden steps lerner way bus stand west transfer shelter walker"),
    "hall": (1088, "-Subway48 -Walk51 -RideHUD", r"Walk51 PASS shops=0 legs=14 .*air=0",
             "station quad reid tower iron court foot landing leave barnard earl stair half upper northmall crossing"),
    "shops": (1088, "-Subway48 -Walk51 -Shops51 -RideHUD", r"Walk51 PASS shops=1 legs=11 .*air=0",
              "lamp main stop exit gates doors bookstore back lerner enter walk"),
    "inside": (1792, "", "Survey48 completed 20 views",
               "columbia steps lower rotors mezzanine wayfinding cab stairs uptown wall tablet local tracks "
               "downtown express south exit barnard 115 night"),
    **{k: common.TESTS[k] for k in ("stairs", "trip", "back", "walk")},
}


def verify_signals(data):
    marks = {("116", "1"): -2002, ("116", "-1"): 1527, ("117", "1"): 9157, ("117", "-1"): 11403}
    waiting, released, passed = set(), set(), set()
    count = 0
    for action, street, car, sign, pos, phase, lane in re.findall(
        r"Traffic51 (pass|stop|go) st=(11[67]) J=(\d+) S=(-?1) N=(-?[\d.]+) phase=([\d.]+) lane=(\w+)", data
    ):
        key, t = (street, sign, lane, car), float(phase)
        if abs(float(pos) - marks[street, sign]) > 1:
            raise ValueError(f"{key} missed stop line at {pos}")
        if action == "pass":
            if t >= 31 or key in waiting:
                raise ValueError(f"{key} crossed at {t}")
            count += 1
            passed.add(key[:3])
        elif action == "stop":
            if t < 28 or key in waiting:
                raise ValueError(f"{key} stopped out of phase at {t}")
            waiting.add(key)
        else:
            if t >= 28 or key not in waiting:
                raise ValueError(f"{key} released out of phase at {t}")
            waiting.remove(key)
            released.add(key[:3])
    expected = {(st, s, lane) for st, s in marks for lane in ("through", "loop")}
    if released != expected or passed != expected:
        raise ValueError(f"Missing releases {expected-released}, passages {expected-passed}")
    print(f"  116 and 117 St, {count} vehicle passages, {len(released)} lane/direction combinations stopped and resumed")


def verify_block(label):
    data = (OUT / (label + ".log")).read_text(errors="replace")
    for header in [
        "Gates51 removed=90 groups=185 faces=493426 solid=194647",
        "fronts=794 new=97823",
        "Barnard51 halls=4 tower=17",
        "College51 removed north=9604 south=3156",
        "Signals51 masts=10 luminaire=6 roadway=10 walk=14 cycle=60",
        "Mall50 upgraded trees=37 crowns=888",
        "College51 walkers=20 loops=4 crossing=2",
    ]:
        if header not in data:
            raise ValueError(f"{label}: missing {header}")
    if label not in ("hall", "shops"):
        return
    paths = re.findall(r"Path51 route=(\d+) samples=(\d+) contacts=(\d+) missing=(\d+)", data)
    if ([int(p[0]) for p in paths] != [7, 8, 9, 10]
            or any(int(n) < 500 or int(bad) or int(missed) for _, n, bad, missed in paths)):
        raise ValueError(f"Sidewalk probes {paths}")
    print(f"  {sum(int(n) for _, n, _, _ in paths)} sidewalk samples supported and clear")
    legs = re.findall(r"Walk51 reached=(\w+) phase=", data)
    expected = TESTS[label][-1].split()
    if legs != (expected[:-2] if label == "hall" else expected):
        raise ValueError(f"Unexpected route {legs}")
    directions = set()
    for direction, t in re.findall(r"Walk51 median dir=(-?1) phase=([\d.]+)", data):
        if not 32 <= float(t) < 56:
            raise ValueError(f"Walker {direction} in median at {t}")
        directions.add(int(direction))
    if directions != {1, -1}:
        raise ValueError("Missing crosswalk traversal")
    if label == "hall":
        lights = re.findall(r"Walk51 begin=\d+ signal=(11[67]) phase=([\d.]+)", data)
        if [s for s, _ in lights] != ["116", "117"] or any(not 32 <= float(t) <= 35 for _, t in lights):
            raise ValueError(f"Wrong player crossing time {lights}")
        verify_signals(data)


def verify_gallery():
    # The older screenshots are kept locally. A new checkout can still
    # generate all current shots and use the gallery without a prior render.
    body = (OUT / "index.html").read_text().split("const sections=", 1)[1]
    sections, _ = json.JSONDecoder().raw_decode(body.lstrip())
    frames = pairs = missing = 0
    for _, folder, items in sections:
        for item in items.split("|"):
            name = item.split(" ", 1)[0]
            image = OUT / ("views" if folder == "compare" else folder) / (name + ".png")
            if not image.resolve().is_relative_to(OUT) or not image.is_file():
                raise ValueError(f"Missing gallery frame {image}")
            frames += 1
            if folder != "compare":
                continue
            before = OUT / "before" / image.name
            if not before.exists():
                missing += 1
                continue
            with before.open("rb") as stream:
                header = stream.read(24)
            if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", header[16:24]) != (1280, 800):
                raise ValueError(f"Check comparison frame {before}")
            pairs += 1
    print(f"gallery  {frames} frames, {pairs} comparisons, {missing} prior frames unavailable")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("routes", nargs="*", help=", ".join(TESTS))
    args = parser.parse_args()
    common.OUT = OUT
    common.TESTS = TESTS
    for name in args.routes or TESTS:
        if name not in TESTS:
            parser.error(f"Unknown test {name}")
        common.run(name, args.verify_only)
        verify_block(name)
    if not args.routes:
        verify_gallery()
