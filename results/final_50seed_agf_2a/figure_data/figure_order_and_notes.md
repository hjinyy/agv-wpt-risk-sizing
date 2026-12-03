# Figure order, data locations, and notes

All plotted files are PNG/PDF in `final_50seed_agf_2a/figures/`. Machine-readable plot data and this note live in `final_50seed_agf_2a/figure_data/`.

## Requested story order

1. Fig. 1 — WPT variability effect (unchanged).
2. Fig. 2 — Four-condition variability decomposition (previous Fig. 6).
3. Fig. 3 — Policy trade-off (previous Fig. 2).
4. Fig. 4 — Exp2 policy service Pareto (Pareto panel from previous Fig. 7).
5. Fig. 5 — Infrastructure sizing heatmap (previous Fig. 3).
6. Fig. 6 — `rho_mean` vs. `rho_eff` (previous Fig. 5).
7. Fig. 7 — Energy sustainability (previous Fig. 8).
8. Fig. 8 — Software vs. hardware (previous Fig. 4).
9. Fig. 9 — Exp3 paired-CI forest plot (forest panel from previous Fig. 7).

## Interpretation notes

- **Fig. 2:** Mean completion and 95% t intervals by regime/policy for aligned constant, mean-matched constant, variable-perfect, and variable-noisy conditions. The stages are scenario contrasts, not isolated causal effects; noisy-vs-perfect can be positive for some cells. Paired effects and BH q-values are in `figure_data/fig2_paired_stage_effects.csv`.
- **Fig. 4:** Exp2 policy service Pareto: mean completion vs. urgent on-time rate across policy/regime cells; points distinguish policy by color and regime by marker. Data are in `figure_data/fig4_exp2_pareto_data.csv` and the paired-stat companion CSV.
- **Fig. 9:** Exp3 H1a–H5 minus H0 paired effects, 95% paired t-CIs, and BH-adjusted q-values. Negative waiting-delay differences indicate improvement. Forest data are in `figure_data/fig9_exp3_forest_data.csv`.
- **Fig. 6:** The 60 sizing cells use 95% t intervals over 50 seeds and a monotone isotonic descriptive fit. Pooled Spearman correlations: `rho_mean`=-0.903, `rho_eff`=-0.942; isotonic leave-one-cell-out RMSE: 0.071 vs. 0.068. The monotonic shape is constrained by construction; the comparison is descriptive, not causal validation. Within each fixed alignment regime, the rho measures are proportional in this experiment. See `figure_data/fig6_fit_diagnostics.csv`.
- **Fig. 7:** WPT loss per completed task is calculated per seed and averaged equally across 50 seeds; terminal SOC remains a fraction in CSV and is converted to percent only on the plotted axis. Error bars are 95% t-CIs; pooled loss/task is retained as an audit field in `figure_data/fig7_energy_summary_data.csv`.

## Provenance and validation

Sources are the completed 50-seed `agf_2a` raw/summary/paired-stat CSVs under `final_50seed_agf_2a/`; this generator only post-processes stored results and does not rerun simulations. The manifest records the profile, exact seed provenance, and source hashes. It checks exact seeds 10007–10056, expected row counts, per-cell replication counts, energy residuals below 1e-6 kWh, pad utilization in [0,1], and relevant stored summary values before plotting.

Mapping applied exactly as requested: Fig. 6→2, Fig. 2→3, Fig. 7→4, Fig. 3→5, Fig. 5→6, Fig. 8→7, Fig. 4→8, and Fig. 7→9.
