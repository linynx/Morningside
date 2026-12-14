"""Check the source checkout offline. No editor, game assets or cloud account required."""
import json
from pathlib import Path
import subprocess as sp
import sys

root = Path(__file__).resolve().parent
tracked = sp.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
sources = [root / p for p in tracked if p]
if not sources:
    sys.exit("Run from a Git checkout with the sources in the index.")
for p in sources:
    if p.is_symlink() or not p.is_file() or p.stat().st_size > 512 * 1024:
        sys.exit(f"Unexpected file or size {p.relative_to(root)}")
    text = p.read_text(encoding="utf-8")
    if p.suffix == ".py":
        compile(text, str(p), "exec")
    if p.suffix in (".json", ".uproject"):
        json.loads(text)
    if p.suffix == ".mjs":
        sp.run(["node", "--check", str(p)], check=True)
    if p.suffix == ".command":
        sp.run(["bash", "-n", str(p)], check=True)
        if not (p.stat().st_mode & 0o111):
            sys.exit(f"Missing executable permission {p.name}")
    if set(p.relative_to(root).parts) & {"Saved", "Intermediate", ".sites-checkout", "Content", "Binaries"}:
        sys.exit(f"Generated content in source tree {p.relative_to(root)}")
project = root / "output/hero44"
launch = (root / "Play Hero.command").read_text()
descriptor = json.loads((project / "Campus/Morningside.uproject").read_text())
if "MC_Lin/BP_MC_Lin" not in launch or descriptor["EngineAssociation"] != "5.8":
    sys.exit("Review character and engine version in the launcher.")
if not (project / "Campus/Source/Morningside/Visitor.cpp").is_file():
    sys.exit("Missing runtime module.")
manifest = json.loads((project / "manifest.json").read_text())
for name, group in manifest["groups"].items():
    if len(bytes.fromhex(group["sha256"])) != 32 or min(group["count"], group["bytes"]) <= 0:
        sys.exit(f"Invalid asset record {name}")
    for item in group["paths"]:
        if Path(item).is_absolute() or ".." in Path(item).parts:
            sys.exit(f"Non-local path in asset record {name}")
print(f"Source checks passed for {len(sources)} tracked files. UE compilation and runtime require local assets.")
