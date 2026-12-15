#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for name in Letters48.bin M_Station48.uasset; do
    [[ -s "output/hero44/Campus/Content/Station48/$name" ]] || { echo "缺少地铁站本地资源 $name"; exit 1; }
done
for asset in Broadway50/Avenue50.bin Broadway50/M_Paving50.uasset College51/Gates51.json; do
    [[ -s "output/hero44/Campus/Content/$asset" ]] || { echo "缺少站口街区资源 $asset"; exit 1; }
done
exec "./Play Hero.command" -Subway48 "$@"
