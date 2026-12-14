#!/bin/bash
# In-engine street-to-platform checks. Does not start cloud services.
set -euo pipefail
cd "$(dirname "$0")/../.."
out="$PWD/output/station48"
mkdir -p "$out"
export HERO_HOUR=14.67 HERO_START=1
uv run --frozen python -B output/hero44/assets.py --check
uv run --frozen python -B output/hero44/station_check.py >"$out/access.json"
capture() {
    local label="$1" w="$2" h="$3" command="$4"
    shift 4
    mkdir -p "$out/$label"
    UE_WIDTH="$w" UE_HEIGHT="$h" "$command" -unattended -noanalytics -stdout -FullStdOutLogOutput \
      -nosound -benchmark -fps=30 -RenderOffscreen -ForceRes -Freeze39 -CampusClean \
      "-Survey48=$out/$label" "-abslog=$out/$label-native.log" "$@" >"$out/$label.log" 2>&1
    if grep -Eiq 'failed to compile material|fatal error|ensure condition failed|LogTemp: Error:|default material will be used' "$out/$label.log"; then
        echo "Review $out/$label.log"
        exit 1
    fi
    grep -E 'Station48 cuts=[1-9][0-9]*(,[1-9][0-9]*){4} ' "$out/$label.log"
}
capture views 1792 1120 "./116 St.command"
grep -F "Survey48 completed 20 views" "$out/views.log"
for shot in columbia steps lower rotors mezzanine wayfinding cab stairs uptown wall tablet local tracks downtown express south exit barnard 115 night; do
    [[ -s "$out/views/$shot.png" ]]
done
capture walk 1280 800 "./Play Hero.command" -Walk48
grep -F "Station48 PASS" "$out/walk.log"
for shot in entrance descent entry flight arrival climb out; do
    [[ -s "$out/walk/$shot.png" ]]
done
