#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

required_paths=(
  "gat_mbd_cpm.ipynb"
  "data/dataset_itsc2026.csv"
  "createRoutesSumocgsLaunchd.py"
  "examples/scenario_vehs_peds/omnetpp.ini"
)

for path in "${required_paths[@]}"; do
  if [[ ! -e "$path" ]]; then
    echo "Missing required path: $path" >&2
    exit 1
  fi
done

echo "Release layout looks complete."
echo "Notebook: $ROOT_DIR/gat_mbd_cpm.ipynb"
echo "Bundled dataset: $ROOT_DIR/data/dataset_itsc2026.csv"
