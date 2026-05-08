# SRFM Quantum Phase15

Adaptive Structural Survival Metrics and Metastable Basin Dynamics

## Overview

SRFM Quantum Phase15 develops phenomenological diagnostic metrics for adaptive structural survival in metastable basin space.

Building on:

- Phase13: topology-only memory
- Phase14: adaptive basin geometry

this phase converts metastable basin behavior into measurable structural-survival diagnostics.

The central result is:

> structural memory degradation is dominated by metastable redistribution and gradual erosion rather than abrupt collapse.

Phase15 introduces diagnostic metrics for:

- structural survival
- erosion risk
- basin competition
- redistribution behavior
- metastable regime classification

This phase intentionally focuses on diagnostic theory construction before IBM Quantum hardware validation planned for Phase16.

---

## Core Concepts

### Structural Survival Score (SSS)

A composite diagnostic metric describing the degree of retained structural memory under perturbation.

SSS combines:

- survival persistence
- redistribution stability
- topology retention
- boundary stability
- erasure suppression

---

### Erosion Risk Index (ERI)

A diagnostic metric describing pressure toward structural degradation and erasure.

ERI combines:

- degradation pressure
- boundary fragility
- erasure tendency
- basin competition

---

### Basin Competition Index (BCI)

Measures competition among memory states:

- survived
- partial
- weak
- erased

High BCI indicates redistribution-dominated behavior instead of binary collapse.

---

### Redistribution Profile (RP)

Tracks four-state redistribution probabilities:

- survived_memory
- partial_retention
- weak_competition
- memory_erased

---

## Main Findings

### Dominant Regime

The perturbation grid is dominated by:

- metastable redistribution zone

rather than direct erasure.

Observed regime ratios:

| Regime | Ratio |
|---|---:|
| metastable redistribution | 0.750000 |
| deep survival structure | 0.125000 |
| stable partial retention | 0.125000 |

---

### Partial Retention Dominance

The dominant redistribution state is:

- partial retention

appearing in:

- 43 / 64 perturbation-grid points

This supports gradual redistribution rather than abrupt collapse.

---

### Survival–Erosion Duality

Structural Survival Score and Erosion Risk Index exhibit a strong negative relation:

- corr(SSS, ERI) = -0.995947

This forms a continuous erosion manifold instead of a sharp collapse transition.

---

## Repository Structure

