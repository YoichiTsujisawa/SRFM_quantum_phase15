from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
RESULTS_DIR = ROOT / "results"

INPUT = RESULTS_DIR / "phase15_step04_redistribution_profiles.csv"

OUT_REGIMES = RESULTS_DIR / "phase15_step05_diagnostic_regimes.csv"
OUT_SUMMARY = RESULTS_DIR / "phase15_step05_regime_summary.csv"
OUT_MATRIX = RESULTS_DIR / "phase15_step05_regime_cross_matrix.csv"

EPS = 1e-12


def classify_final_regime(row) -> str:
    sss = row["structural_survival_score"]
    eri = row["erosion_risk_index"]
    bci = row["basin_competition_index"]
    surv = row["rp_survived"]
    partial = row["rp_partial"]
    weak = row["rp_weak"]
    erased = row["rp_erased"]
    entropy = row["redistribution_entropy_norm"]
    boundary = row["boundary_fragility"]

    if sss >= 0.75 and eri <= 0.35 and surv >= 0.45:
        return "deep_survival_structure"

    if (surv + partial) >= 0.70 and partial >= 0.30 and erased < 0.18:
        return "stable_partial_retention"

    if entropy >= 0.90 and bci >= 0.85 and erased < 0.25:
        return "metastable_redistribution_zone"

    if eri >= 0.65 and boundary >= 0.75:
        return "erosion_prone_boundary"

    if erased >= 0.20:
        return "erasure_sensitive_region"

    if weak >= 0.25:
        return "weak_memory_competition_region"

    return "mixed_diagnostic_region"


def classify_survival_axis(row) -> str:
    sss = row["structural_survival_score"]
    if sss >= 0.75:
        return "high_survival"
    if sss >= 0.60:
        return "moderate_survival"
    if sss >= 0.45:
        return "low_moderate_survival"
    return "low_survival"


def classify_erosion_axis(row) -> str:
    eri = row["erosion_risk_index"]
    if eri >= 0.65:
        return "high_erosion_pressure"
    if eri >= 0.50:
        return "moderate_erosion_pressure"
    if eri >= 0.35:
        return "low_moderate_erosion_pressure"
    return "low_erosion_pressure"


def classify_competition_axis(row) -> str:
    bci = row["basin_competition_index"]
    if bci >= 0.90:
        return "near_max_competition"
    if bci >= 0.75:
        return "high_competition"
    if bci >= 0.50:
        return "moderate_competition"
    return "low_competition"


def main():
    print("=== SRFM Quantum Phase15 Step05 ===")
    print("Classifying diagnostic regimes...")

    if not INPUT.exists():
        raise FileNotFoundError(f"Missing input: {INPUT}")

    df = pd.read_csv(INPUT)

    required = [
        "state_noise",
        "coupling_noise",
        "structural_survival_score",
        "erosion_risk_index",
        "basin_competition_index",
        "boundary_fragility",
        "rp_survived",
        "rp_partial",
        "rp_weak",
        "rp_erased",
        "redistribution_entropy_norm",
        "redistribution_regime",
        "erosion_regime",
        "structural_survival_regime",
    ]

    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["phase15_diagnostic_regime"] = df.apply(classify_final_regime, axis=1)
    df["survival_axis"] = df.apply(classify_survival_axis, axis=1)
    df["erosion_axis"] = df.apply(classify_erosion_axis, axis=1)
    df["competition_axis"] = df.apply(classify_competition_axis, axis=1)

    df["diagnostic_vector"] = (
        df["survival_axis"]
        + " | "
        + df["erosion_axis"]
        + " | "
        + df["competition_axis"]
    )

    # Analyzer-compatible numeric compact label.
    regime_order = {
        "deep_survival_structure": 0,
        "stable_partial_retention": 1,
        "metastable_redistribution_zone": 2,
        "erosion_prone_boundary": 3,
        "erasure_sensitive_region": 4,
        "weak_memory_competition_region": 5,
        "mixed_diagnostic_region": 6,
    }

    df["phase15_diagnostic_regime_id"] = df["phase15_diagnostic_regime"].map(regime_order)

    # A compact diagnostic confidence:
    # High confidence if one condition strongly dominates; lower in mixed high entropy regions.
    max_profile = df[["rp_survived", "rp_partial", "rp_weak", "rp_erased"]].max(axis=1)
    df["diagnostic_profile_dominance"] = max_profile
    df["diagnostic_uncertainty"] = df["redistribution_entropy_norm"].clip(0, 1)
    df["diagnostic_confidence_proxy"] = (
        0.60 * df["diagnostic_profile_dominance"]
        + 0.40 * (1.0 - df["diagnostic_uncertainty"])
    ).clip(0, 1)

    # Summary
    summary_rows = []

    regime_counts = df["phase15_diagnostic_regime"].value_counts().reset_index()
    regime_counts.columns = ["phase15_diagnostic_regime", "count"]
    regime_counts["ratio"] = regime_counts["count"] / len(df)

    for _, r in regime_counts.iterrows():
        summary_rows.append({
            "metric": f"diagnostic_regime_count:{r['phase15_diagnostic_regime']}",
            "count": int(r["count"]),
            "mean": float(r["ratio"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        })

    axis_cols = [
        "survival_axis",
        "erosion_axis",
        "competition_axis",
    ]

    for axis in axis_cols:
        counts = df[axis].value_counts().reset_index()
        counts.columns = [axis, "count"]
        counts["ratio"] = counts["count"] / len(df)

        for _, r in counts.iterrows():
            summary_rows.append({
                "metric": f"{axis}_count:{r[axis]}",
                "count": int(r["count"]),
                "mean": float(r["ratio"]),
                "median": np.nan,
                "std": np.nan,
                "min": np.nan,
                "max": np.nan,
            })

    metric_cols = [
        "structural_survival_score",
        "erosion_risk_index",
        "basin_competition_index",
        "redistribution_entropy_norm",
        "diagnostic_profile_dominance",
        "diagnostic_uncertainty",
        "diagnostic_confidence_proxy",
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

    # Headline safe claims.
    dominant_regime = regime_counts.iloc[0]
    summary_rows.append({
        "metric": "headline:dominant_phase15_diagnostic_regime",
        "count": int(dominant_regime["count"]),
        "mean": float(dominant_regime["ratio"]),
        "median": np.nan,
        "std": np.nan,
        "min": np.nan,
        "max": np.nan,
    })

    summary = pd.DataFrame(summary_rows)

    cross = pd.crosstab(
        df["phase15_diagnostic_regime"],
        df["dominant_memory_state"],
        normalize=False,
    ).reset_index()

    df.to_csv(OUT_REGIMES, index=False)
    summary.to_csv(OUT_SUMMARY, index=False)
    cross.to_csv(OUT_MATRIX, index=False)

    print("Step05 complete.")
    print(f"Diagnostic regimes: {OUT_REGIMES} rows={len(df)}")
    print(f"Summary: {OUT_SUMMARY} rows={len(summary)}")
    print(f"Cross matrix: {OUT_MATRIX} rows={len(cross)}")
    print("")
    print("Phase15 diagnostic regime counts:")
    print(regime_counts.to_string(index=False))


if __name__ == "__main__":
    main()