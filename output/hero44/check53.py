"""Exercise the real controller from street to driver seat and back."""
import argparse
from array import array
import math
import re
import audit53
import check50 as common
from check52 import TESTS as ROUTES52

OUT = common.ROOT / "output/wheel53"
VIEWS = ("kerb latch seat close chase cockpit shoulder mirror console forward rear "
         "turn throttle brake parked release landing resume")
TESTS = {name: (1280, f"-TraceChassis53 -Wheel53 -Bay53={bay} -RideHUD {flags}", f"Wheel53 PASS bay={bay} entered=1 exited=1", VIEWS)
         for name,bay,flags in [("before",6,"-Classic53"),("roadster",6,"-Audio53"),("estate",18,""),
                                 ("sport",2,""),("suv",1,""),("night",6,"-CabNight53")]}

TESTS["cruise"] = (1280, "-TraceChassis53 -Wheel53 -Bay53=18 -RideHUD -Cruise53",
                   "Wheel53 PASS bay=18 entered=1 exited=1",
                   "kerb latch seat close ready pull second third braking reverse halt release landing resume")
TESTS["contact"] = (1280, "-TraceChassis53 -Wheel53 -Bay53=6 -RideHUD -Contact53",
                    "Contact53 PASS", "kerb latch seat close approach contact recover")
TESTS["curb"] = ROUTES52["drive"]

def audio():
    """Check export duration, sample peaks and independent horn components."""
    samples = array('h')
    samples.frombytes((OUT / "roadster/drive.pcm").read_bytes())
    log = (OUT / "roadster.log").read_text(errors="replace")
    total = int(re.search(r"stereo audio frames (\d+)", log)[1])
    start = int(re.search(r"Wheel53 frame=chase t=(\d+)", log)[1]) - 43
    if total != len(samples) // 2 or total < (start + 300) * 1600 or max(map(abs,samples)) >= 32766:
        raise ValueError("Incomplete or clipped drive recording")

    def amplitude(frequency, first, last):
        win = samples[(start+first)*3200:(start+last)*3200:2]
        step = math.tau * frequency / 48000
        return 2 * abs(sum(v * complex(math.cos(step*i), math.sin(step*i))
                           for i, v in enumerate(win))) / len(win)

    for hz in (405,491):
        if amplitude(hz, 13, 22) < max(750, amplitude(hz, 26, 36)*5):
            raise ValueError(f"Missing horn event at {hz} Hz")
    print(f"  48 kHz stereo: {total/48000:.2f} s, no clipping, both horn tones present")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only",action="store_true")
    parser.add_argument("passes",nargs="*",help=", ".join(TESTS))
    args=parser.parse_args()
    common.OUT=OUT
    common.TESTS=TESTS
    for task in args.passes or TESTS:
        if task not in TESTS: parser.error("Unknown pass: "+task)
        common.run(task,args.verify_only)
        audit53.check(task, OUT)
        if task=="contact":
            if (OUT / "contact.log").read_text(errors="replace").count("Chassis53 contact bay=") != 1:
                raise ValueError("Expected a single impact while holding the accelerator")
        if task=="roadster":
            audio()
