# Step 3 — Controlled WPT variability pilot

Mean ± sample SD over pilot seeds. Rates/utilization/SOC are shown as percentages. The theoretical load ratio uses expected task-energy demand and usable-power distribution.

## Results

| Regime | Policy | WPT mode | ρ_mean | ρ_eff | Completion % | Wait s | Urgent on-time % | Pad util % | Min SOC % | Aborts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| good | C1 | aligned_constant | 0.808 | 0.808 | 16.52 ± 0.96 | 32311.77 ± 1190.42 | 0.07 ± 0.16 | 12.46 ± 4.28 | 29.60 ± 0.11 | 0.00 ± 0.00 |
| good | C1 | mean_matched_constant | 0.900 | 0.900 | 16.32 ± 0.99 | 32000.87 ± 1376.16 | 0.07 ± 0.16 | 13.56 ± 4.50 | 29.60 ± 0.11 | 0.00 ± 0.00 |
| good | C1 | variable_noisy | 0.900 | 0.989 | 16.25 ± 1.13 | 31872.27 ± 1676.86 | 0.07 ± 0.16 | 13.96 ± 4.94 | 29.62 ± 0.11 | 0.00 ± 0.00 |
| good | C1 | variable_perfect | 0.871 | 0.912 | 16.24 ± 1.05 | 31821.06 ± 1488.39 | 0.07 ± 0.16 | 13.96 ± 4.41 | 29.60 ± 0.11 | 0.00 ± 0.00 |
| good | C2 | aligned_constant | 0.808 | 0.808 | 17.79 ± 0.90 | 33013.25 ± 1539.88 | 0.07 ± 0.16 | 5.87 ± 4.40 | 20.04 ± 1.10 | 0.00 ± 0.00 |
| good | C2 | mean_matched_constant | 0.900 | 0.900 | 17.77 ± 0.89 | 33004.07 ± 1562.51 | 0.07 ± 0.16 | 5.95 ± 4.41 | 20.04 ± 1.10 | 0.00 ± 0.00 |
| good | C2 | variable_noisy | 0.900 | 0.989 | 17.70 ± 0.99 | 32849.89 ± 1776.93 | 0.07 ± 0.16 | 6.31 ± 4.86 | 20.06 ± 1.09 | 0.00 ± 0.00 |
| good | C2 | variable_perfect | 0.871 | 0.912 | 17.78 ± 0.89 | 33011.81 ± 1568.58 | 0.07 ± 0.16 | 5.93 ± 4.39 | 20.04 ± 1.09 | 0.00 ± 0.00 |
| good | C3 | aligned_constant | 0.808 | 0.808 | 17.88 ± 0.98 | 33179.35 ± 1675.12 | 0.07 ± 0.16 | 5.39 ± 4.61 | 20.39 ± 1.53 | 0.00 ± 0.00 |
| good | C3 | mean_matched_constant | 0.900 | 0.900 | 17.87 ± 0.98 | 33168.61 ± 1664.22 | 0.07 ± 0.16 | 5.48 ± 4.64 | 20.43 ± 1.51 | 0.00 ± 0.00 |
| good | C3 | variable_noisy | 0.900 | 0.989 | 17.77 ± 1.10 | 32979.47 ± 1930.06 | 0.07 ± 0.16 | 5.95 ± 5.22 | 20.43 ± 1.51 | 0.00 ± 0.00 |
| good | C3 | variable_perfect | 0.871 | 0.912 | 17.88 ± 0.98 | 33196.41 ± 1683.56 | 0.07 ± 0.16 | 5.41 ± 4.60 | 20.39 ± 1.53 | 0.00 ± 0.00 |
| moderate | C1 | aligned_constant | 0.808 | 0.808 | 16.52 ± 0.96 | 32311.77 ± 1190.42 | 0.07 ± 0.16 | 12.46 ± 4.28 | 29.60 ± 0.11 | 0.00 ± 0.00 |
| moderate | C1 | mean_matched_constant | 1.161 | 1.161 | 15.72 ± 1.00 | 31014.63 ± 1655.90 | 0.07 ± 0.16 | 16.64 ± 4.81 | 29.63 ± 0.15 | 0.00 ± 0.00 |
| moderate | C1 | variable_noisy | 1.161 | 1.656 | 15.23 ± 1.35 | 29881.01 ± 2163.36 | 0.07 ± 0.16 | 19.32 ± 6.81 | 29.67 ± 0.14 | 0.00 ± 0.00 |
| moderate | C1 | variable_perfect | 1.138 | 1.472 | 15.51 ± 1.52 | 30303.84 ± 2585.52 | 0.07 ± 0.16 | 17.90 ± 7.55 | 29.65 ± 0.14 | 0.00 ± 0.00 |
| moderate | C2 | aligned_constant | 0.808 | 0.808 | 17.79 ± 0.90 | 33013.25 ± 1539.88 | 0.07 ± 0.16 | 5.87 ± 4.40 | 20.04 ± 1.10 | 0.00 ± 0.00 |
| moderate | C2 | mean_matched_constant | 1.161 | 1.161 | 17.67 ± 0.95 | 32837.71 ± 1723.64 | 0.05 ± 0.10 | 6.44 ± 4.71 | 19.99 ± 0.97 | 0.00 ± 0.00 |
| moderate | C2 | variable_noisy | 1.161 | 1.656 | 17.55 ± 1.11 | 32595.96 ± 1989.14 | 0.07 ± 0.16 | 7.12 ± 5.40 | 20.10 ± 1.16 | 0.00 ± 0.00 |
| moderate | C2 | variable_perfect | 1.138 | 1.472 | 17.69 ± 0.93 | 32870.98 ± 1798.53 | 0.07 ± 0.16 | 6.37 ± 4.67 | 20.05 ± 1.08 | 0.00 ± 0.00 |
| moderate | C3 | aligned_constant | 0.808 | 0.808 | 17.88 ± 0.98 | 33179.35 ± 1675.12 | 0.07 ± 0.16 | 5.39 ± 4.61 | 20.39 ± 1.53 | 0.00 ± 0.00 |
| moderate | C3 | mean_matched_constant | 1.161 | 1.161 | 17.85 ± 1.01 | 33168.72 ± 1661.83 | 0.05 ± 0.10 | 5.58 ± 4.71 | 20.37 ± 1.43 | 0.00 ± 0.00 |
| moderate | C3 | variable_noisy | 1.161 | 1.656 | 17.62 ± 1.20 | 32713.53 ± 2223.53 | 0.07 ± 0.16 | 6.74 ± 5.88 | 20.48 ± 1.47 | 0.00 ± 0.00 |
| moderate | C3 | variable_perfect | 1.138 | 1.472 | 17.84 ± 1.02 | 33156.77 ± 1748.39 | 0.07 ± 0.16 | 5.63 ± 4.77 | 20.41 ± 1.51 | 0.00 ± 0.00 |
| severe | C1 | aligned_constant | 0.808 | 0.808 | 16.52 ± 0.96 | 32311.77 ± 1190.42 | 0.07 ± 0.16 | 12.46 ± 4.28 | 29.60 ± 0.11 | 0.00 ± 0.00 |
| severe | C1 | mean_matched_constant | 2.040 | 2.040 | 14.62 ± 1.22 | 28925.86 ± 2107.68 | 0.07 ± 0.16 | 22.58 ± 6.42 | 29.65 ± 0.16 | 0.00 ± 0.00 |
| severe | C1 | variable_noisy | 2.040 | 3.395 | 13.94 ± 1.76 | 26583.10 ± 3227.61 | 0.07 ± 0.16 | 26.21 ± 9.00 | 29.69 ± 0.15 | 0.10 ± 0.32 |
| severe | C1 | variable_perfect | 2.236 | 3.588 | 14.37 ± 1.55 | 28079.25 ± 3290.70 | 0.07 ± 0.16 | 23.82 ± 8.31 | 29.70 ± 0.12 | 0.00 ± 0.00 |
| severe | C2 | aligned_constant | 0.808 | 0.808 | 17.79 ± 0.90 | 33013.25 ± 1539.88 | 0.07 ± 0.16 | 5.87 ± 4.40 | 20.04 ± 1.10 | 0.00 ± 0.00 |
| severe | C2 | mean_matched_constant | 2.040 | 2.040 | 17.42 ± 1.21 | 32276.53 ± 2215.81 | 0.05 ± 0.10 | 7.82 ± 6.03 | 20.02 ± 0.95 | 0.00 ± 0.00 |
| severe | C2 | variable_noisy | 2.040 | 3.395 | 17.45 ± 1.18 | 32393.59 ± 2101.05 | 0.07 ± 0.16 | 7.67 ± 5.84 | 20.00 ± 0.95 | 0.10 ± 0.32 |
| severe | C2 | variable_perfect | 2.236 | 3.588 | 17.46 ± 1.13 | 32495.00 ± 2094.88 | 0.07 ± 0.16 | 7.57 ± 5.57 | 20.05 ± 1.04 | 0.00 ± 0.00 |
| severe | C3 | aligned_constant | 0.808 | 0.808 | 17.88 ± 0.98 | 33179.35 ± 1675.12 | 0.07 ± 0.16 | 5.39 ± 4.61 | 20.39 ± 1.53 | 0.00 ± 0.00 |
| severe | C3 | mean_matched_constant | 2.040 | 2.040 | 17.55 ± 1.32 | 32533.22 ± 2361.56 | 0.05 ± 0.10 | 7.13 ± 6.45 | 20.44 ± 1.38 | 0.00 ± 0.00 |
| severe | C3 | variable_noisy | 2.040 | 3.395 | 17.58 ± 1.29 | 32650.27 ± 2215.79 | 0.07 ± 0.16 | 6.98 ± 6.27 | 20.41 ± 1.35 | 0.10 ± 0.32 |
| severe | C3 | variable_perfect | 2.236 | 3.588 | 17.60 ± 1.24 | 32751.68 ± 2199.97 | 0.07 ± 0.16 | 6.88 ± 6.00 | 20.43 ± 1.39 | 0.00 ± 0.00 |

