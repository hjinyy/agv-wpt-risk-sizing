# Step 4 — Risk-aware charging policy pilot

Mean ± sample SD across pilot seeds. Percent-valued KPIs are displayed as percentages. Censored waiting delay averages over all tasks arriving before the horizon, assigning `horizon - arrival` to tasks not yet started. To enforce the requested conservative epsilon ordering even when a discrete lower-tail median exceeds its mean, C4-Risk caps its reference quantile at mean power; chosen quantum durations remain clipped to 60–300 s.

## Results

| Regime | Policy | Completion % | Censored wait s | Urgent on-time % | Pad util % | Min SOC % | Terminal SOC % | Solver mean ms | Fallbacks/run |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| good | C1 | 73.27 ± 7.67 | 11759.41 ± 3562.13 | 13.35 ± 2.22 | 86.82 ± 1.97 | 29.39 ± 0.09 | 46.22 ± 4.05 | - | 0.00 |
| good | C2 | 70.57 ± 6.95 | 11219.47 ± 2335.66 | 20.04 ± 3.52 | 86.10 ± 2.31 | 19.39 ± 0.08 | 46.72 ± 4.76 | - | 0.00 |
| good | C3 | 68.73 ± 3.66 | 12434.65 ± 1952.38 | 21.55 ± 4.25 | 83.76 ± 1.87 | 19.40 ± 0.07 | 45.46 ± 5.83 | - | 0.00 |
| good | C4-Mean | 67.25 ± 8.48 | 13702.86 ± 3197.73 | 21.71 ± 3.80 | 82.33 ± 2.25 | 19.42 ± 0.09 | 50.34 ± 4.63 | - | 0.00 |
| good | C4-Risk-0.05 | 68.20 ± 8.13 | 13295.60 ± 3221.71 | 21.69 ± 3.76 | 82.26 ± 2.25 | 19.41 ± 0.07 | 48.29 ± 7.80 | - | 0.00 |
| good | C4-Risk-0.10 | 68.20 ± 8.13 | 13295.60 ± 3221.71 | 21.69 ± 3.76 | 82.26 ± 2.25 | 19.41 ± 0.07 | 48.29 ± 7.80 | - | 0.00 |
| good | C4-Risk-0.20 | 67.25 ± 8.48 | 13702.86 ± 3197.73 | 21.71 ± 3.80 | 82.33 ± 2.25 | 19.42 ± 0.09 | 50.34 ± 4.63 | - | 0.00 |
| good | C4-Risk-0.50 | 67.25 ± 8.48 | 13702.86 ± 3197.73 | 21.71 ± 3.80 | 82.33 ± 2.25 | 19.42 ± 0.09 | 50.34 ± 4.63 | - | 0.00 |
| good | C5-MILP | 67.26 ± 8.47 | 13699.14 ± 3197.11 | 21.71 ± 3.80 | 82.37 ± 2.27 | 19.45 ± 0.10 | 50.37 ± 4.64 | 1.15 ± 0.25 | 0.00 |
| moderate | C1 | 45.61 ± 11.92 | 20534.75 ± 4052.43 | 13.33 ± 2.21 | 86.92 ± 1.96 | 29.46 ± 0.11 | 39.88 ± 3.64 | - | 0.00 |
| moderate | C2 | 47.10 ± 14.50 | 18750.72 ± 4773.92 | 18.64 ± 2.32 | 87.75 ± 2.17 | 19.47 ± 0.10 | 38.32 ± 9.63 | - | 0.00 |
| moderate | C3 | 47.42 ± 14.03 | 18955.27 ± 4410.04 | 19.55 ± 3.28 | 86.98 ± 2.36 | 19.49 ± 0.08 | 35.63 ± 10.18 | - | 0.00 |
| moderate | C4-Mean | 46.32 ± 8.89 | 18762.45 ± 3007.06 | 20.60 ± 3.35 | 83.90 ± 2.28 | 19.44 ± 0.13 | 37.08 ± 8.77 | - | 0.00 |
| moderate | C4-Risk-0.05 | 45.78 ± 8.82 | 19088.76 ± 3159.75 | 20.82 ± 3.19 | 83.76 ± 2.14 | 19.46 ± 0.13 | 36.49 ± 8.19 | - | 0.00 |
| moderate | C4-Risk-0.10 | 45.78 ± 8.82 | 19088.76 ± 3159.75 | 20.82 ± 3.19 | 83.76 ± 2.14 | 19.46 ± 0.13 | 36.49 ± 8.19 | - | 0.00 |
| moderate | C4-Risk-0.20 | 45.97 ± 8.89 | 19040.40 ± 2922.83 | 20.70 ± 3.27 | 83.88 ± 2.27 | 19.47 ± 0.14 | 35.77 ± 7.96 | - | 0.00 |
| moderate | C4-Risk-0.50 | 46.32 ± 8.89 | 18762.45 ± 3007.06 | 20.60 ± 3.35 | 83.90 ± 2.28 | 19.44 ± 0.13 | 37.08 ± 8.77 | - | 0.00 |
| moderate | C5-MILP | 45.93 ± 8.79 | 18946.31 ± 2914.37 | 20.74 ± 3.23 | 83.80 ± 2.17 | 19.46 ± 0.13 | 36.97 ± 8.71 | 1.04 ± 0.18 | 0.00 |
| severe | C1 | 26.56 ± 7.69 | 26028.66 ± 3060.17 | 13.33 ± 2.21 | 86.99 ± 1.98 | 29.45 ± 0.07 | 35.40 ± 1.24 | - | 0.00 |
| severe | C2 | 34.65 ± 5.81 | 23123.48 ± 2110.77 | 16.52 ± 3.12 | 89.51 ± 2.37 | 19.49 ± 0.12 | 28.53 ± 5.63 | - | 0.00 |
| severe | C3 | 37.40 ± 4.98 | 22557.17 ± 2216.94 | 16.79 ± 3.35 | 89.33 ± 2.30 | 19.49 ± 0.11 | 30.39 ± 6.20 | - | 0.00 |
| severe | C4-Mean | 34.08 ± 7.41 | 22534.45 ± 3095.22 | 18.88 ± 2.57 | 86.08 ± 2.07 | 19.49 ± 0.15 | 27.68 ± 3.22 | - | 0.00 |
| severe | C4-Risk-0.05 | 33.68 ± 8.12 | 22540.84 ± 3199.73 | 18.88 ± 2.57 | 86.10 ± 2.07 | 19.47 ± 0.15 | 28.28 ± 3.29 | - | 0.00 |
| severe | C4-Risk-0.10 | 33.68 ± 8.12 | 22540.84 ± 3199.73 | 18.88 ± 2.57 | 86.10 ± 2.07 | 19.47 ± 0.15 | 28.28 ± 3.29 | - | 0.00 |
| severe | C4-Risk-0.20 | 33.68 ± 8.12 | 22540.84 ± 3199.73 | 18.88 ± 2.57 | 86.10 ± 2.07 | 19.47 ± 0.15 | 28.28 ± 3.29 | - | 0.00 |
| severe | C4-Risk-0.50 | 34.30 ± 7.47 | 22392.82 ± 3095.00 | 18.88 ± 2.57 | 86.08 ± 2.08 | 19.50 ± 0.14 | 27.99 ± 3.64 | - | 0.00 |
| severe | C5-MILP | 33.97 ± 7.46 | 22430.66 ± 3099.43 | 18.88 ± 2.57 | 86.09 ± 2.07 | 19.49 ± 0.15 | 27.01 ± 3.44 | 0.95 ± 0.05 | 0.00 |

