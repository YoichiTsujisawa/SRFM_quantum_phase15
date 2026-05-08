Write-Host "========================================="
Write-Host "SRFM Quantum Phase15"
Write-Host "Adaptive Structural Survival Metrics"
Write-Host "========================================="
Write-Host ""

$ErrorActionPreference = "Stop"

$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "[1/8] Importing Phase14 basin landscape..."
python "$ROOT\scripts\01_import_phase14_basin_landscape.py"

Write-Host ""
Write-Host "[2/8] Computing Structural Survival Scores..."
python "$ROOT\scripts\02_compute_structural_survival_scores.py"

Write-Host ""
Write-Host "[3/8] Computing Erosion Risk Index..."
python "$ROOT\scripts\03_analyze_erosion_risk_index.py"

Write-Host ""
Write-Host "[4/8] Building redistribution profiles..."
python "$ROOT\scripts\04_build_redistribution_profiles.py"

Write-Host ""
Write-Host "[5/8] Classifying diagnostic regimes..."
python "$ROOT\scripts\05_classify_diagnostic_regimes.py"

Write-Host ""
Write-Host "[6/8] Generating figures..."
python "$ROOT\scripts\06_make_phase15_figures.py"

Write-Host ""
Write-Host "[7/8] Building Markdown summary..."
python "$ROOT\scripts\07_build_phase15_summary_tables.py"

Write-Host ""
Write-Host "[8/8] Building PDF..."

Push-Location "$ROOT\paper"

pandoc phase15_summary.md `
  -o phase15_summary.pdf `
  --pdf-engine=xelatex `
  --toc `
  --number-sections `
  -V mainfont="Times New Roman" `
  -V geometry:margin=1in `
  -V fontsize=11pt

Pop-Location

Write-Host ""
Write-Host "========================================="
Write-Host "Phase15 pipeline complete."
Write-Host "========================================="
Write-Host ""
Write-Host "Outputs:"
Write-Host "$ROOT\paper\phase15_summary.pdf"
Write-Host "$ROOT\paper\phase15_summary.md"
Write-Host "$ROOT\paper\figures"
Write-Host ""