"""Check local runtime files or the additional editable character project offline."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
TARGET = BASE / "manifest.json"
RUNTIME = {
    "district": ["output/ue-cathedral36/" + x for x in
                 ("scene.json", "district.dat", "district.dat.deck", "district.dat.cast")],
    "traffic": ["output/ue-drive37/" + x for x in ("driver.dat", "maps.dat", "fleet.dat")],
    "park": ["output/ue-park38/" + x for x in ("forest.dat", "steps.dat")],
    "lighting": ["output/ue-dusk39/close/sync.json"],
    "audio": ["data/audio/quad.wav"],
    **{x: ["output/hero44/Campus/Content/" + x] for x in
       ("District", "Dusk39", "Glen38", "Golden", "MetaHumans", "Movement", "Plaza46", "Field47", "Station48",
        "Broadway50", "College51", "Amsterdam52")},
}
STUDIO = {
    "editable": ["output/hero44/Studio/Content/Hero/MC_Lin.uasset"],
    "presets": ["output/hero44/" + x + ".json" for x in ("Aoi", "Bo", "Aera", "Mateo")],
    "assembly": ["output/hero44/Studio/Content/MetaHumans", "output/hero44/Studio/Content/Movement"],
}
REQUIRED = ("MetaHumans/MC_Lin/BP_MC_Lin.uasset", "MetaHumans/MC_Lin/Grooms/Hair_S_SideSweptFringe_Binding.uasset",
            "Movement/Board43.bin", "Movement/HeroShoes.bin", "Movement/Denim43.bin",
            "Movement/Denim43-LICENSE.txt", "Movement/MI_CampusSleeves.uasset",
            "Movement/M_CampusSleeves.uasset", "Movement/MI_CampusSkinParent0.uasset",
            "Plaza46/M_Mineral46.uasset", "Plaza46/M_Pine46.uasset", "Plaza46/Inlay46.bin",
            "Plaza46/M_Sprig46.uasset", "Plaza46/M_Leaf46.uasset",
            "Plaza46/Sky46.uasset", "Plaza46/M_Air46.uasset",
            "Field47/M_Blade47.uasset", "Field47/M_Lawn47.uasset",
            "Field47/M_Hex47.uasset", "Field47/M_Butler47.uasset",
            "Station48/Letters48.bin", "Station48/M_Station48.uasset",
            "Broadway50/Avenue50.bin", "Broadway50/M_Paving50.uasset", "College51/Gates51.json",
            "Amsterdam52/Shells52.json","Amsterdam52/Avenue52.bin","Amsterdam52/Grade52.bin")


def fingerprint(paths: list[str]) -> dict:
    files = []
    for name in paths:
        root = ROOT / name
        if root.is_dir():
            group = [p for p in root.rglob("*") if p.is_file() and not p.name.startswith(".")]
            if not group:
                raise ValueError(f"Empty directory {name}")
            files.extend(group)
        else:
            files.append(root)
    total = 0
    signature = hashlib.sha256()
    for file in sorted(files, key=lambda p: p.relative_to(ROOT).as_posix()):
        name = file.relative_to(ROOT).as_posix()
        if not file.is_file() or file.resolve() != file or not file.stat().st_size:
            raise ValueError(f"Missing, empty or linked file {name}")
        with file.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").digest()
        total += file.stat().st_size
        signature.update(name.encode() + b"\0" + digest)
    return dict(paths=paths, count=len(files), bytes=total, sha256=signature.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="record all groups after an intentional asset update")
    modes.add_argument("--check", action="store_true", help="compare with the committed manifest (default)")
    parser.add_argument("--studio", action="store_true", help="also verify the editable character and assembly")
    args = parser.parse_args()
    groups = RUNTIME | STUDIO if args.write or args.studio else RUNTIME
    expected = {} if args.write else json.loads(TARGET.read_text())["groups"]
    observed = {}
    errors = []
    for name in REQUIRED:
        if not (BASE / "Campus/Content" / name).is_file():
            errors.append("Missing " + name)
    for name, paths in groups.items():
        try:
            observed[name] = fingerprint(paths)
        except (OSError, ValueError) as error:
            errors.append(str(error))
            continue
        if not args.write and observed[name] != expected.get(name):
            errors.append(f"Changed {name} under {', '.join(paths)}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.write:
        tmp = TARGET.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(dict(version=1, groups=observed), indent=2) + "\n")
        tmp.replace(TARGET)
    print(f"{len(groups)} groups, {sum(x['count'] for x in observed.values())} files verified locally")
    return 0


if __name__ == "__main__":
    sys.exit(main())
