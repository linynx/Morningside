#!/bin/bash
set -e
cd "$(dirname "$0")"
UE="${UE_ROOT:-$HOME/Epic Games/UE_5.8}/Engine"
exec "$UE/Build/BatchFiles/Mac/Build.sh" MorningsideEditor Mac Development -Project="$PWD/Morningside.uproject" -WaitMutex
