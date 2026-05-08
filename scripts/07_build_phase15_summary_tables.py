from pathlib import Path
import pandas as pd
import numpy as np
from datetime import date

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
RESULTS_DIR = ROOT / "results"
PAPER_DIR = ROOT / "paper"
FIG_DIR = PAPER_DIR / "figures"

PAPER_DIR.mkdir(parents=True, exist_ok=True)

INPUT_REGIMES = RESULTS_DIR / "phase15_step05_diagnostic_regimes.csv"
INPUT_SSS_SUMMARY = RESULTS_DIR / "phase15_step02_sss_summary.csv"
INPUT_ERI_SUMMARY = RESULTS_DIR / "phase15_step03_erosion_risk_summary.csv"
INPUT_REDIST_SUMMARY = RESULTS_DIR / "phase15_step04_redistribution_summary.csv"
INPUT_FIG_MANIFEST = RESULTS_DIR / "phase15_step06_figure_manifest.csv"

OUT_CORE = RESULTS_DIR / "phase15_step07_core_findings_summary.csv"
OUT_METRIC = RESULTS_DIR / "phase15_step07_metric_summary.csv"
OUT_FIG_MANIFEST = RESULTS_DIR / "phase15_step07_figure_manifest.csv"
OUT_MD = PAPER_DIR / "phase15_summary.md"


def fmt(x, digits=6):
    if pd.isna(x):
        return "NA"
    return f"{float(x):.{digits}f}"


def metric_value(summary_df, metric_name, col="mean"):
    row = summary_df[summary_df["metric"] == metric_name]
    if row.empty:
        return np.nan
    return row.iloc[0][col]


def count_metric(summary_df, prefix):
    rows = summary_df[summary_df["metric"].astype(str).str.startswith(prefix)]
    return rows.copy()


