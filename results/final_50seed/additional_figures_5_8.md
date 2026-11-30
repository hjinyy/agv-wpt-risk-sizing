# Supplementary final figures 5–8 (50 unseen seeds)

Source: `results/final_50seed/` only. These figures are post-processing of the completed 6,500-run experiment; no DES simulation or model/policy code was executed or changed. Figure data CSVs are saved beside the figures.

## Figure captions and interpretation

- **Fig. 5 — Adequacy ratio versus completion.** The 60 sizing cells are shown for both `rho_mean` and `rho_eff`; color denotes alignment regime and marker denotes pad count. Error bars are 95% t intervals across 50 seeds; the black step is a monotone isotonic descriptive fit. Pooled Spearman correlations are `rho_mean`=-0.928 and `rho_eff`=-0.971; isotonic leave-one-cell-out RMSEs are 0.093 and 0.069. Here `rho_eff` provides stronger pooled rank association and lower isotonic LOOCV RMSE, but this remains descriptive rather than causal validation. Within each fixed alignment regime, the two rho measures are proportional in this experiment.
- **Fig. 6 — Four WPT conditions.** Mean completion and 95% t intervals are shown per regime and policy for aligned constant, mean-matched constant, variable-perfect, and variable-noisy conditions. The transitions separate scenario contrasts but are not a fully isolated causal decomposition: the modes differ in both power variability and information assumptions. A noisy-versus-perfect contrast can be positive for some cells. Paired stage-effect estimates and BH q-values are in `fig6_paired_stage_effects.csv`.
- **Fig. 7 — Exp2 service Pareto and Exp3 paired intervention effects.** The left panel plots Exp2 mean completion versus urgent on-time rates by policy/regime. The right forest panels show Exp3 H1a–H5 minus H0 paired mean differences with 95% paired t-CIs and BH-adjusted q-values; negative waiting-delay differences are improvements. Exp2 paired contrasts are retained in the adjacent plot-data CSV.
- **Fig. 8 — WPT loss and terminal SOC.** Each point is the equal-weight mean of 50 seed-level `wpt_loss_kwh / completed_tasks` ratios or terminal SOC values for one sizing cell; bars are 95% t-CIs. `fig8_energy_summary_data.csv` also includes pooled loss divided by pooled completed tasks as a weighting audit. SOC remains a fraction in CSV and is converted to percent only for the figure axis.

## Provenance and validation

Inputs: `exp1/raw.csv`, `exp2/summary.csv`, `exp2/paired_stats.csv`, `exp3/sizing_raw.csv`, `exp3/sizing_summary.csv`, and `exp3/swhw_paired_stats.csv`. The generator fails closed unless the manifest is completed for exactly seeds 10007–10056, all expected raw row counts and per-cell replication counts match, energy residuals are below 1e-6 kWh, pad utilization is within [0,1], and stored summary means/SDs used in Fig. 5 reproduce from raw rows.
