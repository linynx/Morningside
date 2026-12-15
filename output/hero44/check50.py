"""Run or audit the Broadway street, player and rail tests on an assembled Mac build."""
import argparse
import os
import re
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/broadway50"
TESTS = {
    "views": (1792, "-Avenue50", "Avenue50 views=23",
              "westside parkway gate market hmart south median corner shelter bay cross bus street "
              "aerial top mall north cathedral campus college dusk night neon"),
    "walk": (1280, "-Walk50 -Cathedral49 -RideHUD", r"Crossing50 PASS corners=10 .*air=0",
             "produce northeast southeast island southwest northwest downtown barnes across return headingwest eastbound"),
    "rest": (1152, "-Rest50 -Cathedral49", "Rest50 PASS benches=26 boarded=26",
             "restSouth restNorth rest111 rest116"),
    "down": (1152, "-Drive50", "Drive50 PASS up=0 .*brake=1", "approach junction"),
    "up": (1152, "-Drive50 -Uptown50", "Drive50 PASS up=1 .*brake=1", "approach junction"),
    "stairs": (960, "-Walk48", "Station48 PASS", "entrance descent entry flight arrival climb out"),
    "trip": (960, "-Subway48 -Hold49", "Ride49 PASS dir=-1 .*air=0 .*hold=1 street=1",
             "stairs waiting inside crossing destination exit street held"),
    "back": (960, "-North49 -Cathedral49 -EndHold49 -SouthEast49", "Ride49 PASS dir=1 .*air=0 .*street=1",
             "stairs inside crossing destination exit street clear"),
}


def verify_traffic(log):
    waiting, released = set(), set()
    passes = 0
    for action, vehicle, direction, pos, phase in re.findall(
        r"Traffic50 (pass|stop|go) J=(\d+) S=(-?1) (?:N=(-?[\d.]+) )?phase=([\d.]+)", log
    ):
        key, t = (vehicle, direction), float(phase)
        if action == "pass":
            if t >= 31:
                raise ValueError(f"{key} crossed on red at {t}")
            passes += 1
        elif action == "stop":
            if t < 28 or abs(float(pos) - (-50873 if direction == "1" else -47227)) > 1.5:
                raise ValueError(f"{key} stop line or time {t} at {pos}")
            waiting.add(key)
        else:
            if t >= 28 or key not in waiting:
                raise ValueError(f"{key} released out of sequence at {t}")
            waiting.remove(key)
            released.add(direction)
    if released != {"1", "-1"} or not passes:
        raise ValueError("Missing stop and release on both carriageways")
    print(f"  {passes} crossings, both directions stopped and restarted")


def run(label, verify):
    width, flags, expect, images = TESTS[label]
    height = width * 5 // 8
    directory, logfile = OUT / label, OUT / (label + ".log")
    if not verify:
        directory.mkdir(parents=True, exist_ok=True)
        mode = "Survey48" if label in {"stairs", "inside"} else "Ride49"
        env = dict(os.environ, UE_WIDTH=str(width), UE_HEIGHT=str(height), HERO_HOUR="14.67", HERO_START="1")
        with logfile.open("wb") as log:
            subprocess.run([
                "./Play Hero.command", "-unattended", "-noanalytics", "-stdout", "-FullStdOutLogOutput",
                "-nosound", "-benchmark", "-fps=30", "-RenderOffscreen", "-ForceRes", "-Freeze39",
                "-CampusClean", "-RailSurvey", "-Traffic50", f"-{mode}={directory}",
                f"-abslog={OUT / label}-native.log", *flags.split(),
            ], check=True, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    data = logfile.read_text(errors="replace")
    bad = re.search(r"(?im)^.*(?:failed to compile material|fatal error|ensure condition failed|"
                    r"LogTemp: Error:|default material will be used|Ride49 FAIL|Station48 FAIL).*$", data)
    if bad:
        raise ValueError(f"{label} {bad[0]}")
    for check in [
        r"Broadway50 grade=[1-9]\d+ fronts=794 new=(?:87285|97823)\b",
        "Signals50 masts=7 luminaire=5 roadway=8 walk=12 cycle=60",
        r"Mall50 upgraded trees=(?:21 crowns=504|37 crowns=888)\b",
        r"Traffic50 legacy=46 through=46 parked=21 .*road=12738/12738",
        "Broadway50 walkers=20 loops=4 rigs=6",
        expect,
    ]:
        match = re.search(check + r".*", data)
        if not match:
            raise ValueError(f"{label} missing {check}")
    print(f"{label}  {match[0]}")
    for image in images.split():
        frame = directory / (image + ".png")
        with frame.open("rb") as stream:
            packet = stream.read(24)
        if (packet[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", packet[16:24]) != (width, height)
                or f'Tracing Screenshot "{image}"' not in data or frame.stat().st_size < 16000):
            raise ValueError(f"{frame} capture mismatch")
    if label == "walk":
        phases = re.findall(r"Crossing50 start=(\d+) signal=(-?\d) phase=([\d.]+)", data)
        if [int(entry[0]) for entry in phases] != list(range(10)):
            raise ValueError("Incomplete circuit")
        for index, direction, seconds in phases:
            if (direction == "0" and float(seconds) > 10) or (direction == "1" and not 32 <= float(seconds) <= 37):
                raise ValueError(f"Walked against light at {index}")
        verify_traffic(data)
    if label == "rest" and list(map(int, re.findall(r"Rest50 id=(\d+)", data))) != list(range(26)):
        raise ValueError("Incomplete bench test")
    if label == "back" and "Ride49 destination held" not in data:
        raise ValueError("Return train did not wait at the destination")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("routes", nargs="*", help=", ".join(TESTS))
    args = parser.parse_args()
    for name in args.routes or TESTS:
        if name not in TESTS:
            parser.error(f"Unknown test {name}")
        run(name, args.verify_only)
