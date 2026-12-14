#!/bin/bash
# Run the current character in the real Mac game and record a fresh set of diagnostics.
set -eu
cd "$(dirname "$0")/../.."
p="$PWD/output/hero44"
uv run --frozen python -B "$p/assets.py" --check
common=(-unattended -noanalytics -stdout -FullStdOutLogOutput -nosound -benchmark -fps=30
    -RenderOffscreen -ForceRes -Freeze39 -CampusClean -FaceTrace43 -CrowdTrace44)
record() {
    local test_case="$1"
    shift
    mkdir -p "$p/$test_case"
    printf 'Recording %s\n' "$test_case"
    "./Play Hero.command" "${common[@]}" "$@" "-abslog=$p/$test_case-native.log" >"$p/$test_case.log" 2>&1
    if grep -Eiq 'failed to compile material|fatal error|LogTemp: Error:|default material will be used' "$p/$test_case.log"; then
        echo "Check $p/$test_case.log"
        exit 1
    fi
}
export HERO_START=1 HERO_HOUR=14.67 UE_WIDTH=1440 UE_HEIGHT=900
HERO_HOUR=15.6 UE_WIDTH=1792 UE_HEIGHT=1120 record face -HeroOrbit42=188 -HeroDistance42=98 \
    -HeroPitch42=-1 "-CampusShot=$p/face/test.png"
record walk -HeroOrbit42=151 -HeroDistance42=347 -HeroPitch42=-5 -HeroTrace42 "-HeroFrames42=$p/walk"
HERO_START=19 UE_WIDTH=1136 UE_HEIGHT=710 record drive -Bay37=6 -DriverTrace43 -HeroTrace42 "-Proof37=$p/drive"
node "$p/motion.mjs" walk
node "$p/face-check.mjs" "$p/Campus" MC_Lin "$p/face.log" "$p/walk.log" "$p/drive.log"
for log in face walk drive; do
    uv run --frozen python -B output/ground44-crowd/runtime.py "$p/$log.log"
done
node "$p/verify.mjs"
