#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import patches
from matplotlib.gridspec import GridSpec
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "data" / "dataset_itsc2026.csv"
SCENARIO_DIR = ROOT / "examples" / "scenario_vehs_peds"
SCREENSHOT_DIR = ROOT / "screenshots"

INK = "#16324F"
ACCENT = "#0F766E"
ACCENT_SOFT = "#D8EAE7"
WARM = "#D9863B"
ROSE = "#B4536A"
BG = "#FBF7F0"
GRID = "#D8DDE6"


REFERENCE_RESULTS = [
    ("RF (Tuned)", 0.9889, 0.8555),
    ("XGBoost", 0.9907, 0.9026),
    ("GCN", 0.9679, 0.8882),
    ("GAT (Proposed)", 0.9815, 0.9401),
]


def ensure_output_dir() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def load_dataset() -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(DATASET_PATH)
    graph_sizes = df.groupby(["runNumber", "nodeID", "cpm_timestamp", "cpm_index"]).size()
    return df, graph_sizes


def render_card(ax, title: str, value: str, note: str) -> None:
    ax.axis("off")
    card = patches.FancyBboxPatch(
        (0, 0),
        1,
        1,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        linewidth=1.2,
        edgecolor=ACCENT_SOFT,
        facecolor="white",
    )
    ax.add_patch(card)
    ax.text(0.06, 0.78, title.upper(), fontsize=10, color=ACCENT, fontweight="bold")
    ax.text(0.06, 0.45, value, fontsize=22, color=INK, fontweight="bold")
    ax.text(0.06, 0.18, fill(note, 34), fontsize=9, color="#5B6877", va="top")


