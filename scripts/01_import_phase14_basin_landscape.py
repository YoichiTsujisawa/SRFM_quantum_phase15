from pathlib import Path
import pandas as pd
import json

ROOT = Path(r"E:\SRFM_QUANTUM_PHASE15")
DATA_DIR = ROOT / "data" / "phase14_import"
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED_FILES = {
    "case_level": "phase14_step02_basin_coordinates.csv",
    "basin_entropy": "phase14_step03_basin_entropy.csv",
    "entropy_by_noise": "phase14_step03_entropy_by_noise.csv",
    "transition_by_noise": "phase14_step04_transition_by_noise.csv",
    "transition_matrix": "phase14_step04_transition_matrix.csv",
    "transition_edges": "phase14_step04_transition_graph_edges.csv",
    "boundary_thickness": "phase14_step05_boundary_thickness.csv",
    "collapse_thresholds": "phase14_step05_collapse_thresholds.csv",
    "boundary_headline": "phase14_step05_boundary_headline_summary.csv",
    "core_findings": "phase14_step07_core_findings_summary.csv",
    "metric_summary": "phase14_step07_metric_summary.csv",
}

OPTIONAL_FILES = {
    "entropy_by_memory_class": "phase14_step03_entropy_by_memory_class.csv",
    "transition_by_basin_class": "phase14_step04_transition_by_basin_class.csv",
    "basin_class_summary": "phase14_step02_basin_class_summary.csv",
    "basin_coordinate_summary": "phase14_step02_basin_coordinate_summary.csv",
    "figure_manifest": "phase14_step06_figure_manifest.csv",
}


def read_csv_checked(filename: str, required: bool = True) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        if required:
            raise FileNotFoundError(f"Required file not found: {path}")
        return pd.DataFrame()
    return pd.read_csv(path)


