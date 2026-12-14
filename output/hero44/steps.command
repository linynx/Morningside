#!/bin/bash
# Run from Finder or bash. Output stays outside the public repository.
set -eu
cd "$(dirname "$0")/../.."
p="${STEPS_OUTPUT:-$PWD/output/steps45}"
uv run --frozen python -B output/hero44/assets.py --check
export HERO_HOUR=14.67 HERO_START=1 UE_WIDTH=1360 UE_HEIGHT=850
run_steps() {
    local name="$1"
    local check="$2"
    shift 2
    mkdir -p "$p/$name"
    printf 'Walking Low Steps (%s)\n' "$name"
    "./Play Hero.command" -unattended -noanalytics -stdout -FullStdOutLogOutput -nosound \
        -benchmark -fps=30 -RenderOffscreen -ForceRes -Freeze39 -CampusClean \
        "-Steps45=$p/$name" "-abslog=$p/$name-native.log" "$@" >"$p/$name.log" 2>&1
    grep -q 'Steps45 terrace wall traces=8/8' "$p/$name.log"
    if grep -Eiq 'failed to compile material|fatal error|LogTemp: Error:|default material will be used' "$p/$name.log"; then
        echo "Check $p/$name.log"
        exit 1
    fi
    local flags=("$check")
    if [[ "$check" = "--landings" ]]; then flags+=(--stops); fi
    uv run --frozen python -B output/hero44/footcheck.py "$p/$name.log" "${flags[@]}"
}
run_steps west --landings -Rest45 -HeroDistance42=344 -Across45=-63 -Tilt45=-3 -Lane45=-520
run_steps east --landings -Rest45 -Down45 -HeroDistance42=350 -Across45=126 -Tilt45=-4 -Lane45=520
# Shift permits genuine flight phases on the flat approaches between flights.
run_steps fast-up --strict -Brisk45 -Quiet45 -Lane45=-840
run_steps fast-down --strict -Brisk45 -Quiet45 -Down45 -Lane45=840
