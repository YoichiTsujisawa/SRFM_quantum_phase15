from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
RESULTS_DIR = ROOT / "results"

INPUT = RESULTS_DIR / "phase15_step02_structural_survival_scores.csv"

OUT_ERI = RESULTS_DIR / "phase15_step03_erosion_risk_index.csv"
OUT_SUMMARY = RESULTS_DIR / "phase15_step03_erosion_risk_summary.csv"
OUT_TOP = RESULTS_DIR / "phase15_step03_top_erosion_risk_points.csv"
OUT_CORR = RESULTS_DIR / "phase15_step03_metric_correlations.csv"

EPS = 1e-12


def safe_corr(a: pd.Series, b: pd.Series) -> float:
    aa = pd.to_numeric(a, errors="coerce")
    bb = pd.to_numeric(b, errors="coerce")
    mask = aa.notna() & bb.notna()
    if mask.sum() < 3:
        return np.nan
    if aa[mask].std() < EPS or bb[mask].std() < EPS:
        return np.nan
    return float(aa[mask].corr(bb[mask]))


def minmax(s: pd.Series) -> pd.Series:
    x = pd.to_numeric(s, errors="coerce")
    mn = x.min()
    mx = x.max()
    if pd.isna(mn) or pd.isna(mx) or abs(mx - mn) < EPS:
        return pd.Series(np.zeros(len(x)), index=x.index)
    return (x - mn) / (mx - mn)


def classify_erosion_regime(row) -> str:
    eri = row["erosion_risk_index"]
    sss = row["structural_survival_score"]
    bci = row["basin_competition_index"]
    erased = row["erasure_mass"]

    if eri >= 0.70 and erased >= 0.18:
        return "high_erasure_erosion_point"
    if eri >= 0.60:
        return "erosion_prone_boundary"
    if bci >= 0.85 and 0.45 <= eri < 0.60:
        return "high_competition_erosion_zone"
    if sss >= 0.75 and eri <= 0.35:
        return "deep_survival_low_erosion"
    if sss >= 0.60 and eri <= 0.45:
        return "survival_dominant_low_erosion"
    return "moderate_metastable_erosion"


