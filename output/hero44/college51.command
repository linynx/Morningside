#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --frozen python -B output/hero44/assets.py --check
exec uv run --frozen python -B output/hero44/check51.py "$@"