```text
SRFM_QUANTUM_PHASE15/
│
├─data/
│   └─phase14_import/
│       ├─phase14_step02_basin_class_summary.csv
│       ├─phase14_step02_basin_coordinates.csv
│       ├─phase14_step02_basin_coordinate_summary.csv
│       ├─phase14_step03_basin_entropy.csv
│       ├─phase14_step03_entropy_by_memory_class.csv
│       ├─phase14_step03_entropy_by_noise.csv
│       ├─phase14_step04_transition_by_basin_class.csv
│       ├─phase14_step04_transition_by_noise.csv
│       ├─phase14_step04_transition_graph_edges.csv
│       ├─phase14_step04_transition_matrix.csv
│       ├─phase14_step05_boundary_headline_summary.csv
│       ├─phase14_step05_boundary_thickness.csv
│       ├─phase14_step05_collapse_thresholds.csv
│       ├─phase14_step06_figure_manifest.csv
│       ├─phase14_step07_core_findings_summary.csv
│       └─phase14_step07_metric_summary.csv
│
├─paper/
│   ├─phase15_summary.md
│   ├─phase15_summary.pdf
│   │
│   ├─figures/
│   │   ├─figure1_phase14_to_phase15_concept_map.png
│   │   ├─figure2_structural_survival_score_map.png
│   │   ├─figure3_erosion_risk_heatmap.png
│   │   ├─figure4_redistribution_profile_by_coupling_noise.png
│   │   ├─figure5_diagnostic_regime_map.png
│   │   └─figure6_structural_survival_vs_erosion.png
│   │
│   └─reference_phase14/
│       ├─phase14_interim_summary.md
│       ├─phase14_interim_summary.pdf
│       ├─figure1_basin_coordinate_map.png
│       ├─figure5_survival_erasure_vs_noise.png
│       └─figure7_boundary_thickness_heatmap.png
│
├─results/
│   ├─phase15_step01_case_level_landscape.csv
│   ├─phase15_step01_global_metrics.csv
│   ├─phase15_step01_import_summary.csv
│   ├─phase15_step01_noise_grid_landscape.csv
│   ├─phase15_step02_sss_summary.csv
│   ├─phase15_step02_structural_survival_scores.csv
│   ├─phase15_step03_erosion_risk_index.csv
│   ├─phase15_step03_erosion_risk_summary.csv
│   ├─phase15_step03_metric_correlations.csv
│   ├─phase15_step03_top_erosion_risk_points.csv
│   ├─phase15_step04_redistribution_by_coupling_noise.csv
│   ├─phase15_step04_redistribution_by_state_noise.csv
│   ├─phase15_step04_redistribution_profiles.csv
│   ├─phase15_step04_redistribution_summary.csv
│   ├─phase15_step05_diagnostic_regimes.csv
│   ├─phase15_step05_regime_cross_matrix.csv
│   ├─phase15_step05_regime_summary.csv
│   ├─phase15_step06_figure_manifest.csv
│   ├─phase15_step07_core_findings_summary.csv
│   ├─phase15_step07_figure_manifest.csv
│   └─phase15_step07_metric_summary.csv
│
├─scripts/
│   ├─01_import_phase14_basin_landscape.py
│   ├─02_compute_structural_survival_scores.py
│   ├─03_analyze_erosion_risk_index.py
│   ├─04_build_redistribution_profiles.py
│   ├─05_classify_diagnostic_regimes.py
│   ├─06_make_phase15_figures.py
│   ├─07_build_phase15_summary_tables.py
│   └─08_build_phase15_pdf.ps1
│
├─LICENSE
├─README.md
├─requirements.txt
├─run_all.ps1
└─CITATION.cff
```

---

## Reproducibility

The repository is designed to be reproducible.

Typical workflow:

```powershell
python .\scripts\01_import_phase14_basin_landscape.py
python .\scripts\02_compute_structural_survival_scores.py
python .\scripts\03_analyze_erosion_risk_index.py
python .\scripts\04_build_redistribution_profiles.py
python .\scripts\05_classify_diagnostic_regimes.py
python .\scripts\06_make_phase15_figures.py
python .\scripts\07_build_phase15_summary_tables.py
powershell -ExecutionPolicy Bypass -File .\scripts\08_build_phase15_pdf.ps1
```

Or:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all.ps1
```

---

## Relation to Previous Phases

### Phase13

Established:

- topology-only memory persistence

even after observable transport convergence.

---

### Phase14

Showed:

- broad metastable basin geometry
- redistribution-dominated perturbation response
- absence of sharp collapse boundaries

---

### Phase15

Transforms basin geometry into:

- measurable structural survival diagnostics.

---

## Relation to Phase16

Phase15 intentionally avoids hardware claims.

Phase16 is planned as:

> Hardware-Constrained SRFM Diagnostic Validation on IBM Quantum Systems

Candidate validation targets include:

- SSS–ERI relation stability under hardware noise
- redistribution persistence
- low-coupling survival structures
- diagnostic regime drift under real-device perturbation

---

## Safe Claims

This repository does NOT claim:

- quantum error correction
- topological quantum protection
- quantum advantage
- universal physical laws

The metrics introduced here are:

- phenomenological diagnostic composites
- derived from Phase14 perturbation-grid outputs
- intended for structural interpretation

---

## Citation

If you use this work, please cite the repository and associated Zenodo record.

See:

- `CITATION.cff`

---

## Author

Yoichi Tsujisawa

SRFM (Self-Regulating Field Model) Research

---

## License

MIT License