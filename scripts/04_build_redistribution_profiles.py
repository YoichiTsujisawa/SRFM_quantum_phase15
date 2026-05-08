from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
RESULTS_DIR = ROOT / "results"

INPUT = RESULTS_DIR / "phase15_step03_erosion_risk_index.csv"

OUT_PROFILE = RESULTS_DIR / "phase15_step04_redistribution_profiles.csv"
OUT_SUMMARY = RESULTS_DIR / "phase15_step04_redistribution_summary.csv"
OUT_BY_COUPLING = RESULTS_DIR / "phase15_step04_redistribution_by_coupling_noise.csv"
OUT_BY_STATE = RESULTS_DIR / "phase15_step04_redistribution_by_state_noise.csv"

EPS = 1e-12


def entropy4(row):
    p = np.array([
        row["rp_survived"],
        row["rp_partial"],
        row["rp_weak"],
        row["rp_erased"],
    ], dtype=float)

    p = np.clip(p, EPS, 1.0)
    p = p / p.sum()

    return float(-(p * np.log(p)).sum())


def classify_dominant_state(row) -> str:
    states = {
        "survived": row["rp_survived"],
        "partial": row["rp_partial"],
        "weak": row["rp_weak"],
        "erased": row["rp_erased"],
    }
    return max(states, key=states.get)


def classify_redistribution_regime(row) -> str:
    survived = row["rp_survived"]
    partial = row["rp_partial"]
    weak = row["rp_weak"]
    erased = row["rp_erased"]
    entropy_norm = row["redistribution_entropy_norm"]
    survival_mass = survived + partial

    if survived >= 0.50 and erased <= 0.10:
        return "survival_state_dominant"
    if survival_mass >= 0.70 and partial >= 0.30:
        return "partial_retention_supported"
    if entropy_norm >= 0.90 and erased < 0.25:
        return "high_entropy_redistribution"
    if erased >= 0.20:
        return "erasure_sensitive_redistribution"
    if weak >= 0.30:
        return "weak_memory_redistribution"
    return "mixed_redistribution"


