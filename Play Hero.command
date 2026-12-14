#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
base="$PWD/output/hero44"
game="$base/Campus"
park="$PWD/output/ue-park38"
traffic="$PWD/output/ue-drive37"
district="$PWD/output/ue-cathedral36"
bp="/Game/MetaHumans/MC_Lin/BP_MC_Lin.BP_MC_Lin_C"
asset=${bp%%.*}
for item in "$district"/{scene.json,district.dat,district.dat.cast,district.dat.deck} "$traffic"/{driver.dat,maps.dat,fleet.dat} "$PWD/data/audio/quad.wav" "$park"/{forest.dat,steps.dat} "$game/Content/${asset:6}.uasset" "$game/Content/Movement"/{Board43.bin,Denim43.bin,HeroShoes.bin} "$PWD/output/ue-dusk39/close/sync.json" ; do
  [[ -s "$item" ]] || { echo "未找到游戏资源 $item";exit 1; }
done
run=("$game/play.command" "-CampusScene=$district/scene.json" "-District=$district/district.dat" "-Driver37=$traffic" "-Forest38=$park" "-Hour39=${HERO_HOUR:-14.67}" "-CampusAudio=$PWD/data/audio/quad.wav" "-CampusSpawn=${HERO_START:-1}" -Golden "-Close39=$PWD/output/ue-dusk39/close/sync.json" -Third38 "-Hero42=$bp")
exec "${run[@]}" "$@"
