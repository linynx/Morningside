#!/bin/bash
# Compare the same in-game cameras, then exercise real input at each bench.
set -euo pipefail
cd "$(dirname "$0")/../.."
export HERO_START=1 HERO_HOUR=14.67
out="$PWD/output/field47"
mkdir -p "$out"
uv run --frozen python -B output/hero44/assets.py --check
uv run --frozen python -B output/hero44/field_check.py >"$out/control.json"
take() {
    local name="$1" task="$2" w="$3" h="$4"
    shift 4
    mkdir -p "$out/$name"
    UE_WIDTH=$w UE_HEIGHT=$h "./Play Hero.command" -unattended -noanalytics -stdout -FullStdOutLogOutput \
        -nosound -benchmark -fps=30 -RenderOffscreen -ForceRes -Freeze39 -CampusClean -FieldSurvey \
        "-$task=$out/$name" "-abslog=$out/$name-native.log" "$@" > "$out/$name.log" 2>&1
    if grep -Eiq 'failed to compile material|fatal error|LogTemp: Error:|default material will be used|ensure condition failed' "$out/$name.log"; then
        echo "Check $out/$name.log"
        exit 1
    fi
    printf 'Checked %s\n' "$name"
}
take before Survey46 1440 900 -Classic47
take south Survey46 1440 900
take seats CheckSeat47 1280 800
uv run --frozen python -B output/hero44/verify47.py
