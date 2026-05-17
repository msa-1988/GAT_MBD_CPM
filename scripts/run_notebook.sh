#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if ! command -v jupyter >/dev/null 2>&1; then
  echo "The 'jupyter' command was not found. Install the analysis dependencies first." >&2
  exit 1
fi

DATASET_PATH="${GAT_MBD_CPM_DATASET:-$ROOT_DIR/data/dataset_itsc2026.csv}"

if [[ ! -f "$DATASET_PATH" ]]; then
  echo "Dataset not found: $DATASET_PATH" >&2
  exit 1
fi

export GAT_MBD_CPM_DATASET="$DATASET_PATH"

echo "Executing notebook with dataset: $GAT_MBD_CPM_DATASET"

jupyter nbconvert \
  --to notebook \
  --execute \
  --inplace \
  --ExecutePreprocessor.timeout=-1 \
  gat_mbd_cpm.ipynb
