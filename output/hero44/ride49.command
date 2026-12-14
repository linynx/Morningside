#!/bin/bash
# Real offscreen game. Supports one selected route for iterative testing.
set -euo pipefail
cd "$(dirname "$0")/../.."
out="$PWD/output/rail49"
mkdir -p "$out"
export HERO_HOUR=14.67 HERO_START=1
verify=0
if [[ "${1:-}" == --verify-only ]]; then verify=1; shift; fi
uv run --frozen python -B output/hero44/assets.py --check
uv run --frozen python -B output/hero44/line_check49.py >"$out/verified.json"
capture() {
    local label="$1" width="$2" command="$3" expect="$4"
    shift 4
    mkdir -p "$out/$label"
    if [[ "$verify" == 0 ]]; then
        UE_WIDTH="$width" UE_HEIGHT="$((width * 5 / 8))" "$command" \
            -unattended -noanalytics -stdout -FullStdOutLogOutput -nosound -benchmark -fps=30 \
            -RenderOffscreen -ForceRes -Freeze39 -CampusClean -RailSurvey \
            "-Ride49=$out/$label" "-abslog=$out/$label-native.log" "$@" >"$out/$label.log" 2>&1
    fi
    if grep -aEiq 'failed to compile material|fatal error|ensure condition failed|LogTemp: Error:|default material will be used' "$out/$label.log"; then
        echo "Review $out/$label.log"
        exit 1
    fi
    grep -aE 'Line49 Cathedral cuts=[1-9][0-9]*(,[1-9][0-9]*){2} ' "$out/$label.log"
    grep -aE "Ride49 $expect" "$out/$label.log"
    if [[ "$label" != views ]]; then
        grep -aF "Ride49 stage=0 frame=0" "$out/$label.log"
        for shot in stairs waiting opening threshold inside rolling tunnel crossing braking destination exit street; do
            grep -aF "Tracing Screenshot \"$shot\"" "$out/$label.log" >/dev/null
            [[ -s "$out/$label/$shot.png" ]]
        done
    fi
}
if [[ $# -eq 0 ]]; then set -- views south north east; fi
for part in "$@"; do
    case "$part" in
        views)
            capture views 1792 "./Play Hero.command" "photographed 19" -Views49
            for shot in cathedral nw se arch 110 tile 110south hall late arrival twoway window pair aisle seats door lining local both; do
                [[ -s "$out/views/$shot.png" ]]
            done ;;
        south)
            capture south 1440 "./116 St.command" "PASS dir=-1 .*air=0 .*hold=1 street=1" -RideHUD -Hold49
            [[ -s "$out/south/held.png" ]] ;;
        north)
            capture north 1440 "./110 St.command" "PASS dir=1 .*air=0 .*street=1" -North49 -RideHUD -SouthEast49 -EndHold49
            grep -aF "Ride49 destination held" "$out/north.log"
            [[ -s "$out/north/clear.png" ]] ;;
        east)
            capture east 960 "./110 St.command" "PASS dir=1 .*air=0 .*street=1" -North49 ;;
        *) echo "Unknown route $part"; exit 2 ;;
    esac
done