def normalize_noise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preserve Phase14 granularity while standardizing common noise coordinate names.
    Expected columns are likely state_noise and coupling_noise.
    """
    out = df.copy()

    rename_map = {}
    for col in out.columns:
        c = col.lower()
        if c in {"state_noise", "m_noise", "state_sigma"}:
            rename_map[col] = "state_noise"
        elif c in {"coupling_noise", "c_noise", "coupling_sigma"}:
            rename_map[col] = "coupling_noise"

    out = out.rename(columns=rename_map)
    return out


def build_case_level_landscape(tables: dict) -> pd.DataFrame:
    """
    Case-level landscape:
    Phase14 basin coordinate table is the canonical 1428-row case-level table.

    Do NOT merge noise-grid diagnostics here.
    """
    case_df = tables["case_level"].copy()

    case_df["phase15_granularity"] = "case_level"
    case_df["phase15_source"] = "phase14_step02_basin_coordinates"

    return case_df


def build_noise_grid_landscape(tables: dict) -> pd.DataFrame:
    """
    Noise-grid diagnostic landscape:
    Preserve 64-point perturbation-grid structure.

    Merge only tables that share state_noise/coupling_noise coordinates.
    """
    candidates = {
        "basin_entropy": tables["basin_entropy"],
        "entropy_by_noise": tables["entropy_by_noise"],
        "transition_by_noise": tables["transition_by_noise"],
        "boundary_thickness": tables["boundary_thickness"],
    }

    normalized = {}
    for name, df in candidates.items():
        if df.empty:
            continue
        df2 = normalize_noise_columns(df)
        if {"state_noise", "coupling_noise"}.issubset(df2.columns):
            normalized[name] = df2

    if not normalized:
        return pd.DataFrame()

    # Start from boundary_thickness if available because it usually defines the 64-grid boundary regime.
    if "boundary_thickness" in normalized:
        merged = normalized["boundary_thickness"].copy()
        base_name = "boundary_thickness"
    else:
        base_name = list(normalized.keys())[0]
        merged = normalized[base_name].copy()

    for name, df in normalized.items():
        if name == base_name:
            continue

        overlap_cols = set(merged.columns).intersection(df.columns)
        key_cols = {"state_noise", "coupling_noise"}
        duplicate_cols = list(overlap_cols - key_cols)

        df_merge = df.drop(columns=duplicate_cols, errors="ignore")
        merged = merged.merge(
            df_merge,
            on=["state_noise", "coupling_noise"],
            how="outer",
            suffixes=("", f"_{name}"),
        )

    merged["phase15_granularity"] = "noise_grid"
    merged["phase15_source"] = "phase14_step03_04_05_noise_grid"

    return merged


def build_global_metrics(tables: dict, optional_tables: dict) -> pd.DataFrame:
    """
    Global metrics:
    Store headline/global summary tables without forcing them into case/noise granularity.
    """
    rows = []

    def append_table_summary(table_name: str, df: pd.DataFrame, required: bool):
        rows.append({
            "table_name": table_name,
            "required": required,
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": json.dumps(list(df.columns), ensure_ascii=False),
        })

    for name, df in tables.items():
        append_table_summary(name, df, True)

    for name, df in optional_tables.items():
        append_table_summary(name, df, False)

    return pd.DataFrame(rows)


def build_import_summary(tables: dict, optional_tables: dict,
                         case_df: pd.DataFrame,
                         noise_df: pd.DataFrame,
                         global_df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    for name, filename in REQUIRED_FILES.items():
        df = tables[name]
        rows.append({
            "file_key": name,
            "filename": filename,
            "required": True,
            "found": True,
            "rows": len(df),
            "columns": len(df.columns),
        })

    for name, filename in OPTIONAL_FILES.items():
        df = optional_tables[name]
        rows.append({
            "file_key": name,
            "filename": filename,
            "required": False,
            "found": not df.empty,
            "rows": len(df),
            "columns": len(df.columns) if not df.empty else 0,
        })

    rows.extend([
        {
            "file_key": "phase15_case_level_output",
            "filename": "phase15_step01_case_level_landscape.csv",
            "required": True,
            "found": True,
            "rows": len(case_df),
            "columns": len(case_df.columns),
        },
        {
            "file_key": "phase15_noise_grid_output",
            "filename": "phase15_step01_noise_grid_landscape.csv",
            "required": True,
            "found": True,
            "rows": len(noise_df),
            "columns": len(noise_df.columns),
        },
        {
            "file_key": "phase15_global_metrics_output",
            "filename": "phase15_step01_global_metrics.csv",
            "required": True,
            "found": True,
            "rows": len(global_df),
            "columns": len(global_df.columns),
        },
    ])

    return pd.DataFrame(rows)


def main():
    print("=== SRFM Quantum Phase15 Step01 ===")
    print("Importing Phase14 basin landscape...")
    print(f"DATA_DIR: {DATA_DIR}")

    tables = {
        key: read_csv_checked(filename, required=True)
        for key, filename in REQUIRED_FILES.items()
    }

    optional_tables = {
        key: read_csv_checked(filename, required=False)
        for key, filename in OPTIONAL_FILES.items()
    }

    case_df = build_case_level_landscape(tables)
    noise_df = build_noise_grid_landscape(tables)
    global_df = build_global_metrics(tables, optional_tables)

    import_summary = build_import_summary(
        tables=tables,
        optional_tables=optional_tables,
        case_df=case_df,
        noise_df=noise_df,
        global_df=global_df,
    )

    case_out = RESULTS_DIR / "phase15_step01_case_level_landscape.csv"
    noise_out = RESULTS_DIR / "phase15_step01_noise_grid_landscape.csv"
    global_out = RESULTS_DIR / "phase15_step01_global_metrics.csv"
    summary_out = RESULTS_DIR / "phase15_step01_import_summary.csv"

    case_df.to_csv(case_out, index=False)
    noise_df.to_csv(noise_out, index=False)
    global_df.to_csv(global_out, index=False)
    import_summary.to_csv(summary_out, index=False)

    print("")
    print("Step01 complete.")
    print(f"Case-level landscape: {case_out} rows={len(case_df)}")
    print(f"Noise-grid landscape: {noise_out} rows={len(noise_df)}")
    print(f"Global metrics: {global_out} rows={len(global_df)}")
    print(f"Import summary: {summary_out} rows={len(import_summary)}")

    print("")
    print("Granularity preserved:")
    print("- case_level: Phase14 basin coordinates, expected around 1428 rows")
    print("- noise_grid: perturbation grid diagnostics, expected around 64 rows")
    print("- global_metrics: table-level summaries only")


if __name__ == "__main__":
    main()