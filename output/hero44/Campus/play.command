#!/bin/bash
set -e
cd "$(dirname "$0")"
UE="${UE_ROOT:-$HOME/Epic Games/UE_5.8}/Engine"
editor="$UE/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
if [[ ! -x "$editor" ]]; then
    echo "UE 5.8 was not found at $editor. Set UE_ROOT to the UE_5.8 folder."
    exit 1
fi
if [[ ! -s ../output/scene.json && "$*" != *"-CampusScene="* ]]; then
    echo "Missing campus geometry. Restore ../output/scene.json alongside the Unreal project."
    exit 1
fi
mkdir -p Content
module="Binaries/Mac/libUnrealEditor-Morningside.dylib"
if [[ ! -s "$module" || ! -s Binaries/Mac/UnrealEditor.modules || Morningside.uproject -nt "$module" ]] ||
    [[ -n "$(find Source -type f -newer "$module" -print -quit)" ]]; then
    bash ./build.command
fi
exec "$editor" "$PWD/Morningside.uproject" -game -windowed -ResX="${UE_WIDTH:-1440}" -ResY="${UE_HEIGHT:-900}" -NoSplash "$@"
