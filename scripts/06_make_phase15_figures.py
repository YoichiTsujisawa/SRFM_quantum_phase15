from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
RESULTS_DIR = ROOT / "results"
FIG_DIR = ROOT / "paper" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

INPUT = RESULTS_DIR / "phase15_step05_diagnostic_regimes.csv"
MANIFEST_OUT = RESULTS_DIR / "phase15_step06_figure_manifest.csv"

REGIME_ORDER = {
    "deep_survival_structure": 0,
    "stable_partial_retention": 1,
    "metastable_redistribution_zone": 2,
    "erosion_prone_boundary": 3,
    "erasure_sensitive_region": 4,
    "weak_memory_competition_region": 5,
    "mixed_diagnostic_region": 6,
}

REGIME_LABELS = {
    0: "deep survival",
    1: "stable partial",
    2: "metastable redistribution",
    3: "erosion-prone",
    4: "erasure-sensitive",
    5: "weak-memory competition",
    6: "mixed",
}


def pivot_grid(df, value_col):
    return df.pivot(index="state_noise", columns="coupling_noise", values=value_col).sort_index()


def mesh_from_grid(grid):
    x = grid.columns.values.astype(float)
    y = grid.index.values.astype(float)
    return np.meshgrid(x, y)


def add_contours(ax, grid, levels, colors="black", linestyles="--", linewidths=1.2):
    xmesh, ymesh = mesh_from_grid(grid)
    try:
        cs = ax.contour(
            xmesh,
            ymesh,
            grid.values,
            levels=levels,
            colors=colors,
            linestyles=linestyles,
            linewidths=linewidths,
        )
        ax.clabel(cs, inline=True, fontsize=8, fmt="%.2f")
    except Exception:
        pass


