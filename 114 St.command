#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for item in Amsterdam52/Grade52.bin Amsterdam52/Avenue52.bin Amsterdam52/Shells52.json Broadway50/Avenue50.bin Broadway50/M_Paving50.uasset College51/Gates51.json;do
    [[ -s "output/hero44/Campus/Content/$item" ]] || { echo "缺少街区资源 $item"; exit 1; }
done
exec "./Play Hero.command" -Hospital52 "$@"
