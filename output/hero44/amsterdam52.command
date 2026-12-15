#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --frozen python -B output/hero44/assets.py --check
uv run --frozen python -B output/hero44/avenue52.py --audit
exec uv run --frozen python -B output/hero44/check52.py "$@"