def main():
    print("=== SRFM Quantum Phase15 Step03 ===")
    print("Analyzing Erosion Risk Index...")

    if not INPUT.exists():
        raise FileNotFoundError(f"Missing input: {INPUT}")

    df = pd.read_csv(INPUT)

    required_cols = [
        "state_noise",
        "coupling_noise",
        "structural_survival_score",
        "erosion_risk_base",
        "survival_mass",
        "erasure_mass",
        "degradation_index",
        "basin_competition_index",
        "boundary_fragility",
        "boundary_thickness_score",
    ]

    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns from Step02 output: {missing}")

    # Refined ERI:
    # explicitly separates direct erasure, degradation, boundary fragility,
    # and metastable competition.
    df["eri_direct_erasure_component"] = pd.to_numeric(df["erasure_mass"], errors="coerce").fillna(0)
    df["eri_degradation_component"] = minmax(df["degradation_index"]).fillna(0)
    df["eri_boundary_component"] = pd.to_numeric(df["boundary_fragility"], errors="coerce").fillna(0)
    df["eri_competition_component"] = pd.to_numeric(df["basin_competition_index"], errors="coerce").fillna(0)

    df["erosion_risk_index"] = (
        0.35 * df["eri_direct_erasure_component"]
        + 0.30 * df["eri_degradation_component"]
        + 0.20 * df["eri_boundary_component"]
        + 0.15 * df["eri_competition_component"]
    ).clip(0, 1)

    # Survival-resistance is not simply 1 - ERI because high competition can coexist with survival.
    df["structural_resistance_index"] = (
        0.45 * pd.to_numeric(df["survival_mass"], errors="coerce").fillna(0)
        + 0.25 * pd.to_numeric(df["topology_persistence"], errors="coerce").fillna(0)
        + 0.20 * (1.0 - df["eri_direct_erasure_component"])
        + 0.10 * (1.0 - df["eri_boundary_component"])
    ).clip(0, 1)

    # Erosion-survival tension:
    # high values mean survival remains high despite erosion pressure.
    df["erosion_survival_tension"] = (
        df["structural_resistance_index"] - df["erosion_risk_index"]
    )

    df["erosion_regime"] = df.apply(classify_erosion_regime, axis=1)

    # Rank erosion points.
    df["erosion_risk_rank"] = df["erosion_risk_index"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    df["structural_survival_rank"] = df["structural_survival_score"].rank(
        ascending=False,
        method="dense"
    ).astype(int)

    # Summary metrics.
    summary_rows = []

    metric_cols = [
        "erosion_risk_index",
        "erosion_risk_base",
        "structural_survival_score",
        "structural_resistance_index",
        "erosion_survival_tension",
        "eri_direct_erasure_component",
        "eri_degradation_component",
        "eri_boundary_component",
        "eri_competition_component",
        "survival_mass",
        "erasure_mass",
        "degradation_index",
        "basin_competition_index",
        "boundary_fragility",
        "boundary_thickness_score",
    ]

    for col in metric_cols:
        s = pd.to_numeric(df[col], errors="coerce")
        summary_rows.append({
            "metric": col,
            "count": int(s.count()),
            "mean": float(s.mean()),
            "median": float(s.median()),
            "std": float(s.std()),
            "min": float(s.min()),
            "max": float(s.max()),
        })

    # Regime counts.
    regime_counts = df["erosion_regime"].value_counts().reset_index()
    regime_counts.columns = ["erosion_regime", "count"]
    regime_counts["ratio"] = regime_counts["count"] / len(df)

    for _, r in regime_counts.iterrows():
        summary_rows.append({
            "metric": f"regime_count:{r['erosion_regime']}",
            "count": int(r["count"]),
            "mean": float(r["ratio"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        })

    # Headline rows.
    max_row = df.loc[df["erosion_risk_index"].idxmax()]
    min_row = df.loc[df["erosion_risk_index"].idxmin()]

    summary_rows.extend([
        {
            "metric": "headline:max_erosion_state_noise",
            "count": 1,
            "mean": float(max_row["state_noise"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
        {
            "metric": "headline:max_erosion_coupling_noise",
            "count": 1,
            "mean": float(max_row["coupling_noise"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
        {
            "metric": "headline:max_erosion_risk_index",
            "count": 1,
            "mean": float(max_row["erosion_risk_index"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
        {
            "metric": "headline:min_erosion_risk_index",
            "count": 1,
            "mean": float(min_row["erosion_risk_index"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
    ])

    summary = pd.DataFrame(summary_rows)

    # Correlation table.
    corr_pairs = [
        ("erosion_risk_index", "structural_survival_score"),
        ("erosion_risk_index", "survival_mass"),
        ("erosion_risk_index", "erasure_mass"),
        ("erosion_risk_index", "degradation_index"),
        ("erosion_risk_index", "basin_competition_index"),
        ("erosion_risk_index", "boundary_fragility"),
        ("structural_survival_score", "basin_competition_index"),
        ("structural_survival_score", "boundary_fragility"),
        ("structural_resistance_index", "erosion_risk_index"),
        ("erosion_survival_tension", "basin_competition_index"),
    ]

    corr_rows = []
    for a, b in corr_pairs:
        corr_rows.append({
            "metric_a": a,
            "metric_b": b,
            "pearson_corr": safe_corr(df[a], df[b]),
        })

    corr = pd.DataFrame(corr_rows)

    top_cols = [
        "state_noise",
        "coupling_noise",
        "erosion_risk_rank",
        "erosion_risk_index",
        "structural_survival_score",
        "structural_resistance_index",
        "erosion_survival_tension",
        "survival_mass",
        "erasure_mass",
        "degradation_index",
        "basin_competition_index",
        "boundary_fragility",
        "boundary_thickness_score",
        "erosion_regime",
        "structural_survival_regime",
    ]

    top = df.sort_values("erosion_risk_index", ascending=False)[top_cols].head(12)

    df.to_csv(OUT_ERI, index=False)
    summary.to_csv(OUT_SUMMARY, index=False)
    top.to_csv(OUT_TOP, index=False)
    corr.to_csv(OUT_CORR, index=False)

    print("Step03 complete.")
    print(f"Output: {OUT_ERI} rows={len(df)}")
    print(f"Summary: {OUT_SUMMARY} rows={len(summary)}")
    print(f"Top erosion points: {OUT_TOP} rows={len(top)}")
    print(f"Correlations: {OUT_CORR} rows={len(corr)}")
    print("")
    print("Erosion regime counts:")
    print(regime_counts.to_string(index=False))
    print("")
    print("Max erosion point:")
    print(top.head(1).to_string(index=False))


if __name__ == "__main__":
    main()