# AGV WPT Risk Sizing

Simulation research on AGV opportunity charging under variable wireless power transfer conditions.

## Status
Step 1 complete: WPT physics and uncertainty, task/AGV/pad entities, CRN scenario generator, and unit tests. Step 2 complete: finite-horizon DES, energy accounting, Observation interface, and baseline C1–C3 policies. Step 3 complete: controlled WPT variability pilot and mean-matched constant-power comparison. Step 3.5 complete: heap-based parallel DES with independently running AGVs, shared charging-pad scheduling, and horizon clipping. Step 4 complete: censored waiting-time KPI, C4-Mean/C4-Risk policies, fair C5-MILP, and policy pilot. Step 5 complete: infrastructure sizing sweep, paired software-vs-hardware comparisons with BH correction, and publication figures 1–4. Final unseen evaluation complete: 6,500 runs over seeds 10007–10056; outputs, paired statistics, figures, and reproducibility manifest are under `results/final_50seed/`. All runs passed energy-conservation and pad-utilization checks.