## Comparison to C4-Mean

Deltas are policy mean minus C4-Mean in the same regime. Negative completion/censored delay indicates improvement; positive pad utilization means greater pad occupancy.

### good
- C1: completion_rate +6.02 pp; mean_censored_waiting_delay_s -1943.45 s; urgent_on_time_rate -8.36 pp; pad_utilization +4.48 pp
- C2: completion_rate +3.32 pp; mean_censored_waiting_delay_s -2483.39 s; urgent_on_time_rate -1.66 pp; pad_utilization +3.77 pp
- C3: completion_rate +1.48 pp; mean_censored_waiting_delay_s -1268.21 s; urgent_on_time_rate -0.16 pp; pad_utilization +1.42 pp
- C4-Risk-0.05: completion_rate +0.95 pp; mean_censored_waiting_delay_s -407.26 s; urgent_on_time_rate -0.02 pp; pad_utilization -0.07 pp
- C4-Risk-0.10: completion_rate +0.95 pp; mean_censored_waiting_delay_s -407.26 s; urgent_on_time_rate -0.02 pp; pad_utilization -0.07 pp
- C4-Risk-0.20: completion_rate +0.00 pp; mean_censored_waiting_delay_s +0.00 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.00 pp
- C4-Risk-0.50: completion_rate +0.00 pp; mean_censored_waiting_delay_s +0.00 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.00 pp
- C5-MILP: completion_rate +0.01 pp; mean_censored_waiting_delay_s -3.72 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.03 pp