def main():
    print("=== SRFM Quantum Phase15 Step07 ===")
    print("Building summary tables and Markdown report...")

    df = pd.read_csv(INPUT_REGIMES)
    sss_summary = pd.read_csv(INPUT_SSS_SUMMARY)
    eri_summary = pd.read_csv(INPUT_ERI_SUMMARY)
    redist_summary = pd.read_csv(INPUT_REDIST_SUMMARY)
    fig_manifest = pd.read_csv(INPUT_FIG_MANIFEST)

    n_grid = len(df)

    regime_counts = df["phase15_diagnostic_regime"].value_counts()
    dominant_regime = regime_counts.index[0]
    dominant_regime_count = int(regime_counts.iloc[0])
    dominant_regime_ratio = dominant_regime_count / n_grid

    deep_count = int(regime_counts.get("deep_survival_structure", 0))
    partial_count = int(regime_counts.get("stable_partial_retention", 0))
    meta_count = int(regime_counts.get("metastable_redistribution_zone", 0))

    mean_sss = df["structural_survival_score"].mean()
    min_sss = df["structural_survival_score"].min()
    max_sss = df["structural_survival_score"].max()

    mean_eri = df["erosion_risk_index"].mean()
    min_eri = df["erosion_risk_index"].min()
    max_eri = df["erosion_risk_index"].max()

    mean_bci = df["basin_competition_index"].mean()
    max_bci = df["basin_competition_index"].max()

    mean_survival_mass = df["survival_mass"].mean()
    mean_erasure_mass = df["erasure_mass"].mean()
    max_erasure_mass = df["erasure_mass"].max()

    mean_partial = df["rp_partial"].mean()
    mean_survived = df["rp_survived"].mean()
    mean_weak = df["rp_weak"].mean()
    mean_erased = df["rp_erased"].mean()

    max_eri_row = df.loc[df["erosion_risk_index"].idxmax()]
    min_eri_row = df.loc[df["erosion_risk_index"].idxmin()]

    corr_sss_eri = df["structural_survival_score"].corr(df["erosion_risk_index"])

    dominant_memory_counts = df["dominant_memory_state"].value_counts()
    dominant_memory_state = dominant_memory_counts.index[0]
    dominant_memory_count = int(dominant_memory_counts.iloc[0])
    dominant_memory_ratio = dominant_memory_count / n_grid

    core_findings = pd.DataFrame([
        {
            "finding_id": "F1",
            "finding": "Phase15 preserves the Phase14 basin interpretation while converting it into structural survival diagnostics.",
            "metric": "noise_grid_points",
            "value": n_grid,
        },
        {
            "finding_id": "F2",
            "finding": "The dominant diagnostic regime is metastable redistribution rather than direct erasure.",
            "metric": dominant_regime,
            "value": dominant_regime_ratio,
        },
        {
            "finding_id": "F3",
            "finding": "Metastable redistribution occupies most of the tested perturbation grid.",
            "metric": "metastable_redistribution_zone_ratio",
            "value": meta_count / n_grid,
        },
        {
            "finding_id": "F4",
            "finding": "Deep survival appears as a narrow low-perturbation structural regime.",
            "metric": "deep_survival_structure_ratio",
            "value": deep_count / n_grid,
        },
        {
            "finding_id": "F5",
            "finding": "Stable partial retention appears as an intermediate regime rather than as collapse.",
            "metric": "stable_partial_retention_ratio",
            "value": partial_count / n_grid,
        },
        {
            "finding_id": "F6",
            "finding": "The maximum erosion condition remains a high-pressure erosion point, not a total erasure-dominant collapse.",
            "metric": "max_erasure_mass_at_tested_grid",
            "value": max_erasure_mass,
        },
        {
            "finding_id": "F7",
            "finding": "Partial retention is the dominant redistribution state across the perturbation grid.",
            "metric": f"dominant_memory_state:{dominant_memory_state}",
            "value": dominant_memory_ratio,
        },
        {
            "finding_id": "F8",
            "finding": "Structural survival and erosion risk form a strong negative relation.",
            "metric": "corr_SSS_ERI",
            "value": corr_sss_eri,
        },
        {
            "finding_id": "F9",
            "finding": "Basin competition remains high, supporting the interpretation of broad metastable redistribution.",
            "metric": "mean_basin_competition_index",
            "value": mean_bci,
        },
        {
            "finding_id": "F10",
            "finding": "Phase15 provides analyzer-compatible diagnostic outputs without publicly framing the work as tool development.",
            "metric": "diagnostic_outputs",
            "value": 6,
        },
    ])

    metric_summary = pd.DataFrame([
        {"metric": "noise_grid_points", "value": n_grid},
        {"metric": "mean_structural_survival_score", "value": mean_sss},
        {"metric": "min_structural_survival_score", "value": min_sss},
        {"metric": "max_structural_survival_score", "value": max_sss},
        {"metric": "mean_erosion_risk_index", "value": mean_eri},
        {"metric": "min_erosion_risk_index", "value": min_eri},
        {"metric": "max_erosion_risk_index", "value": max_eri},
        {"metric": "mean_basin_competition_index", "value": mean_bci},
        {"metric": "max_basin_competition_index", "value": max_bci},
        {"metric": "mean_survival_mass", "value": mean_survival_mass},
        {"metric": "mean_erasure_mass", "value": mean_erasure_mass},
        {"metric": "max_erasure_mass", "value": max_erasure_mass},
        {"metric": "mean_rp_survived", "value": mean_survived},
        {"metric": "mean_rp_partial", "value": mean_partial},
        {"metric": "mean_rp_weak", "value": mean_weak},
        {"metric": "mean_rp_erased", "value": mean_erased},
        {"metric": "corr_SSS_ERI", "value": corr_sss_eri},
        {"metric": "dominant_phase15_diagnostic_regime", "value": dominant_regime},
        {"metric": "dominant_phase15_diagnostic_regime_ratio", "value": dominant_regime_ratio},
        {"metric": "dominant_memory_state", "value": dominant_memory_state},
        {"metric": "dominant_memory_state_ratio", "value": dominant_memory_ratio},
        {"metric": "max_eri_state_noise", "value": max_eri_row["state_noise"]},
        {"metric": "max_eri_coupling_noise", "value": max_eri_row["coupling_noise"]},
        {"metric": "min_eri_state_noise", "value": min_eri_row["state_noise"]},
        {"metric": "min_eri_coupling_noise", "value": min_eri_row["coupling_noise"]},
    ])

    fig_manifest_out = fig_manifest.copy()

    core_findings.to_csv(OUT_CORE, index=False)
    metric_summary.to_csv(OUT_METRIC, index=False)
    fig_manifest_out.to_csv(OUT_FIG_MANIFEST, index=False)

    # Markdown report
    md = f"""---
title: "SRFM Quantum Phase15: Adaptive Structural Survival Metrics and Metastable Basin Dynamics"
author: "Yoichi Tsujisawa"
date: "{date.today().isoformat()}"
geometry: margin=1in
fontsize: 11pt
---

# Abstract

SRFM Quantum Phase15 develops phenomenological diagnostic metrics for adaptive structural survival in metastable basin space. Building on Phase13 topology-only memory and Phase14 adaptive basin geometry, this phase converts basin-level memory behavior into measurable structural survival, erosion risk, basin competition, redistribution, and diagnostic regime labels.

The main result is that structural memory does not primarily transition into direct erasure across the tested perturbation grid. Instead, the dominant regime is metastable redistribution, with secondary deep-survival and stable partial-retention regimes. This supports the interpretation that topology-memory degradation proceeds by gradual erosion and probabilistic redistribution rather than abrupt collapse.

# 1. Background and Purpose

Phase13 established persistent topology-only memory: observable transport output can converge while coupling topology retains path-dependent structure. Phase14 then showed that this memory lives in broad metastable basin geometries, where perturbations redistribute memory states rather than producing a sharp collapse boundary.

Phase15 asks:

**How can adaptive structural survival be measured, classified, and visualized in metastable basin space?**

The goal is not to introduce IBM hardware validation yet. Hardware-constrained validation is reserved for Phase16. Phase15 instead completes the diagnostic-theory layer required before physical-noise validation.

![Phase14 to Phase15 conceptual transition.](figures/figure1_phase14_to_phase15_concept_map.png){{ width=95% }}

# 2. Input Data and Granularity Preservation

Phase15 imports Phase14 outputs while preserving data granularity.

The main inputs are:

- case-level basin-coordinate landscape: 1428 rows
- perturbation noise-grid diagnostics: 64 grid points
- global metric summaries
- Phase14 figure and finding manifests

A key methodological rule is that Phase15 does not force incompatible granularities into a single table. Instead, it keeps:

1. case-level memory landscape,
2. noise-grid diagnostic landscape,
3. global summary metrics.

This preserves future compatibility with diagnostic analyzers while keeping the public framing research-first.

# 3. Diagnostic Metrics

Phase15 introduces the following phenomenological metrics.

## 3.1 Structural Survival Score

Structural Survival Score, abbreviated SSS, summarizes the degree to which structural memory remains supported under perturbation. It combines survival mass, topology persistence, redistribution stability, erasure suppression, and boundary stability.

It is not claimed as a universal law. It is a diagnostic composite designed to summarize structural survival in the tested basin landscape.

![Structural Survival Score map.](figures/figure2_structural_survival_score_map.png){{ width=88% }}

The mean SSS is **{fmt(mean_sss)}**, with minimum **{fmt(min_sss)}** and maximum **{fmt(max_sss)}**.

## 3.2 Erosion Risk Index

Erosion Risk Index, abbreviated ERI, measures pressure toward degradation and erasure. It combines direct erasure, degradation, boundary fragility, and basin competition.

![Erosion Risk Index heatmap.](figures/figure3_erosion_risk_heatmap.png){{ width=88% }}

The mean ERI is **{fmt(mean_eri)}**, with maximum **{fmt(max_eri)}**. The maximum erosion point occurs at state noise **{fmt(max_eri_row["state_noise"])}** and coupling noise **{fmt(max_eri_row["coupling_noise"])}**.

Importantly, the maximum observed erasure mass remains **{fmt(max_erasure_mass)}**, supporting an erosion interpretation rather than a direct collapse interpretation.

## 3.3 Basin Competition Index

The Basin Competition Index captures the degree of multi-state competition among survived, partial, weak, and erased memory states. The mean BCI is **{fmt(mean_bci)}**, with maximum **{fmt(max_bci)}**.

High basin competition indicates that perturbation does not merely switch memory between alive and erased states. Instead, memory occupies a redistribution landscape.

## 3.4 Redistribution Profile

The Redistribution Profile keeps the full four-state transition vector:

- survived memory
- partial retention
- weak competition
- memory erased

![Memory-state redistribution profile by coupling noise.](figures/figure4_redistribution_profile_by_coupling_noise.png){{ width=90% }}

The mean redistribution profile is:

- survived memory: **{fmt(mean_survived)}**
- partial retention: **{fmt(mean_partial)}**
- weak competition: **{fmt(mean_weak)}**
- memory erased: **{fmt(mean_erased)}**

The dominant memory state is **{dominant_memory_state}**, appearing in **{dominant_memory_count} / {n_grid}** grid points.

# 4. Diagnostic Regime Classification

Phase15 classifies the perturbation grid into diagnostic regimes.

The observed regimes are:

- metastable redistribution zone: **{meta_count} / {n_grid}**
- deep survival structure: **{deep_count} / {n_grid}**
- stable partial retention: **{partial_count} / {n_grid}**

No erasure-sensitive regime dominates the final diagnostic classification.

![Phase15 diagnostic regime map.](figures/figure5_diagnostic_regime_map.png){{ width=90% }}

The dominant diagnostic regime is **{dominant_regime}**, occupying **{dominant_regime_count} / {n_grid}** grid points, or **{fmt(dominant_regime_ratio)}** of the tested perturbation grid.

# 5. Survival-Erosion Relation

The relationship between SSS and ERI is strongly negative.

![Structural survival vs erosion risk.](figures/figure6_structural_survival_vs_erosion.png){{ width=88% }}

The Pearson correlation between SSS and ERI is **{fmt(corr_sss_eri)}**.

This relation supports a survival-erosion duality: as erosion pressure increases, structural survival decreases. However, the relationship does not indicate abrupt collapse. Instead, it forms a continuous erosion manifold, with a zero-noise survival anchor separated from the broader metastable redistribution regime.

# 6. Core Findings

| ID | Finding | Metric | Value |
|---|---|---:|---:|
"""

    for _, r in core_findings.iterrows():
        value = r["value"]
        if isinstance(value, (float, np.floating)):
            value_s = fmt(value)
        else:
            value_s = str(value)
        md += f"| {r['finding_id']} | {r['finding']} | {r['metric']} | {value_s} |\n"

    md += f"""

# 7. Interpretation

Phase15 shows that adaptive structural memory in SRFM Quantum systems is best interpreted as a metastable redistribution process rather than a binary survival-collapse process.

The key interpretation is:

**Persistent topology-memory basins degrade through gradual erosion and probabilistic redistribution, with partial retention acting as the dominant intermediate memory state.**

This extends the Phase14 conclusion. Phase14 identified broad metastable basin geometry. Phase15 makes that geometry measurable through diagnostic survival, erosion, competition, and redistribution metrics.

# 8. Relation to Phase16

Phase15 intentionally does not include IBM hardware validation. The next natural step is Phase16:

**Hardware-Constrained SRFM Diagnostic Validation on IBM Quantum Systems**

Phase16 should test whether the diagnostic structures introduced here remain interpretable under realistic IBM Quantum hardware noise.

Candidate validation targets include:

- whether the SSS-ERI relation remains stable under hardware noise,
- whether low-coupling survival regions remain distinguishable,
- whether redistribution remains more common than direct erasure,
- whether diagnostic regimes drift under hardware-constrained measurement.

# 9. Safe Claims and Limitations

Safe claims:

1. Phase15 develops phenomenological diagnostic metrics for structural survival in metastable basin space.
2. The tested perturbation grid is dominated by metastable redistribution, not direct erasure.
3. Partial retention is the dominant memory-state outcome across the grid.
4. Structural Survival Score and Erosion Risk Index show a strong negative relationship.
5. No hardware validation is claimed in this phase.
6. The metrics are diagnostic composites, not universal physical laws.

Limitations:

- The results are derived from Phase14 perturbation-grid outputs.
- The diagnostic metrics are phenomenological.
- No IBM hardware validation is included.
- The tested grid is finite.
- The results should not be interpreted as quantum error correction, topological protection, or quantum advantage.

# 10. Conclusion

SRFM Quantum Phase15 converts adaptive basin geometry into a structural survival diagnostic framework. The central result is that memory degradation is not dominated by abrupt collapse. Instead, adaptive structural memory primarily occupies metastable redistribution regimes, with partial retention acting as the dominant intermediate state.

This provides a clean theoretical bridge from Phase14 basin geometry to Phase16 hardware-constrained validation.
"""

    OUT_MD.write_text(md, encoding="utf-8")

    print("Step07 complete.")
    print(f"Core findings: {OUT_CORE}")
    print(f"Metric summary: {OUT_METRIC}")
    print(f"Figure manifest: {OUT_FIG_MANIFEST}")
    print(f"Markdown summary: {OUT_MD}")


if __name__ == "__main__":
    main()