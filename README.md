# GAT-MBD-CPM Public Release

This folder is the publish-ready reproducibility package for the ITSC 2026 CPM spoofing study. It contains:

- the Veins/SUMO scenario and source code used to generate the dataset
- the released CPM dataset at `data/dataset_itsc2026.csv`
- the reference analysis notebook `gat_mbd_cpm.ipynb`
- small helper scripts to validate the release layout and execute the notebook

The package supports two workflows:

1. Reproduce the detector results from the released CSV dataset.
2. Regenerate a fresh dataset from simulation and rerun the detector pipeline on that CSV.

## Release Scope

This release follows the earlier graph implementation used in the manuscript. In that implementation:

- each graph corresponds to one received CPM
- graph nodes are the perceived objects contained in that CPM
- the sender is not represented as an explicit graph node
- CPMs with fewer than two perceived objects are excluded from the graph-model evaluation
- graph labels are CPM-level: a graph is positive if any object in the CPM is spoofed

The notebook also evaluates classical baselines on the tabular object-level dataset under the same Leave-One-Attack-Run-Out (LOARO) protocol.

## Folder Layout

```text
GAT_MBD_CPM_public_release/
├── createRoutesSumocgsLaunchd.py
├── data/
│   └── dataset_itsc2026.csv
├── examples/
│   └── scenario_vehs_peds/
├── gat_mbd_cpm.ipynb
├── requirements-analysis.txt
├── environment-analysis.yml
└── scripts/
    ├── check_release.sh
    └── run_notebook.sh
```

## Quick Start: Reproduce Detector Results

The fastest path is to use the released dataset directly.

### 1. Create the analysis environment

Conda is recommended because it handles PyTorch and PyG more reliably.

```bash
conda env create -f environment-analysis.yml
conda activate gat-mbd-cpm-analysis
```

If you prefer `pip`, a fallback file is provided:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-analysis.txt
```

### 2. Sanity-check the release folder

```bash
bash scripts/check_release.sh
```

### 3. Execute the notebook

```bash
bash scripts/run_notebook.sh
```

By default, the script uses `data/dataset_itsc2026.csv`. To point the notebook to a different CSV, set:

```bash
export GAT_MBD_CPM_DATASET=/absolute/path/to/your_dataset.csv
bash scripts/run_notebook.sh
```

## Reference Results From the Released Notebook

Using the bundled dataset and the released notebook, the expected aggregate results are approximately:

- Tuned Random Forest: `ROC-AUC 0.9889 ± 0.0125`, `PR-AUC 0.8555 ± 0.1060`
- Tuned XGBoost: `ROC-AUC 0.9907 ± 0.0097`, `PR-AUC 0.9026 ± 0.1037`
- Graph GCN: `ROC-AUC 0.9679 ± 0.0227`, `PR-AUC 0.8882 ± 0.1279`
- Graph GAT: `ROC-AUC 0.9815 ± 0.0171`, `PR-AUC 0.9401 ± 0.0560`

Small variations can occur across software stacks and hardware.

## Regenerate the Dataset

### Simulation prerequisites

- Ubuntu Linux
- OMNeT++ 5.7
- Veins 5.2
- SUMO 0.32.0
- Python 3

Before running the scenario generator, export `SUMO_HOME` and source OMNeT++:

```bash
export SUMO_HOME=/path/to/sumo-0.32.0
source /path/to/omnetpp-5.7/setenv
```

### 1. Generate the scenario files

From the release root:

```bash
python3 createRoutesSumocgsLaunchd.py --veh_period 3.5 1.8 0.9 --ped_period 12 6
```

This updates the route, SUMO configuration, and launchd files under `examples/scenario_vehs_peds/`.

### 2. Build the Veins project

From the release root:

```bash
make MODE=release
```

### 3. Run the simulation

Start `veins_launchd` in one terminal:

```bash
./bin/veins_launchd -vv
```

Then open the project in the OMNeT++ IDE and run `examples/scenario_vehs_peds/omnetpp.ini` with configuration `General`.

By default, regenerated output is written to:

```text
data/generated_dataset.csv
```

If needed, change `**.datafileToSave` in `examples/scenario_vehs_peds/omnetpp.ini`.

### 4. Re-run the analysis on the regenerated CSV

```bash
export GAT_MBD_CPM_DATASET=$PWD/data/generated_dataset.csv
bash scripts/run_notebook.sh
```

## Feature and Leakage Notes

The notebook removes direct attack-configuration leakage columns from the model inputs:

- `attackType`
- `configuredAttackType`
- `attackerProb`
- `attackProb`

One engineered feature, `sender_spoof_ratio_last2s`, is simulator-derived from recent sender history that uses the ground-truth spoof label available inside the simulator. It is retained in the released notebook because it is part of the published experimental pipeline, but it should be interpreted as a simulation-side feature rather than a deployable online signal.

## Citation

If you use this code or dataset, please cite the corresponding ITSC 2026 paper.
