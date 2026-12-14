#!/bin/bash
# Capture the same engine, renderer and camera path with both sets of surfaces.
set -euo pipefail
cd "$(dirname "$0")/../.."
out="$PWD/output/plaza46"
mkdir -p "$out"
export HERO_START=1 HERO_HOUR=14.67 UE_WIDTH=1440 UE_HEIGHT=900
uv run --frozen python -B output/hero44/assets.py --check
uv run --frozen python -B output/hero44/quarry_check.py > "$out/quarry.json"
run_view() {
    local name="$1" mode="$2"
    shift 2
    mkdir -p "$out/$name"
    "./Play Hero.command" -unattended -noanalytics -stdout -FullStdOutLogOutput -nosound \
        -benchmark -fps=30 -RenderOffscreen -ForceRes -Freeze39 -CampusClean \
        "-$mode=$out/$name" "-abslog=$out/$name-native.log" "$@" >"$out/$name.log" 2>&1
    if grep -Eiq 'failed to compile material|fatal error|LogTemp: Error:|default material will be used' "$out/$name.log"; then
        echo "Check $out/$name.log"
        exit 1
    fi
}
run_view legacy Survey46 -Classic46
run_view sky Survey46
run_view entrance CheckDoors46
uv run --frozen python -B output/hero44/plaza_check.py
