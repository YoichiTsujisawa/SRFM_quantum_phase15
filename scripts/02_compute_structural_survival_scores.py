from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
RESULTS_DIR = ROOT / "results"

INPUT_NOISE_GRID = RESULTS_DIR / "phase15_step01_noise_grid_landscape.csv"

OUT_SCORES = RESULTS_DIR / "phase15_step02_structural_survival_scores.csv"
OUT_SUMMARY = RESULTS_DIR / "phase15_step02_sss_summary.csv"


EPS = 1e-12


def minmax(series: pd.Series) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    mn = s.min()
    mx = s.max()
    if pd.isna(mn) or pd.isna(mx) or abs(mx - mn) < EPS:
        return pd.Series(np.zeros(len(s)), index=s.index)
    return (s - mn) / (mx - mn)


def first_existing(df: pd.DataFrame, candidates: list[str], default=np.nan) -> pd.Series:
    for c in candidates:
        if c in df.columns:
            return pd.to_numeric(df[c], errors="coerce")
    return pd.Series(default, index=df.index)


def classify_survival_regime(row) -> str:
    sss = row["structural_survival_score"]
    eri = row["erosion_risk_base"]
    bci = row["basin_competition_index"]

    if sss >= 0.75 and eri <= 0.30:
        return "deep_structural_survival"
    if sss >= 0.60 and eri <= 0.45:
        return "survival_dominant_structure"
    if bci >= 0.80 and eri < 0.65:
        return "metastable_competition_zone"
    if eri >= 0.65:
        return "erosion_prone_boundary"
    if sss < 0.40:
        return "weak_structural_survival"
    return "mixed_structural_response"