### moderate
- C1: completion_rate -0.71 pp; mean_censored_waiting_delay_s +1772.30 s; urgent_on_time_rate -7.27 pp; pad_utilization +3.02 pp
- C2: completion_rate +0.78 pp; mean_censored_waiting_delay_s -11.73 s; urgent_on_time_rate -1.96 pp; pad_utilization +3.85 pp
- C3: completion_rate +1.10 pp; mean_censored_waiting_delay_s +192.82 s; urgent_on_time_rate -1.05 pp; pad_utilization +3.08 pp
- C4-Risk-0.05: completion_rate -0.54 pp; mean_censored_waiting_delay_s +326.31 s; urgent_on_time_rate +0.22 pp; pad_utilization -0.14 pp
- C4-Risk-0.10: completion_rate -0.54 pp; mean_censored_waiting_delay_s +326.31 s; urgent_on_time_rate +0.22 pp; pad_utilization -0.14 pp
- C4-Risk-0.20: completion_rate -0.35 pp; mean_censored_waiting_delay_s +277.95 s; urgent_on_time_rate +0.10 pp; pad_utilization -0.02 pp
- C4-Risk-0.50: completion_rate +0.00 pp; mean_censored_waiting_delay_s +0.00 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.00 pp
- C5-MILP: completion_rate -0.39 pp; mean_censored_waiting_delay_s +183.85 s; urgent_on_time_rate +0.14 pp; pad_utilization -0.10 pp

### severe
- C1: completion_rate -7.51 pp; mean_censored_waiting_delay_s +3494.21 s; urgent_on_time_rate -5.56 pp; pad_utilization +0.91 pp
- C2: completion_rate +0.57 pp; mean_censored_waiting_delay_s +589.02 s; urgent_on_time_rate -2.36 pp; pad_utilization +3.42 pp
- C3: completion_rate +3.32 pp; mean_censored_waiting_delay_s +22.71 s; urgent_on_time_rate -2.09 pp; pad_utilization +3.25 pp
- C4-Risk-0.05: completion_rate -0.39 pp; mean_censored_waiting_delay_s +6.39 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.02 pp
- C4-Risk-0.10: completion_rate -0.39 pp; mean_censored_waiting_delay_s +6.39 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.02 pp
- C4-Risk-0.20: completion_rate -0.39 pp; mean_censored_waiting_delay_s +6.39 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.02 pp
- C4-Risk-0.50: completion_rate +0.22 pp; mean_censored_waiting_delay_s -141.63 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.00 pp
- C5-MILP: completion_rate -0.11 pp; mean_censored_waiting_delay_s -103.79 s; urgent_on_time_rate +0.00 pp; pad_utilization +0.01 pp