## Variability effect: variable_noisy − mean_matched_constant

Negative completion/urgent-on-time deltas or positive waiting-time deltas indicate worse logistics under variable power.

### good / C1
- completion_rate: -0.070 percentage points
- mean_waiting_delay_s: -128.603 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +0.407 percentage points
- min_soc: +0.020 percentage points
- charging_abort_count: +0.000 sessions

### good / C2
- completion_rate: -0.074 percentage points
- mean_waiting_delay_s: -154.178 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +0.363 percentage points
- min_soc: +0.014 percentage points
- charging_abort_count: +0.000 sessions

### good / C3
- completion_rate: -0.097 percentage points
- mean_waiting_delay_s: -189.136 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +0.475 percentage points
- min_soc: +0.005 percentage points
- charging_abort_count: +0.000 sessions

### moderate / C1
- completion_rate: -0.495 percentage points
- mean_waiting_delay_s: -1133.620 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +2.686 percentage points
- min_soc: +0.042 percentage points
- charging_abort_count: +0.000 sessions

### moderate / C2
- completion_rate: -0.122 percentage points
- mean_waiting_delay_s: -241.746 s
- urgent_on_time_rate: +0.024 percentage points
- pad_utilization: +0.683 percentage points
- min_soc: +0.107 percentage points
- charging_abort_count: +0.000 sessions

### moderate / C3
- completion_rate: -0.227 percentage points
- mean_waiting_delay_s: -455.193 s
- urgent_on_time_rate: +0.024 percentage points
- pad_utilization: +1.163 percentage points
- min_soc: +0.110 percentage points
- charging_abort_count: +0.000 sessions

### severe / C1
- completion_rate: -0.683 percentage points
- mean_waiting_delay_s: -2342.766 s
- urgent_on_time_rate: +0.000 percentage points
- pad_utilization: +3.621 percentage points
- min_soc: +0.038 percentage points
- charging_abort_count: +0.100 sessions

### severe / C2
- completion_rate: +0.027 percentage points
- mean_waiting_delay_s: +117.055 s
- urgent_on_time_rate: +0.024 percentage points
- pad_utilization: -0.144 percentage points
- min_soc: -0.019 percentage points
- charging_abort_count: +0.100 sessions

### severe / C3
- completion_rate: +0.027 percentage points
- mean_waiting_delay_s: +117.055 s
- urgent_on_time_rate: +0.024 percentage points
- pad_utilization: -0.153 percentage points
- min_soc: -0.029 percentage points
- charging_abort_count: +0.100 sessions

