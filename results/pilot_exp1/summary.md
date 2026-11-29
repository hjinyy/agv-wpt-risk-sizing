# Step 3 — Controlled WPT variability pilot

Mean ± sample SD over pilot seeds. Rates/utilization/SOC are shown as percentages. The theoretical load ratio uses expected task-energy demand and usable-power distribution. Waiting delay is averaged over completed tasks only; under backlog, a lower value can reflect that fewer delayed tasks completed by the horizon rather than an improvement.

## Results

| Regime | Policy | WPT mode | ρ_mean | ρ_eff | Completion % | Wait s | Urgent on-time % | Pad util % | Min SOC % | Aborts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| good | C1 | aligned_constant | 0.808 | 0.808 | 85.94 ± 2.43 | 7342.06 ± 1613.52 | 13.35 ± 2.22 | 86.77 ± 1.96 | 29.40 ± 0.04 | 0.00 ± 0.00 |
| good | C1 | mean_matched_constant | 0.900 | 0.900 | 78.09 ± 2.32 | 9878.55 ± 1584.03 | 13.33 ± 2.21 | 86.80 ± 1.96 | 29.38 ± 0.05 | 0.00 ± 0.00 |
| good | C1 | variable_noisy | 0.900 | 0.989 | 73.27 ± 7.67 | 11763.48 ± 3781.06 | 13.35 ± 2.22 | 86.82 ± 1.97 | 29.39 ± 0.09 | 0.00 ± 0.00 |
| good | C1 | variable_perfect | 0.871 | 0.912 | 75.48 ± 5.28 | 10579.68 ± 2561.89 | 13.35 ± 2.22 | 86.81 ± 1.97 | 29.40 ± 0.09 | 0.00 ± 0.00 |
| good | C2 | aligned_constant | 0.808 | 0.808 | 80.70 ± 3.10 | 9097.67 ± 1905.50 | 21.34 ± 3.34 | 84.22 ± 2.22 | 19.42 ± 0.06 | 0.00 ± 0.00 |
| good | C2 | mean_matched_constant | 0.900 | 0.900 | 74.64 ± 1.87 | 10560.86 ± 1480.42 | 20.42 ± 3.38 | 85.26 ± 2.02 | 19.43 ± 0.10 | 0.00 ± 0.00 |
| good | C2 | variable_noisy | 0.900 | 0.989 | 70.57 ± 6.95 | 10283.88 ± 2101.02 | 20.04 ± 3.52 | 86.10 ± 2.31 | 19.39 ± 0.08 | 0.00 ± 0.00 |
| good | C2 | variable_perfect | 0.871 | 0.912 | 74.03 ± 6.01 | 11312.65 ± 2870.95 | 20.57 ± 3.07 | 84.88 ± 1.44 | 19.39 ± 0.07 | 0.00 ± 0.00 |
| good | C3 | aligned_constant | 0.808 | 0.808 | 78.68 ± 2.05 | 9978.74 ± 1354.38 | 22.30 ± 4.26 | 82.05 ± 2.35 | 19.45 ± 0.09 | 0.00 ± 0.00 |
| good | C3 | mean_matched_constant | 0.900 | 0.900 | 72.48 ± 1.70 | 11462.97 ± 1452.74 | 22.09 ± 4.23 | 82.69 ± 1.98 | 19.44 ± 0.07 | 0.00 ± 0.00 |
| good | C3 | variable_noisy | 0.900 | 0.989 | 68.73 ± 3.66 | 11834.58 ± 2108.99 | 21.55 ± 4.25 | 83.76 ± 1.87 | 19.40 ± 0.07 | 0.00 ± 0.00 |
| good | C3 | variable_perfect | 0.871 | 0.912 | 73.21 ± 6.02 | 11538.48 ± 2705.57 | 21.65 ± 3.79 | 83.35 ± 2.07 | 19.40 ± 0.05 | 0.00 ± 0.00 |
| moderate | C1 | aligned_constant | 0.808 | 0.808 | 85.94 ± 2.43 | 7342.06 ± 1613.52 | 13.35 ± 2.22 | 86.77 ± 1.96 | 29.40 ± 0.04 | 0.00 ± 0.00 |
| moderate | C1 | mean_matched_constant | 1.161 | 1.161 | 62.83 ± 2.02 | 14297.80 ± 1586.61 | 13.33 ± 2.21 | 86.86 ± 1.96 | 29.41 ± 0.11 | 0.00 ± 0.00 |
| moderate | C1 | variable_noisy | 1.161 | 1.656 | 45.61 ± 11.92 | 14736.16 ± 5178.71 | 13.33 ± 2.21 | 86.92 ± 1.96 | 29.46 ± 0.11 | 0.00 ± 0.00 |
| moderate | C1 | variable_perfect | 1.138 | 1.472 | 49.57 ± 6.06 | 15324.19 ± 3046.99 | 13.33 ± 2.21 | 86.91 ± 1.96 | 29.42 ± 0.08 | 0.00 ± 0.00 |
| moderate | C2 | aligned_constant | 0.808 | 0.808 | 80.70 ± 3.10 | 9097.67 ± 1905.50 | 21.34 ± 3.34 | 84.22 ± 2.22 | 19.42 ± 0.06 | 0.00 ± 0.00 |
| moderate | C2 | mean_matched_constant | 1.161 | 1.161 | 61.53 ± 2.46 | 13473.93 ± 1861.29 | 19.25 ± 2.13 | 86.03 ± 2.28 | 19.42 ± 0.10 | 0.00 ± 0.00 |
| moderate | C2 | variable_noisy | 1.161 | 1.656 | 47.10 ± 14.50 | 11603.19 ± 4425.78 | 18.64 ± 2.32 | 87.75 ± 2.17 | 19.47 ± 0.10 | 0.00 ± 0.00 |
| moderate | C2 | variable_perfect | 1.138 | 1.472 | 54.06 ± 8.31 | 13411.73 ± 2885.72 | 18.98 ± 2.34 | 87.02 ± 2.28 | 19.44 ± 0.09 | 0.00 ± 0.00 |
| moderate | C3 | aligned_constant | 0.808 | 0.808 | 78.68 ± 2.05 | 9978.74 ± 1354.38 | 22.30 ± 4.26 | 82.05 ± 2.35 | 19.45 ± 0.09 | 0.00 ± 0.00 |
| moderate | C3 | mean_matched_constant | 1.161 | 1.161 | 60.34 ± 1.81 | 13916.22 ± 1558.77 | 20.87 ± 3.38 | 84.12 ± 1.88 | 19.45 ± 0.10 | 0.00 ± 0.00 |
| moderate | C3 | variable_noisy | 1.161 | 1.656 | 47.42 ± 14.03 | 12403.77 ± 4876.33 | 19.55 ± 3.28 | 86.98 ± 2.36 | 19.49 ± 0.08 | 0.00 ± 0.00 |
| moderate | C3 | variable_perfect | 1.138 | 1.472 | 54.18 ± 7.27 | 12986.56 ± 2421.24 | 20.01 ± 3.08 | 85.55 ± 1.75 | 19.45 ± 0.07 | 0.00 ± 0.00 |
| severe | C1 | aligned_constant | 0.808 | 0.808 | 85.94 ± 2.43 | 7342.06 ± 1613.52 | 13.35 ± 2.22 | 86.77 ± 1.96 | 29.40 ± 0.04 | 0.00 ± 0.00 |
| severe | C1 | mean_matched_constant | 2.040 | 2.040 | 39.90 ± 1.77 | 17786.84 ± 1739.32 | 13.33 ± 2.21 | 86.94 ± 1.96 | 29.42 ± 0.08 | 0.00 ± 0.00 |
| severe | C1 | variable_noisy | 2.040 | 3.395 | 26.56 ± 7.69 | 7899.79 ± 5449.31 | 13.33 ± 2.21 | 86.99 ± 1.98 | 29.45 ± 0.07 | 0.10 ± 0.32 |
| severe | C1 | variable_perfect | 2.236 | 3.588 | 26.63 ± 6.80 | 7710.00 ± 5369.73 | 13.33 ± 2.21 | 87.00 ± 1.96 | 29.46 ± 0.08 | 0.00 ± 0.00 |
| severe | C2 | aligned_constant | 0.808 | 0.808 | 80.70 ± 3.10 | 9097.67 ± 1905.50 | 21.34 ± 3.34 | 84.22 ± 2.22 | 19.42 ± 0.06 | 0.00 ± 0.00 |
| severe | C2 | mean_matched_constant | 2.040 | 2.040 | 41.37 ± 1.95 | 14773.28 ± 1722.89 | 18.24 ± 2.58 | 87.43 ± 1.79 | 19.45 ± 0.10 | 0.00 ± 0.00 |
| severe | C2 | variable_noisy | 2.040 | 3.395 | 34.65 ± 5.81 | 12056.58 ± 5556.54 | 16.52 ± 3.12 | 89.51 ± 2.37 | 19.49 ± 0.12 | 1.20 ± 1.23 |
| severe | C2 | variable_perfect | 2.236 | 3.588 | 33.16 ± 6.15 | 9999.80 ± 6395.17 | 16.07 ± 3.44 | 90.13 ± 1.86 | 19.50 ± 0.12 | 0.00 ± 0.00 |
| severe | C3 | aligned_constant | 0.808 | 0.808 | 78.68 ± 2.05 | 9978.74 ± 1354.38 | 22.30 ± 4.26 | 82.05 ± 2.35 | 19.45 ± 0.09 | 0.00 ± 0.00 |
| severe | C3 | mean_matched_constant | 2.040 | 2.040 | 40.97 ± 1.80 | 14672.99 ± 1741.55 | 19.34 ± 2.49 | 86.53 ± 1.63 | 19.44 ± 0.08 | 0.00 ± 0.00 |
| severe | C3 | variable_noisy | 2.040 | 3.395 | 37.40 ± 4.98 | 14473.28 ± 3052.37 | 16.79 ± 3.35 | 89.33 ± 2.30 | 19.49 ± 0.11 | 1.20 ± 1.23 |
| severe | C3 | variable_perfect | 2.236 | 3.588 | 33.84 ± 5.74 | 11662.58 ± 5938.23 | 16.43 ± 3.40 | 89.41 ± 1.76 | 19.49 ± 0.12 | 0.00 ± 0.00 |