def main():
    print("=== SRFM Quantum Phase15 Step02 ===")
    print("Computing structural survival scores...")

    if not INPUT_NOISE_GRID.exists():
        raise FileNotFoundError(f"Missing input: {INPUT_NOISE_GRID}")

    df = pd.read_csv(INPUT_NOISE_GRID)

    # Core Phase14 transition components
    p_survived = first_existing(df, [
        "p_topology_only_memory_survived",
        "topology_only_memory_survived",
        "prob_topology_only_memory_survived",
    ], default=0.0)

    p_partial = first_existing(df, [
        "p_partial_topology_memory",
        "partial_topology_memory",
        "prob_partial_topology_memory",
    ], default=0.0)

    p_weak = first_existing(df, [
        "p_mixed_or_weak_memory",
        "mixed_or_weak_memory",
        "prob_mixed_or_weak_memory",
    ], default=0.0)

    p_erased = first_existing(df, [
        "p_memory_erased",
        "memory_erased",
        "prob_memory_erased",
    ], default=0.0)

    # Phase14 basin / boundary diagnostics
    degradation_index = first_existing(df, [
        "degradation_index",
        "global_degradation_index",
    ], default=np.nan)

    transition_entropy_norm = first_existing(df, [
        "transition_entropy_norm",
        "global_transition_entropy_norm",
        "basin_entropy_norm",
        "entropy_norm",
    ], default=np.nan)

    basin_entropy = first_existing(df, [
        "basin_entropy",
        "transition_entropy",
        "global_transition_entropy",
    ], default=np.nan)

    boundary_thickness = first_existing(df, [
        "boundary_thickness_proxy",
        "boundary_thickness",
    ], default=np.nan)

    survival_mass = first_existing(df, [
        "survival_mass",
        "global_survival_mass",
    ], default=np.nan)

    erasure_mass = first_existing(df, [
        "erasure_mass",
        "global_erasure_mass",
    ], default=np.nan)

    # Reconstruct if missing
    if survival_mass.isna().all():
        survival_mass = p_survived + p_partial

    if erasure_mass.isna().all():
        erasure_mass = p_erased

    if degradation_index.isna().all():
        degradation_index = (0.0 * p_survived) + (0.5 * p_partial) + (0.75 * p_weak) + (1.0 * p_erased)

    if transition_entropy_norm.isna().all():
        probs = np.vstack([
            p_survived.fillna(0).values,
            p_partial.fillna(0).values,
            p_weak.fillna(0).values,
            p_erased.fillna(0).values,
        ]).T
        probs = np.clip(probs, EPS, 1.0)
        probs = probs / probs.sum(axis=1, keepdims=True)
        entropy = -(probs * np.log(probs)).sum(axis=1)
        transition_entropy_norm = pd.Series(entropy / np.log(4), index=df.index)

    if boundary_thickness.isna().all():
        boundary_thickness = transition_entropy_norm.copy()

    # Diagnostic normalized components
    df["survival_mass"] = survival_mass
    df["erasure_mass"] = erasure_mass
    df["degradation_index"] = degradation_index
    df["basin_competition_index"] = transition_entropy_norm.clip(0, 1)
    df["boundary_fragility"] = minmax(boundary_thickness)
    df["boundary_thickness_score"] = minmax(boundary_thickness)

    # Redistribution stability:
    # high if memory stays in survival/partial instead of weak/erased
    df["redistribution_stability"] = (
        1.0 * p_survived
        + 0.70 * p_partial
        + 0.30 * p_weak
        + 0.00 * p_erased
    )

    # Topology persistence:
    # full survival + softened partial memory
    df["topology_persistence"] = (
        1.0 * p_survived
        + 0.60 * p_partial
        + 0.15 * p_weak
        + 0.00 * p_erased
    )

    # Erosion risk base:
    # phenomenological composite; not a universal law
    df["erosion_risk_base"] = (
        0.40 * erasure_mass.fillna(0)
        + 0.35 * minmax(degradation_index).fillna(0)
        + 0.25 * df["boundary_fragility"].fillna(0)
    ).clip(0, 1)

    # Structural Survival Score:
    # survival support minus erasure and boundary fragility.
    df["structural_survival_score"] = (
        0.35 * survival_mass.fillna(0)
        + 0.25 * df["topology_persistence"].fillna(0)
        + 0.20 * df["redistribution_stability"].fillna(0)
        + 0.10 * (1.0 - erasure_mass.fillna(0))
        + 0.10 * (1.0 - df["boundary_fragility"].fillna(0))
    ).clip(0, 1)

    # Keep full redistribution profile explicitly
    df["rp_survived"] = p_survived
    df["rp_partial"] = p_partial
    df["rp_weak"] = p_weak
    df["rp_erased"] = p_erased

    # Preliminary diagnostic regime
    df["structural_survival_regime"] = df.apply(classify_survival_regime, axis=1)

    # Summary
    summary_rows = []
    metrics = [
        "survival_mass",
        "erasure_mass",
        "degradation_index",
        "basin_competition_index",
        "boundary_fragility",
        "boundary_thickness_score",
        "redistribution_stability",
        "topology_persistence",
        "erosion_risk_base",
        "structural_survival_score",
    ]

    for m in metrics:
        s = pd.to_numeric(df[m], errors="coerce")
        summary_rows.append({
            "metric": m,
            "count": int(s.count()),
            "mean": float(s.mean()),
            "median": float(s.median()),
            "std": float(s.std()),
            "min": float(s.min()),
            "max": float(s.max()),
        })

    regime_counts = df["structural_survival_regime"].value_counts().reset_index()
    regime_counts.columns = ["structural_survival_regime", "count"]
    regime_counts["ratio"] = regime_counts["count"] / len(df)

    for _, r in regime_counts.iterrows():
        summary_rows.append({
            "metric": f"regime_count:{r['structural_survival_regime']}",
            "count": int(r["count"]),
            "mean": float(r["ratio"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        })

    summary = pd.DataFrame(summary_rows)

    df.to_csv(OUT_SCORES, index=False)
    summary.to_csv(OUT_SUMMARY, index=False)

    print("Step02 complete.")
    print(f"Output: {OUT_SCORES} rows={len(df)}")
    print(f"Summary: {OUT_SUMMARY} rows={len(summary)}")
    print("")
    print("Regime counts:")
    print(regime_counts.to_string(index=False))


if __name__ == "__main__":
    main()