def create_scenario_overview() -> None:
    figure = plt.figure(figsize=(14, 8), facecolor=BG)
    grid = GridSpec(2, 2, figure=figure, wspace=0.06, hspace=0.14)
    items = [
        ("Road-network view", SCENARIO_DIR / "erlangen.png"),
        ("Simulation snapshot 1", SCENARIO_DIR / "image1.png"),
        ("Simulation snapshot 2", SCENARIO_DIR / "image2.png"),
        ("Simulation snapshot 3", SCENARIO_DIR / "image3.png"),
    ]

    for idx, (title, image_path) in enumerate(items):
        ax = figure.add_subplot(grid[idx // 2, idx % 2])
        image = Image.open(image_path)
        ax.imshow(image)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=12, color=INK, fontweight="bold", pad=10)
        for spine in ax.spines.values():
            spine.set_color(ACCENT_SOFT)
            spine.set_linewidth(1.2)

    figure.suptitle(
        "Scenario Overview: Veins / SUMO CPM Spoofing Study",
        fontsize=18,
        color=INK,
        fontweight="bold",
        y=0.98,
    )
    figure.text(
        0.5,
        0.02,
        "Urban road-network setup and representative simulation frames used to generate the released CPM dataset.",
        ha="center",
        fontsize=11,
        color="#5B6877",
    )
    figure.savefig(SCREENSHOT_DIR / "scenario-overview.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def create_dataset_protocol_overview(df: pd.DataFrame, graph_sizes: pd.Series) -> None:
    figure = plt.figure(figsize=(14, 9), facecolor=BG)
    outer = GridSpec(3, 4, figure=figure, hspace=0.35, wspace=0.24, height_ratios=[0.95, 1.35, 1.2])

    spoof_rate = df["isSpoofed"].mean() * 100.0
    graph_count = int((graph_sizes >= 2).sum())
    run_count = int(df["runNumber"].nunique())
    attack_runs = int(df.loc[df["isSpoofed"] == 1, "runNumber"].nunique())

    cards = [
        ("Object samples", f"{len(df):,}", "Released object-level rows in the bundled CSV"),
        ("Spoof prevalence", f"{spoof_rate:.2f}%", "Class imbalance motivating PR-AUC as primary metric"),
        ("Simulation runs", f"{run_count}", f"{attack_runs} attack runs used in LOARO testing"),
        ("CPM graphs", f"{graph_count:,}", "Graphs with at least two objects for graph evaluation"),
    ]
    for idx, (title, value, note) in enumerate(cards):
        render_card(figure.add_subplot(outer[0, idx]), title, value, note)

    ax_bar = figure.add_subplot(outer[1, :2])
    counts = [int((df["isSpoofed"] == 0).sum()), int((df["isSpoofed"] == 1).sum())]
    labels = ["Benign objects", "Spoofed objects"]
    colors = [ACCENT, ROSE]
    bars = ax_bar.bar(labels, counts, color=colors, width=0.6)
    ax_bar.set_title("Class Balance", fontsize=13, color=INK, fontweight="bold")
    ax_bar.set_ylabel("Object count")
    ax_bar.grid(axis="y", color=GRID, alpha=0.6)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    for bar, count in zip(bars, counts):
        ax_bar.text(bar.get_x() + bar.get_width() / 2, count, f"{count:,}", ha="center", va="bottom", fontsize=10)

    ax_hist = figure.add_subplot(outer[1, 2:])
    bins = np.arange(1, graph_sizes.max() + 2) - 0.5
    ax_hist.hist(graph_sizes.values, bins=bins, color=WARM, edgecolor="white")
    ax_hist.set_title("Objects per CPM Graph", fontsize=13, color=INK, fontweight="bold")
    ax_hist.set_xlabel("Objects grouped into a CPM graph")
    ax_hist.set_ylabel("Graph count")
    ax_hist.set_xticks(range(1, int(graph_sizes.max()) + 1))
    ax_hist.grid(axis="y", color=GRID, alpha=0.6)
    ax_hist.spines["top"].set_visible(False)
    ax_hist.spines["right"].set_visible(False)

    ax_text = figure.add_subplot(outer[2, :])
    ax_text.axis("off")
    panel = patches.FancyBboxPatch(
        (0.01, 0.04),
        0.98,
        0.9,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        linewidth=1.2,
        edgecolor=ACCENT_SOFT,
        facecolor="white",
    )
    ax_text.add_patch(panel)
    ax_text.text(0.04, 0.84, "LOARO Evaluation Protocol", fontsize=15, color=INK, fontweight="bold")
    bullets = [
        "Each attack run is held out completely for testing; all remaining runs are used for training.",
        "Graph labels are CPM-level: a graph is positive if any object in the CPM is spoofed.",
        "CPMs with fewer than two perceived objects are excluded from graph-model evaluation.",
        "Direct attack-configuration leakage columns are removed from the safe tabular feature set.",
    ]
    y = 0.66
    for bullet in bullets:
        ax_text.text(0.05, y, "\u2022", fontsize=18, color=ACCENT, va="center")
        ax_text.text(0.08, y, fill(bullet, 95), fontsize=11, color="#425466", va="center")
        y -= 0.16

    figure.suptitle(
        "Dataset and Evaluation Protocol",
        fontsize=18,
        color=INK,
        fontweight="bold",
        y=0.98,
    )
    figure.savefig(SCREENSHOT_DIR / "dataset-protocol-overview.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def create_model_comparison() -> None:
    figure, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
    models = [row[0] for row in REFERENCE_RESULTS]
    roc = [row[1] for row in REFERENCE_RESULTS]
    pr = [row[2] for row in REFERENCE_RESULTS]
    colors = [ACCENT if "GAT" in model else "#8AA4C1" for model in models]

    for chart_idx, (ax, values, title) in enumerate(zip(axes, [roc, pr], ["ROC-AUC", "PR-AUC (Primary Metric)"])):
        order = np.arange(len(models))
        bars = ax.barh(order, values, color=colors, edgecolor="none", height=0.62)
        ax.set_yticks(order, labels=models)
        ax.invert_yaxis()
        ax.set_xlim(0.80, 1.00)
        ax.set_title(title, fontsize=14, color=INK, fontweight="bold")
        ax.grid(axis="x", color=GRID, alpha=0.6)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        if chart_idx == 1:
            ax.set_yticklabels([])
        for bar, value in zip(bars, values):
            ax.text(value + 0.002, bar.get_y() + bar.get_height() / 2, f"{value:.4f}", va="center", fontsize=10)

    figure.suptitle(
        "Reference Model Comparison on the Released Dataset",
        fontsize=18,
        color=INK,
        fontweight="bold",
        y=0.98,
    )
    figure.text(
        0.5,
        0.03,
        "GAT achieves the strongest PR-AUC among the compared graph and classical baselines under LOARO evaluation.",
        ha="center",
        fontsize=11,
        color="#5B6877",
    )
    figure.savefig(SCREENSHOT_DIR / "model-comparison.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def create_release_workflows() -> None:
    figure, ax = plt.subplots(figsize=(14, 7), facecolor=BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.94, "Two Reproducibility Paths", ha="center", fontsize=18, color=INK, fontweight="bold")

    workflows = [
        (
            0.07,
            "Workflow 1: Reproduce from Released CSV",
            [
                "Create the analysis environment",
                "Run scripts/check_release.sh",
                "Execute gat_mbd_cpm.ipynb on data/dataset_itsc2026.csv",
                "Recover the published LOARO benchmark and GAT metrics",
            ],
            ACCENT,
        ),
        (
            0.54,
            "Workflow 2: Regenerate from Simulation",
            [
                "Generate SUMO routes and launch files",
                "Build the Veins project and run the scenario",
                "Write a fresh CSV to data/generated_dataset.csv",
                "Re-run the notebook on the regenerated dataset",
            ],
            WARM,
        ),
    ]

    for x0, title, steps, color in workflows:
        panel = patches.FancyBboxPatch(
            (x0, 0.14),
            0.39,
            0.68,
            boxstyle="round,pad=0.02,rounding_size=0.03",
            linewidth=1.5,
            edgecolor=color,
            facecolor="white",
        )
        ax.add_patch(panel)
        ax.text(x0 + 0.03, 0.76, title, fontsize=14, color=INK, fontweight="bold")
        y = 0.64
        for idx, step in enumerate(steps, start=1):
            circle = patches.Circle((x0 + 0.05, y + 0.005), 0.022, facecolor=color, edgecolor="none", alpha=0.9)
            ax.add_patch(circle)
            ax.text(x0 + 0.05, y + 0.005, str(idx), ha="center", va="center", fontsize=10, color="white", fontweight="bold")
            ax.text(x0 + 0.09, y, fill(step, 34), fontsize=11, color="#425466", va="center")
            y -= 0.14

    ax.text(
        0.5,
        0.06,
        "The release supports both fast result reproduction from the bundled CSV and full scenario regeneration from the Veins/SUMO simulation stack.",
        ha="center",
        fontsize=11,
        color="#5B6877",
    )
    figure.savefig(SCREENSHOT_DIR / "release-workflows.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def main() -> int:
    ensure_output_dir()
    df, graph_sizes = load_dataset()
    create_scenario_overview()
    create_dataset_protocol_overview(df, graph_sizes)
    create_model_comparison()
    create_release_workflows()
    print(f"Saved visuals to {SCREENSHOT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