## Variability effect: variable_noisy − mean_matched_constant

Negative completion/urgent-on-time deltas or positive waiting-time deltas indicate worse logistics under variable power.

### good / C1
- completion_rate: -4.819 percentage points
- mean_waiting_delay_s: +1884.933 s
- urgent_on_time_rate: +0.024 percentage points
- pad_utilization: +0.014 percentage points
- min_soc: +0.007 percentage points
- charging_abort_count: +0.000 sessions

### good / C2
- completion_rate: -4.068 percentage points
- mean_waiting_delay_s: -276.980 s
- urgent_on_time_rate: -0.372 percentage points
- pad_utilization: +0.841 percentage points
- min_soc: -0.044 percentage points
- charging_abort_count: +0.000 sessions

### good / C3
- completion_rate: -3.757 percentage points
- mean_waiting_delay_s: +371.608 s
- urgent_on_time_rate: -0.545 percentage points
- pad_utilization: +1.063 percentage points
- min_soc: -0.038 percentage points
- charging_abort_count: +0.000 sessions

### moderate / C1
- completion_rate: -17.219 percentage points
- mean_waiting_delay_s: +438.361 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +0.063 percentage points
- min_soc: +0.052 percentage points
- charging_abort_count: +0.000 sessions

### moderate / C2
- completion_rate: -14.434 percentage points
- mean_waiting_delay_s: -1870.735 s
- urgent_on_time_rate: -0.611 percentage points
- pad_utilization: +1.725 percentage points
- min_soc: +0.051 percentage points
- charging_abort_count: +0.000 sessions

### moderate / C3
- completion_rate: -12.917 percentage points
- mean_waiting_delay_s: -1512.449 s
- urgent_on_time_rate: -1.323 percentage points
- pad_utilization: +2.855 percentage points
- min_soc: +0.039 percentage points
- charging_abort_count: +0.000 sessions

### severe / C1
- completion_rate: -13.337 percentage points
- mean_waiting_delay_s: -9887.054 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +0.051 percentage points
- min_soc: +0.031 percentage points
- charging_abort_count: +0.100 sessions

### severe / C2
- completion_rate: -6.720 percentage points
- mean_waiting_delay_s: -2716.693 s
- urgent_on_time_rate: -1.713 percentage points
- pad_utilization: +2.072 percentage points
- min_soc: +0.040 percentage points
- charging_abort_count: +1.200 sessions

### severe / C3
- completion_rate: -3.575 percentage points
- mean_waiting_delay_s: -199.718 s
- urgent_on_time_rate: -2.544 percentage points
- pad_utilization: +2.798 percentage points
- min_soc: +0.046 percentage points
- charging_abort_count: +1.200 sessions