def main():
    print("=== SRFM Quantum Phase15 Step04 ===")
    print("Building memory-state redistribution profiles...")

    if not INPUT.exists():
        raise FileNotFoundError(f"Missing input: {INPUT}")

    df = pd.read_csv(INPUT)

    required = [
        "state_noise",
        "coupling_noise",
        "rp_survived",
        "rp_partial",
        "rp_weak",
        "rp_erased",
        "structural_survival_score",
        "erosion_risk_index",
        "basin_competition_index",
    ]

    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Normalize profile just in case.
    profile_sum = (
        df["rp_survived"]
        + df["rp_partial"]
        + df["rp_weak"]
        + df["rp_erased"]
    )

    df["rp_sum_before_norm"] = profile_sum

    for col in ["rp_survived", "rp_partial", "rp_weak", "rp_erased"]:
        df[col] = np.where(profile_sum.abs() > EPS, df[col] / profile_sum, df[col])

    df["redistribution_entropy"] = df.apply(entropy4, axis=1)
    df["redistribution_entropy_norm"] = df["redistribution_entropy"] / np.log(4)

    df["redistribution_survival_mass"] = df["rp_survived"] + df["rp_partial"]
    df["redistribution_loss_mass"] = df["rp_weak"] + df["rp_erased"]

    df["redistribution_degradation_mass"] = (
        0.00 * df["rp_survived"]
        + 0.50 * df["rp_partial"]
        + 0.75 * df["rp_weak"]
        + 1.00 * df["rp_erased"]
    )

    df["redistribution_stability_index"] = (
        1.00 * df["rp_survived"]
        + 0.70 * df["rp_partial"]
        + 0.30 * df["rp_weak"]
        + 0.00 * df["rp_erased"]
    )

    df["redistribution_erasure_pressure"] = (
        0.70 * df["rp_erased"]
        + 0.30 * df["rp_weak"]
    )

    df["dominant_memory_state"] = df.apply(classify_dominant_state, axis=1)
    df["redistribution_regime"] = df.apply(classify_redistribution_regime, axis=1)

    # Summary
    summary_rows = []

    metric_cols = [
        "rp_survived",
        "rp_partial",
        "rp_weak",
        "rp_erased",
        "redistribution_entropy",
        "redistribution_entropy_norm",
        "redistribution_survival_mass",
        "redistribution_loss_mass",
        "redistribution_degradation_mass",
        "redistribution_stability_index",
        "redistribution_erasure_pressure",
        "structural_survival_score",
        "erosion_risk_index",
        "basin_competition_index",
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

    regime_counts = df["redistribution_regime"].value_counts().reset_index()
    regime_counts.columns = ["redistribution_regime", "count"]
    regime_counts["ratio"] = regime_counts["count"] / len(df)

    state_counts = df["dominant_memory_state"].value_counts().reset_index()
    state_counts.columns = ["dominant_memory_state", "count"]
    state_counts["ratio"] = state_counts["count"] / len(df)

    for _, r in regime_counts.iterrows():
        summary_rows.append({
            "metric": f"regime_count:{r['redistribution_regime']}",
            "count": int(r["count"]),
            "mean": float(r["ratio"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        })

    for _, r in state_counts.iterrows():
        summary_rows.append({
            "metric": f"dominant_state_count:{r['dominant_memory_state']}",
            "count": int(r["count"]),
            "mean": float(r["ratio"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        })

    # Headline max entropy point.
    max_entropy_row = df.loc[df["redistribution_entropy_norm"].idxmax()]
    summary_rows.extend([
        {
            "metric": "headline:max_redistribution_entropy_norm",
            "count": 1,
            "mean": float(max_entropy_row["redistribution_entropy_norm"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
        {
            "metric": "headline:max_entropy_state_noise",
            "count": 1,
            "mean": float(max_entropy_row["state_noise"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
        {
            "metric": "headline:max_entropy_coupling_noise",
            "count": 1,
            "mean": float(max_entropy_row["coupling_noise"]),
            "median": np.nan,
            "std": np.nan,
            "min": np.nan,
            "max": np.nan,
        },
    ])

    summary = pd.DataFrame(summary_rows)

    by_coupling = df.groupby("coupling_noise", dropna=False).agg(
        n=("coupling_noise", "size"),
        mean_rp_survived=("rp_survived", "mean"),
        mean_rp_partial=("rp_partial", "mean"),
        mean_rp_weak=("rp_weak", "mean"),
        mean_rp_erased=("rp_erased", "mean"),
        mean_entropy_norm=("redistribution_entropy_norm", "mean"),
        mean_survival_mass=("redistribution_survival_mass", "mean"),
        mean_loss_mass=("redistribution_loss_mass", "mean"),
        mean_sss=("structural_survival_score", "mean"),
        mean_eri=("erosion_risk_index", "mean"),
    ).reset_index()

    by_state = df.groupby("state_noise", dropna=False).agg(
        n=("state_noise", "size"),
        mean_rp_survived=("rp_survived", "mean"),
        mean_rp_partial=("rp_partial", "mean"),
        mean_rp_weak=("rp_weak", "mean"),
        mean_rp_erased=("rp_erased", "mean"),
        mean_entropy_norm=("redistribution_entropy_norm", "mean"),
        mean_survival_mass=("redistribution_survival_mass", "mean"),
        mean_loss_mass=("redistribution_loss_mass", "mean"),
        mean_sss=("structural_survival_score", "mean"),
        mean_eri=("erosion_risk_index", "mean"),
    ).reset_index()

    df.to_csv(OUT_PROFILE, index=False)
    summary.to_csv(OUT_SUMMARY, index=False)
    by_coupling.to_csv(OUT_BY_COUPLING, index=False)
    by_state.to_csv(OUT_BY_STATE, index=False)

    print("Step04 complete.")
    print(f"Profiles: {OUT_PROFILE} rows={len(df)}")
    print(f"Summary: {OUT_SUMMARY} rows={len(summary)}")
    print(f"By coupling noise: {OUT_BY_COUPLING} rows={len(by_coupling)}")
    print(f"By state noise: {OUT_BY_STATE} rows={len(by_state)}")
    print("")
    print("Redistribution regime counts:")
    print(regime_counts.to_string(index=False))
    print("")
    print("Dominant memory-state counts:")
    print(state_counts.to_string(index=False))


if __name__ == "__main__":
    main()