def save_heatmap(
    df,
    value_col,
    title,
    filename,
    cbar_label,
    vmin=None,
    vmax=None,
    contour_levels=None,
    contour_label=None,
):
    grid = pivot_grid(df, value_col)

    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(
        grid.values,
        origin="lower",
        aspect="auto",
        extent=[
            grid.columns.min(),
            grid.columns.max(),
            grid.index.min(),
            grid.index.max(),
        ],
        vmin=vmin,
        vmax=vmax,
    )

    fig.colorbar(im, ax=ax, label=cbar_label)

    if contour_levels is not None:
        add_contours(ax, grid, contour_levels)
        if contour_label:
            ax.text(
                0.02,
                0.96,
                contour_label,
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=9,
                bbox=dict(boxstyle="round", alpha=0.15),
            )

    ax.set_xlabel("Coupling noise")
    ax.set_ylabel("State noise")
    ax.set_title(title)
    fig.tight_layout()

    path = FIG_DIR / filename
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def save_scatter(df, x, y, title, filename, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(7.5, 6))

    sc = ax.scatter(
        df[x],
        df[y],
        c=df["basin_competition_index"],
        s=65,
        alpha=0.88,
    )

    fig.colorbar(sc, ax=ax, label="Basin Competition Index")

    # Linear trend line, excluding the zero-noise perfect-survival anchor
    fit_df = df[(df[x] > 1e-9) & df[y].notna() & df[x].notna()]
    if len(fit_df) >= 3:
        coeff = np.polyfit(fit_df[x], fit_df[y], deg=1)
        xs = np.linspace(fit_df[x].min(), fit_df[x].max(), 100)
        ys = coeff[0] * xs + coeff[1]
        ax.plot(xs, ys, linestyle="--", linewidth=1.8, label="trend excluding anchor")
        ax.legend(loc="lower left")

    # Anchor annotation
    anchor = df.sort_values([x, y], ascending=[True, False]).head(1)
    if len(anchor) == 1:
        ax.annotate(
            "zero-noise\nsurvival anchor",
            xy=(float(anchor[x].iloc[0]), float(anchor[y].iloc[0])),
            xytext=(0.08, 0.95),
            textcoords="axes fraction",
            arrowprops=dict(arrowstyle="->", lw=1.5),
            fontsize=9,
            ha="left",
            va="top",
        )

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    path = FIG_DIR / filename
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def save_redistribution_stack(df):
    by_c = df.groupby("coupling_noise").agg(
        survived_memory=("rp_survived", "mean"),
        partial_retention=("rp_partial", "mean"),
        weak_competition=("rp_weak", "mean"),
        memory_erased=("rp_erased", "mean"),
    ).reset_index()

    x = np.arange(len(by_c))
    bottom = np.zeros(len(by_c))

    fig, ax = plt.subplots(figsize=(9, 6))

    for col in [
        "survived_memory",
        "partial_retention",
        "weak_competition",
        "memory_erased",
    ]:
        ax.bar(x, by_c[col], bottom=bottom, label=col)
        bottom += by_c[col].values

    # Mark partial-retention dominance region
    partial_dominant = (
        (by_c["partial_retention"] >= by_c["survived_memory"])
        & (by_c["partial_retention"] >= by_c["weak_competition"])
        & (by_c["partial_retention"] >= by_c["memory_erased"])
    )

    for idx, is_dom in enumerate(partial_dominant):
        if is_dom:
            ax.text(
                idx,
                1.02,
                "P",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )

    ax.text(
        0.99,
        0.04,
        "P = partial-retention dominant",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9,
        bbox=dict(boxstyle="round", alpha=0.15),
    )

    ax.set_xticks(x)
    ax.set_xticklabels(by_c["coupling_noise"].astype(str), rotation=45)
    ax.set_xlabel("Coupling noise")
    ax.set_ylabel("Mean redistribution probability")
    ax.set_ylim(0, 1.08)
    ax.set_title("Memory-state redistribution by coupling noise")
    ax.legend(loc="lower left")
    fig.tight_layout()

    path = FIG_DIR / "figure4_redistribution_profile_by_coupling_noise.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def save_regime_map(df):
    d = df.copy()
    d["regime_code"] = d["phase15_diagnostic_regime"].map(REGIME_ORDER)

    regime_grid = pivot_grid(d, "regime_code")
    eri_grid = pivot_grid(d, "erosion_risk_index")
    sss_grid = pivot_grid(d, "structural_survival_score")

    observed_codes = sorted([
        int(x)
        for x in pd.Series(d["regime_code"]).dropna().unique()
    ])

    fig, ax = plt.subplots(figsize=(8.5, 6))
    im = ax.imshow(
        regime_grid.values,
        origin="lower",
        aspect="auto",
        extent=[
            regime_grid.columns.min(),
            regime_grid.columns.max(),
            regime_grid.index.min(),
            regime_grid.index.max(),
        ],
        vmin=min(observed_codes),
        vmax=max(observed_codes),
    )

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Diagnostic regime")
    cbar.set_ticks(observed_codes)
    cbar.set_ticklabels([REGIME_LABELS[c] for c in observed_codes])

    # Overlay interpretable boundaries
    add_contours(ax, eri_grid, levels=[0.60, 0.65], colors="black", linestyles="--", linewidths=1.1)
    add_contours(ax, sss_grid, levels=[0.55, 0.60], colors="white", linestyles=":", linewidths=1.3)

    ax.text(
        0.02,
        0.96,
        "black dashed: ERI contours\nwhite dotted: SSS contours",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=8,
        bbox=dict(boxstyle="round", alpha=0.18),
    )

    ax.set_xlabel("Coupling noise")
    ax.set_ylabel("State noise")
    ax.set_title("Phase15 diagnostic regime map")
    fig.tight_layout()

    path = FIG_DIR / "figure5_diagnostic_regime_map.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def save_concept_map():
    fig, ax = plt.subplots(figsize=(11, 4.2))

    nodes = [
        (0.10, 0.55, "Phase13\nTopology-only\nmemory"),
        (0.40, 0.55, "Phase14\nMetastable\nbasin geometry"),
        (0.72, 0.55, "Phase15\nStructural survival\nmetrics"),
    ]

    for x, y, label in nodes:
        ellipse = Ellipse((x, y), 0.18, 0.25, alpha=0.9)
        ax.add_patch(ellipse)
        ax.text(x, y, label, ha="center", va="center", fontsize=10)

    arrows = [
        ((0.20, 0.55), (0.30, 0.55), "history retained\nin topology"),
        ((0.50, 0.55), (0.61, 0.55), "basin erosion\n+ redistribution"),
    ]

    for start, end, text in arrows:
        arrow = FancyArrowPatch(
            start,
            end,
            arrowstyle="->",
            mutation_scale=15,
            linewidth=2,
        )
        ax.add_patch(arrow)
        mx = (start[0] + end[0]) / 2
        my = (start[1] + end[1]) / 2
        ax.text(mx, my + 0.11, text, ha="center", va="center", fontsize=9)

    # Add lower diagnostic decomposition
    ax.text(
        0.72,
        0.18,
        "SSS: survival capacity\nERI: erosion pressure\nBCI: basin competition\nRP: redistribution profile",
        ha="center",
        va="center",
        fontsize=9,
        bbox=dict(boxstyle="round", alpha=0.12),
    )

    ax.text(
        0.40,
        0.18,
        "broad boundaries\nno detected collapse line\ngradual degradation",
        ha="center",
        va="center",
        fontsize=9,
        bbox=dict(boxstyle="round", alpha=0.12),
    )

    ax.set_xlim(0, 0.92)
    ax.set_ylim(0, 1.0)
    ax.axis("off")
    ax.set_title("Phase14 to Phase15 conceptual transition")
    fig.tight_layout()

    path = FIG_DIR / "figure1_phase14_to_phase15_concept_map.png"
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def main():
    print("=== SRFM Quantum Phase15 Step06 ===")
    print("Making Phase15 figures...")

    if not INPUT.exists():
        raise FileNotFoundError(f"Missing input: {INPUT}")

    df = pd.read_csv(INPUT)

    figures = [
        (
            save_concept_map(),
            "Figure 1",
            "Phase14 to Phase15 conceptual transition",
            "Shows the transition from topology-only memory to metastable basin geometry and structural survival metrics, including erosion and redistribution concepts.",
        ),
        (
            save_heatmap(
                df,
                "structural_survival_score",
                "Structural Survival Score map",
                "figure2_structural_survival_score_map.png",
                "Structural Survival Score",
                vmin=0.45,
                vmax=1.00,
                contour_levels=[0.55, 0.60, 0.75],
                contour_label="contours: SSS levels",
            ),
            "Figure 2",
            "Structural Survival Score map",
            "Maps the phenomenological structural survival score across the perturbation grid, with contour levels marking survival gradients.",
        ),
        (
            save_heatmap(
                df,
                "erosion_risk_index",
                "Erosion Risk Index heatmap",
                "figure3_erosion_risk_heatmap.png",
                "Erosion Risk Index",
                vmin=0.00,
                vmax=0.75,
                contour_levels=[0.50, 0.60, 0.65],
                contour_label="contours: ERI levels",
            ),
            "Figure 3",
            "Erosion Risk Index heatmap",
            "Shows where perturbation conditions produce stronger erosion pressure, with contour levels indicating erosion-risk gradients.",
        ),
        (
            save_redistribution_stack(df),
            "Figure 4",
            "Memory-state redistribution profile by coupling noise",
            "Shows redistribution among survived memory, partial retention, weak competition, and erased memory states as coupling noise changes; P marks partial-retention dominance.",
        ),
        (
            save_regime_map(df),
            "Figure 5",
            "Phase15 diagnostic regime map",
            "Maps deep survival, stable partial retention, and metastable redistribution regimes with overlaid SSS and ERI contours.",
        ),
        (
            save_scatter(
                df,
                "erosion_risk_index",
                "structural_survival_score",
                "Structural survival vs erosion risk",
                "figure6_structural_survival_vs_erosion.png",
                "Erosion Risk Index",
                "Structural Survival Score",
            ),
            "Figure 6",
            "Structural survival vs erosion risk",
            "Shows the relationship between survival score and erosion pressure, with Basin Competition Index encoded by point color and a trend line excluding the zero-noise anchor.",
        ),
    ]

    manifest = pd.DataFrame([
        {
            "figure_id": fig_id,
            "filename": path.name,
            "path": str(path),
            "title": title,
            "description": description,
        }
        for path, fig_id, title, description in figures
    ])

    manifest.to_csv(MANIFEST_OUT, index=False)

    print("Step06 complete.")
    print(f"Figures written to: {FIG_DIR}")
    print(f"Manifest: {MANIFEST_OUT}")
    print("")
    print(manifest[["figure_id", "filename"]].to_string(index=False))


if __name__ == "__main__":
    main()