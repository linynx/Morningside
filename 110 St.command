#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for name in Letters48.bin M_Station48.uasset; do
    [[ -s "output/hero44/Campus/Content/Station48/$name" ]] || { echo "缺少地铁站本地资源 $name"; exit 1; }
done
exec "./Play Hero.command" -Cathedral49 "$@"
