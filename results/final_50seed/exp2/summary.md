# Exp2 — Risk-aware policies and C5-MILP (50 unseen seeds)

All statistics are paired by seed within regime. Rates/SOC/utilization are fractions and delays are seconds.

## Summary

| Regime | Policy | Completion mean ± SD | Censored wait s mean ± SD | Urgent on-time mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD | Fallbacks | Solver calls |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| good | C1 | 0.740 ± 0.080 | 10219.7 ± 2974.8 | 0.128 ± 0.024 | 0.870 ± 0.018 | 0.294 ± 0.001 | 0.463 ± 0.028 | 0 | 0 |
| good | C2 | 0.695 ± 0.089 | 11427.1 ± 2691.9 | 0.213 ± 0.042 | 0.854 ± 0.018 | 0.194 ± 0.001 | 0.485 ± 0.057 | 0 | 0 |
| good | C3 | 0.660 ± 0.095 | 12515.5 ± 2937.8 | 0.235 ± 0.049 | 0.833 ± 0.020 | 0.194 ± 0.001 | 0.476 ± 0.062 | 0 | 0 |
| good | C4-Mean | 0.691 ± 0.073 | 11700.7 ± 2319.2 | 0.242 ± 0.048 | 0.817 ± 0.020 | 0.194 ± 0.001 | 0.470 ± 0.065 | 0 | 0 |
| good | C4-Risk-0.05 | 0.693 ± 0.074 | 11605.5 ± 2194.1 | 0.243 ± 0.048 | 0.817 ± 0.020 | 0.194 ± 0.001 | 0.471 ± 0.062 | 0 | 0 |
| good | C4-Risk-0.10 | 0.693 ± 0.074 | 11605.5 ± 2194.1 | 0.243 ± 0.048 | 0.817 ± 0.020 | 0.194 ± 0.001 | 0.471 ± 0.062 | 0 | 0 |
| good | C4-Risk-0.20 | 0.691 ± 0.073 | 11700.7 ± 2319.2 | 0.242 ± 0.048 | 0.817 ± 0.020 | 0.194 ± 0.001 | 0.470 ± 0.065 | 0 | 0 |
| good | C4-Risk-0.50 | 0.691 ± 0.073 | 11700.7 ± 2319.2 | 0.242 ± 0.048 | 0.817 ± 0.020 | 0.194 ± 0.001 | 0.470 ± 0.065 | 0 | 0 |
| good | C5-MILP | 0.701 ± 0.069 | 11435.5 ± 1994.9 | 0.242 ± 0.048 | 0.817 ± 0.020 | 0.194 ± 0.001 | 0.467 ± 0.065 | 0 | 6443 |
| moderate | C1 | 0.489 ± 0.111 | 18429.7 ± 3539.2 | 0.127 ± 0.023 | 0.871 ± 0.018 | 0.294 ± 0.001 | 0.393 ± 0.050 | 0 | 0 |
| moderate | C2 | 0.490 ± 0.115 | 17378.6 ± 3866.6 | 0.180 ± 0.039 | 0.886 ± 0.019 | 0.195 ± 0.001 | 0.354 ± 0.084 | 0 | 0 |
| moderate | C3 | 0.475 ± 0.114 | 17968.8 ± 3595.9 | 0.191 ± 0.045 | 0.876 ± 0.020 | 0.195 ± 0.001 | 0.364 ± 0.089 | 0 | 0 |
| moderate | C4-Mean | 0.506 ± 0.089 | 16428.5 ± 3203.3 | 0.220 ± 0.041 | 0.836 ± 0.019 | 0.195 ± 0.001 | 0.354 ± 0.080 | 0 | 0 |
| moderate | C4-Risk-0.05 | 0.513 ± 0.103 | 16245.1 ± 3285.5 | 0.222 ± 0.041 | 0.834 ± 0.019 | 0.195 ± 0.001 | 0.353 ± 0.080 | 0 | 0 |
| moderate | C4-Risk-0.10 | 0.513 ± 0.103 | 16245.1 ± 3285.5 | 0.222 ± 0.041 | 0.834 ± 0.019 | 0.195 ± 0.001 | 0.353 ± 0.080 | 0 | 0 |
| moderate | C4-Risk-0.20 | 0.506 ± 0.096 | 16476.8 ± 3203.7 | 0.221 ± 0.041 | 0.835 ± 0.019 | 0.194 ± 0.001 | 0.354 ± 0.077 | 0 | 0 |
| moderate | C4-Risk-0.50 | 0.506 ± 0.089 | 16428.5 ± 3203.3 | 0.220 ± 0.041 | 0.836 ± 0.019 | 0.195 ± 0.001 | 0.354 ± 0.080 | 0 | 0 |
| moderate | C5-MILP | 0.515 ± 0.090 | 16237.6 ± 3023.4 | 0.220 ± 0.041 | 0.836 ± 0.019 | 0.194 ± 0.001 | 0.360 ± 0.080 | 0 | 5809 |
| severe | C1 | 0.276 ± 0.086 | 25553.2 ± 3300.8 | 0.126 ± 0.023 | 0.872 ± 0.019 | 0.295 ± 0.001 | 0.361 ± 0.029 | 0 | 0 |
| severe | C2 | 0.329 ± 0.072 | 22218.9 ± 2343.9 | 0.164 ± 0.033 | 0.904 ± 0.019 | 0.195 ± 0.001 | 0.282 ± 0.031 | 0 | 0 |
| severe | C3 | 0.328 ± 0.063 | 22306.5 ± 2314.2 | 0.168 ± 0.032 | 0.898 ± 0.020 | 0.195 ± 0.001 | 0.269 ± 0.031 | 0 | 0 |
| severe | C4-Mean | 0.348 ± 0.078 | 21921.9 ± 2627.3 | 0.192 ± 0.032 | 0.863 ± 0.017 | 0.195 ± 0.001 | 0.289 ± 0.062 | 0 | 0 |
| severe | C4-Risk-0.05 | 0.344 ± 0.078 | 22001.0 ± 2728.7 | 0.192 ± 0.032 | 0.862 ± 0.017 | 0.195 ± 0.001 | 0.291 ± 0.059 | 0 | 0 |
| severe | C4-Risk-0.10 | 0.344 ± 0.078 | 22001.0 ± 2728.7 | 0.192 ± 0.032 | 0.862 ± 0.017 | 0.195 ± 0.001 | 0.291 ± 0.059 | 0 | 0 |
| severe | C4-Risk-0.20 | 0.344 ± 0.078 | 22001.0 ± 2728.7 | 0.192 ± 0.032 | 0.862 ± 0.017 | 0.195 ± 0.001 | 0.291 ± 0.059 | 0 | 0 |
| severe | C4-Risk-0.50 | 0.345 ± 0.082 | 22182.1 ± 2558.6 | 0.191 ± 0.032 | 0.863 ± 0.017 | 0.195 ± 0.001 | 0.294 ± 0.061 | 0 | 0 |
| severe | C5-MILP | 0.344 ± 0.079 | 22134.8 ± 2472.0 | 0.191 ± 0.032 | 0.863 ± 0.017 | 0.195 ± 0.001 | 0.290 ± 0.059 | 0 | 5194 |

## C5-MILP solver time and fallback summary

- Solver calls: 17446; call-time mean: 1.09445 ms; call-time P95: 1.3182 ms; maximum: 19.6519 ms.
- Total fallback count across all C5-MILP replications: 0.

## Paired statistics

All policies versus C4-Mean; additionally C4-Risk-0.05 versus C5-MILP. BH correction is across every comparison and KPI in this table.

| Regime | Contrast | KPI | Mean difference | 95% CI | p | BH-adjusted p |
|---|---|---|---:|---:|---:|---:|
| good | C1 - C4-Mean | completion_rate | 0.048572 | [0.0172435, 0.0799006] | 0.003066 | 0.01774 |
| good | C1 - C4-Mean | mean_censored_waiting_delay_s | -1480.96 | [-2561.42, -400.497] | 0.008227 | 0.04039 |
| good | C1 - C4-Mean | urgent_on_time_rate | -0.114192 | [-0.125994, -0.10239] | 1.103e-24 | 1.786e-23 |
| good | C1 - C4-Mean | pad_utilization | 0.0529604 | [0.0488919, 0.0570288] | 1.902e-30 | 7.705e-29 |
| good | C1 - C4-Mean | min_soc | 0.0993655 | [0.0990945, 0.0996366] | 9.252e-101 | 1.499e-98 |
| good | C1 - C4-Mean | mean_terminal_soc | -0.00711601 | [-0.0279443, 0.0137123] | 0.4956 | 0.7446 |
| good | C2 - C4-Mean | completion_rate | 0.00395362 | [-0.0290766, 0.0369839] | 0.8109 | 0.995 |
| good | C2 - C4-Mean | mean_censored_waiting_delay_s | -273.528 | [-1293.22, 746.166] | 0.5923 | 0.8344 |
| good | C2 - C4-Mean | urgent_on_time_rate | -0.0287572 | [-0.0346218, -0.0228926] | 3.273e-13 | 2.945e-12 |
| good | C2 - C4-Mean | pad_utilization | 0.0370723 | [0.0331317, 0.0410129] | 3.725e-24 | 5.486e-23 |
| good | C2 - C4-Mean | min_soc | 2.11794e-05 | [-0.000274765, 0.000317124] | 0.8862 | 1 |
| good | C2 - C4-Mean | mean_terminal_soc | 0.0149069 | [-0.0112236, 0.0410373] | 0.2572 | 0.6038 |
| good | C3 - C4-Mean | completion_rate | -0.0310365 | [-0.066038, 0.00396492] | 0.08096 | 0.2851 |
| good | C3 - C4-Mean | mean_censored_waiting_delay_s | 814.835 | [-231.974, 1861.64] | 0.1242 | 0.3869 |
| good | C3 - C4-Mean | urgent_on_time_rate | -0.00750527 | [-0.0111373, -0.00387324] | 0.0001309 | 0.0008836 |
| good | C3 - C4-Mean | pad_utilization | 0.0160657 | [0.0127837, 0.0193478] | 3.465e-13 | 2.954e-12 |
| good | C3 - C4-Mean | min_soc | -7.09091e-05 | [-0.0004325, 0.000290682] | 0.6952 | 0.9083 |
| good | C3 - C4-Mean | mean_terminal_soc | 0.00590694 | [-0.0213572, 0.0331711] | 0.6652 | 0.898 |
| good | C4-Risk-0.05 - C4-Mean | completion_rate | 0.00210507 | [-0.00340097, 0.00761111] | 0.446 | 0.7437 |
| good | C4-Risk-0.05 - C4-Mean | mean_censored_waiting_delay_s | -95.1953 | [-339.033, 148.643] | 0.4365 | 0.7437 |
| good | C4-Risk-0.05 - C4-Mean | urgent_on_time_rate | 0.000528363 | [-0.000198864, 0.00125559] | 0.1507 | 0.4257 |
| good | C4-Risk-0.05 - C4-Mean | pad_utilization | -0.000262449 | [-0.000853644, 0.000328745] | 0.3767 | 0.7179 |
| good | C4-Risk-0.05 - C4-Mean | min_soc | 7.95139e-05 | [-0.000109134, 0.000268162] | 0.4011 | 0.722 |
| good | C4-Risk-0.05 - C4-Mean | mean_terminal_soc | 0.00140726 | [-0.0053269, 0.00814142] | 0.6764 | 0.8981 |
| good | C4-Risk-0.10 - C4-Mean | completion_rate | 0.00210507 | [-0.00340097, 0.00761111] | 0.446 | 0.7437 |
| good | C4-Risk-0.10 - C4-Mean | mean_censored_waiting_delay_s | -95.1953 | [-339.033, 148.643] | 0.4365 | 0.7437 |
| good | C4-Risk-0.10 - C4-Mean | urgent_on_time_rate | 0.000528363 | [-0.000198864, 0.00125559] | 0.1507 | 0.4257 |
| good | C4-Risk-0.10 - C4-Mean | pad_utilization | -0.000262449 | [-0.000853644, 0.000328745] | 0.3767 | 0.7179 |
| good | C4-Risk-0.10 - C4-Mean | min_soc | 7.95139e-05 | [-0.000109134, 0.000268162] | 0.4011 | 0.722 |
| good | C4-Risk-0.10 - C4-Mean | mean_terminal_soc | 0.00140726 | [-0.0053269, 0.00814142] | 0.6764 | 0.8981 |
| good | C4-Risk-0.20 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.20 - C4-Mean | mean_censored_waiting_delay_s | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.20 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.20 - C4-Mean | pad_utilization | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.20 - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.20 - C4-Mean | mean_terminal_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.50 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.50 - C4-Mean | mean_censored_waiting_delay_s | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.50 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.50 - C4-Mean | pad_utilization | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.50 - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.50 - C4-Mean | mean_terminal_soc | 0 | [0, 0] | 1 | 1 |
| good | C5-MILP - C4-Mean | completion_rate | 0.00917165 | [-0.00288349, 0.0212268] | 0.1327 | 0.3982 |
| good | C5-MILP - C4-Mean | mean_censored_waiting_delay_s | -265.18 | [-676.44, 146.08] | 0.2011 | 0.5042 |
| good | C5-MILP - C4-Mean | urgent_on_time_rate | -0.000361214 | [-0.000754808, 3.238e-05] | 0.0712 | 0.2621 |
| good | C5-MILP - C4-Mean | pad_utilization | 9.8942e-05 | [-3.83197e-05, 0.000236204] | 0.1538 | 0.4257 |
| good | C5-MILP - C4-Mean | min_soc | -7.10901e-05 | [-0.000197714, 5.55339e-05] | 0.2647 | 0.611 |
| good | C5-MILP - C4-Mean | mean_terminal_soc | -0.00288865 | [-0.00712952, 0.00135223] | 0.1773 | 0.4559 |
| good | C4-Risk-0.05 - C5-MILP | completion_rate | -0.00706657 | [-0.0190661, 0.00493299] | 0.2423 | 0.5788 |
| good | C4-Risk-0.05 - C5-MILP | mean_censored_waiting_delay_s | 169.985 | [-134.774, 474.743] | 0.2678 | 0.611 |
| good | C4-Risk-0.05 - C5-MILP | urgent_on_time_rate | 0.000889577 | [6.19659e-05, 0.00171719] | 0.03569 | 0.1432 |
| good | C4-Risk-0.05 - C5-MILP | pad_utilization | -0.000361391 | [-0.000952123, 0.00022934] | 0.2248 | 0.5518 |
| good | C4-Risk-0.05 - C5-MILP | min_soc | 0.000150604 | [-3.32199e-05, 0.000334428] | 0.1061 | 0.337 |
| good | C4-Risk-0.05 - C5-MILP | mean_terminal_soc | 0.00429591 | [-0.00134166, 0.00993347] | 0.1321 | 0.3982 |
| moderate | C1 - C4-Mean | completion_rate | -0.0172661 | [-0.0600249, 0.0254928] | 0.421 | 0.7437 |
| moderate | C1 - C4-Mean | mean_censored_waiting_delay_s | 2001.17 | [631.882, 3370.45] | 0.005038 | 0.02815 |
| moderate | C1 - C4-Mean | urgent_on_time_rate | -0.0936725 | [-0.102951, -0.0843938] | 1.725e-25 | 3.105e-24 |
| moderate | C1 - C4-Mean | pad_utilization | 0.0354226 | [0.0314617, 0.0393835] | 3.281e-23 | 4.429e-22 |
| moderate | C1 - C4-Mean | min_soc | 0.0997527 | [0.0993187, 0.100187] | 7.917e-91 | 4.275e-89 |
| moderate | C1 - C4-Mean | mean_terminal_soc | 0.0388371 | [0.0143474, 0.0633268] | 0.002504 | 0.01503 |
| moderate | C2 - C4-Mean | completion_rate | -0.016504 | [-0.0520604, 0.0190524] | 0.3555 | 0.7116 |
| moderate | C2 - C4-Mean | mean_censored_waiting_delay_s | 950.02 | [-134.777, 2034.82] | 0.08467 | 0.2918 |
| moderate | C2 - C4-Mean | urgent_on_time_rate | -0.0400352 | [-0.0457334, -0.034337] | 6.777e-19 | 7.842e-18 |
| moderate | C2 - C4-Mean | pad_utilization | 0.0501142 | [0.0455466, 0.0546817] | 4.335e-27 | 1.146e-25 |
| moderate | C2 - C4-Mean | min_soc | 0.000172199 | [-0.000195944, 0.000540343] | 0.3518 | 0.7116 |
| moderate | C2 - C4-Mean | mean_terminal_soc | 3.54532e-05 | [-0.0335497, 0.0336206] | 0.9983 | 1 |
| moderate | C3 - C4-Mean | completion_rate | -0.0316129 | [-0.070106, 0.00688014] | 0.1053 | 0.337 |
| moderate | C3 - C4-Mean | mean_censored_waiting_delay_s | 1540.24 | [443.812, 2636.66] | 0.006857 | 0.03471 |
| moderate | C3 - C4-Mean | urgent_on_time_rate | -0.0295096 | [-0.0354092, -0.02361] | 1.695e-13 | 1.615e-12 |
| moderate | C3 - C4-Mean | pad_utilization | 0.0400323 | [0.0354907, 0.0445738] | 6.074e-23 | 7.569e-22 |
| moderate | C3 - C4-Mean | min_soc | 0.000170815 | [-0.000255456, 0.000597086] | 0.4246 | 0.7437 |
| moderate | C3 - C4-Mean | mean_terminal_soc | 0.00957245 | [-0.0278257, 0.0469706] | 0.6093 | 0.8509 |
| moderate | C4-Risk-0.05 - C4-Mean | completion_rate | 0.00703373 | [-0.00948578, 0.0235532] | 0.3964 | 0.722 |
| moderate | C4-Risk-0.05 - C4-Mean | mean_censored_waiting_delay_s | -183.431 | [-578.873, 212.012] | 0.3558 | 0.7116 |
| moderate | C4-Risk-0.05 - C4-Mean | urgent_on_time_rate | 0.00125695 | [0.000229565, 0.00228435] | 0.01753 | 0.07473 |
| moderate | C4-Risk-0.05 - C4-Mean | pad_utilization | -0.00124791 | [-0.00211824, -0.000377578] | 0.00586 | 0.03062 |
| moderate | C4-Risk-0.05 - C4-Mean | min_soc | -3.29343e-05 | [-0.000311649, 0.00024578] | 0.8133 | 0.995 |
| moderate | C4-Risk-0.05 - C4-Mean | mean_terminal_soc | -0.00126271 | [-0.00940769, 0.00688226] | 0.7567 | 0.9503 |
| moderate | C4-Risk-0.10 - C4-Mean | completion_rate | 0.00703373 | [-0.00948578, 0.0235532] | 0.3964 | 0.722 |
| moderate | C4-Risk-0.10 - C4-Mean | mean_censored_waiting_delay_s | -183.431 | [-578.873, 212.012] | 0.3558 | 0.7116 |
| moderate | C4-Risk-0.10 - C4-Mean | urgent_on_time_rate | 0.00125695 | [0.000229565, 0.00228435] | 0.01753 | 0.07473 |
| moderate | C4-Risk-0.10 - C4-Mean | pad_utilization | -0.00124791 | [-0.00211824, -0.000377578] | 0.00586 | 0.03062 |
| moderate | C4-Risk-0.10 - C4-Mean | min_soc | -3.29343e-05 | [-0.000311649, 0.00024578] | 0.8133 | 0.995 |
| moderate | C4-Risk-0.10 - C4-Mean | mean_terminal_soc | -0.00126271 | [-0.00940769, 0.00688226] | 0.7567 | 0.9503 |
| moderate | C4-Risk-0.20 - C4-Mean | completion_rate | -0.000486858 | [-0.0192064, 0.0182327] | 0.9585 | 1 |
| moderate | C4-Risk-0.20 - C4-Mean | mean_censored_waiting_delay_s | 48.2443 | [-398.661, 495.15] | 0.8292 | 0.995 |
| moderate | C4-Risk-0.20 - C4-Mean | urgent_on_time_rate | 0.000443029 | [-0.000536718, 0.00142278] | 0.368 | 0.7179 |
| moderate | C4-Risk-0.20 - C4-Mean | pad_utilization | -0.000818513 | [-0.00144323, -0.000193797] | 0.01129 | 0.0538 |
| moderate | C4-Risk-0.20 - C4-Mean | min_soc | -7.09213e-05 | [-0.000256051, 0.000114208] | 0.4451 | 0.7437 |
| moderate | C4-Risk-0.20 - C4-Mean | mean_terminal_soc | -0.000523364 | [-0.00852133, 0.0074746] | 0.8959 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | mean_censored_waiting_delay_s | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | pad_utilization | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | mean_terminal_soc | 0 | [0, 0] | 1 | 1 |
| moderate | C5-MILP - C4-Mean | completion_rate | 0.00826149 | [-0.000663938, 0.0171869] | 0.06888 | 0.2595 |
| moderate | C5-MILP - C4-Mean | mean_censored_waiting_delay_s | -190.934 | [-448.263, 66.3956] | 0.1424 | 0.4193 |
| moderate | C5-MILP - C4-Mean | urgent_on_time_rate | -0.000695224 | [-0.00147608, 8.56284e-05] | 0.07976 | 0.2851 |
| moderate | C5-MILP - C4-Mean | pad_utilization | 0.000345078 | [-0.000322512, 0.00101267] | 0.304 | 0.6642 |
| moderate | C5-MILP - C4-Mean | min_soc | -8.58743e-05 | [-0.000244436, 7.2687e-05] | 0.2818 | 0.6271 |
| moderate | C5-MILP - C4-Mean | mean_terminal_soc | 0.00573415 | [-0.00602018, 0.0174885] | 0.3317 | 0.6979 |
| moderate | C4-Risk-0.05 - C5-MILP | completion_rate | -0.00122776 | [-0.0165581, 0.0141026] | 0.8728 | 1 |
| moderate | C4-Risk-0.05 - C5-MILP | mean_censored_waiting_delay_s | 7.5034 | [-362.846, 377.853] | 0.9677 | 1 |
| moderate | C4-Risk-0.05 - C5-MILP | urgent_on_time_rate | 0.00195218 | [0.00082779, 0.00307657] | 0.001035 | 0.006705 |
| moderate | C4-Risk-0.05 - C5-MILP | pad_utilization | -0.00159299 | [-0.00258079, -0.000605182] | 0.002146 | 0.01337 |
| moderate | C4-Risk-0.05 - C5-MILP | min_soc | 5.294e-05 | [-0.000206196, 0.000312076] | 0.6832 | 0.8998 |
| moderate | C4-Risk-0.05 - C5-MILP | mean_terminal_soc | -0.00699686 | [-0.019939, 0.00594527] | 0.2826 | 0.6271 |
| severe | C1 - C4-Mean | completion_rate | -0.0718202 | [-0.0969796, -0.0466608] | 5.943e-07 | 4.377e-06 |
| severe | C1 - C4-Mean | mean_censored_waiting_delay_s | 3631.27 | [2814.16, 4448.38] | 7.481e-12 | 6.06e-11 |
| severe | C1 - C4-Mean | urgent_on_time_rate | -0.0656712 | [-0.0719099, -0.0594325] | 2.732e-26 | 5.532e-25 |
| severe | C1 - C4-Mean | pad_utilization | 0.00989864 | [0.00611371, 0.0136836] | 3.202e-06 | 2.255e-05 |
| severe | C1 - C4-Mean | min_soc | 0.099806 | [0.0994155, 0.100196] | 4.354e-93 | 3.526e-91 |
| severe | C1 - C4-Mean | mean_terminal_soc | 0.0717199 | [0.0510248, 0.0924151] | 7.535e-09 | 5.813e-08 |
| severe | C2 - C4-Mean | completion_rate | -0.0183197 | [-0.0468062, 0.0101668] | 0.2023 | 0.5042 |
| severe | C2 - C4-Mean | mean_censored_waiting_delay_s | 296.988 | [-566.094, 1160.07] | 0.4925 | 0.7446 |
| severe | C2 - C4-Mean | urgent_on_time_rate | -0.0276688 | [-0.0328054, -0.0225322] | 1.358e-14 | 1.466e-13 |
| severe | C2 - C4-Mean | pad_utilization | 0.0409757 | [0.03753, 0.0444215] | 1.166e-28 | 3.777e-27 |
| severe | C2 - C4-Mean | min_soc | -0.000210405 | [-0.000623189, 0.00020238] | 0.3107 | 0.6642 |
| severe | C2 - C4-Mean | mean_terminal_soc | -0.00753339 | [-0.0252352, 0.0101684] | 0.3966 | 0.722 |
| severe | C3 - C4-Mean | completion_rate | -0.020231 | [-0.0446108, 0.00414875] | 0.1018 | 0.3365 |
| severe | C3 - C4-Mean | mean_censored_waiting_delay_s | 384.584 | [-371.326, 1140.49] | 0.3116 | 0.6642 |
| severe | C3 - C4-Mean | urgent_on_time_rate | -0.0236987 | [-0.028148, -0.0192493] | 2.007e-14 | 2.032e-13 |
| severe | C3 - C4-Mean | pad_utilization | 0.0355725 | [0.0323206, 0.0388244] | 4.952e-27 | 1.146e-25 |
| severe | C3 - C4-Mean | min_soc | 4.3103e-05 | [-0.00034493, 0.000431136] | 0.8243 | 0.995 |
| severe | C3 - C4-Mean | mean_terminal_soc | -0.019728 | [-0.038139, -0.0013169] | 0.03624 | 0.1432 |
| severe | C4-Risk-0.05 - C4-Mean | completion_rate | -0.00418502 | [-0.0159323, 0.00756224] | 0.4774 | 0.7437 |
| severe | C4-Risk-0.05 - C4-Mean | mean_censored_waiting_delay_s | 79.1143 | [-277.099, 435.328] | 0.6573 | 0.8949 |
| severe | C4-Risk-0.05 - C4-Mean | urgent_on_time_rate | 0.000250178 | [-0.000439345, 0.0009397] | 0.4694 | 0.7437 |
| severe | C4-Risk-0.05 - C4-Mean | pad_utilization | -0.000219609 | [-0.00087061, 0.000431392] | 0.501 | 0.7446 |
| severe | C4-Risk-0.05 - C4-Mean | min_soc | -0.000181671 | [-0.000437747, 7.44051e-05] | 0.1603 | 0.4257 |
| severe | C4-Risk-0.05 - C4-Mean | mean_terminal_soc | 0.00172327 | [-0.00786568, 0.0113122] | 0.7195 | 0.9178 |
| severe | C4-Risk-0.10 - C4-Mean | completion_rate | -0.00418502 | [-0.0159323, 0.00756224] | 0.4774 | 0.7437 |
| severe | C4-Risk-0.10 - C4-Mean | mean_censored_waiting_delay_s | 79.1143 | [-277.099, 435.328] | 0.6573 | 0.8949 |
| severe | C4-Risk-0.10 - C4-Mean | urgent_on_time_rate | 0.000250178 | [-0.000439345, 0.0009397] | 0.4694 | 0.7437 |
| severe | C4-Risk-0.10 - C4-Mean | pad_utilization | -0.000219609 | [-0.00087061, 0.000431392] | 0.501 | 0.7446 |
| severe | C4-Risk-0.10 - C4-Mean | min_soc | -0.000181671 | [-0.000437747, 7.44051e-05] | 0.1603 | 0.4257 |
| severe | C4-Risk-0.10 - C4-Mean | mean_terminal_soc | 0.00172327 | [-0.00786568, 0.0113122] | 0.7195 | 0.9178 |
| severe | C4-Risk-0.20 - C4-Mean | completion_rate | -0.00418502 | [-0.0159323, 0.00756224] | 0.4774 | 0.7437 |
| severe | C4-Risk-0.20 - C4-Mean | mean_censored_waiting_delay_s | 79.1143 | [-277.099, 435.328] | 0.6573 | 0.8949 |
| severe | C4-Risk-0.20 - C4-Mean | urgent_on_time_rate | 0.000250178 | [-0.000439345, 0.0009397] | 0.4694 | 0.7437 |
| severe | C4-Risk-0.20 - C4-Mean | pad_utilization | -0.000219609 | [-0.00087061, 0.000431392] | 0.501 | 0.7446 |
| severe | C4-Risk-0.20 - C4-Mean | min_soc | -0.000181671 | [-0.000437747, 7.44051e-05] | 0.1603 | 0.4257 |
| severe | C4-Risk-0.20 - C4-Mean | mean_terminal_soc | 0.00172327 | [-0.00786568, 0.0113122] | 0.7195 | 0.9178 |
| severe | C4-Risk-0.50 - C4-Mean | completion_rate | -0.00299285 | [-0.012694, 0.00670834] | 0.5382 | 0.7784 |
| severe | C4-Risk-0.50 - C4-Mean | mean_censored_waiting_delay_s | 260.183 | [-46.258, 566.623] | 0.0943 | 0.3183 |
| severe | C4-Risk-0.50 - C4-Mean | urgent_on_time_rate | -0.000154422 | [-0.000626375, 0.000317531] | 0.5139 | 0.7508 |
| severe | C4-Risk-0.50 - C4-Mean | pad_utilization | 2.6016e-05 | [-0.000479373, 0.000531405] | 0.918 | 1 |
| severe | C4-Risk-0.50 - C4-Mean | min_soc | -5.82405e-05 | [-0.000256207, 0.000139726] | 0.5571 | 0.7987 |
| severe | C4-Risk-0.50 - C4-Mean | mean_terminal_soc | 0.00456638 | [-0.00556281, 0.0146956] | 0.3694 | 0.7179 |
| severe | C5-MILP - C4-Mean | completion_rate | -0.00332053 | [-0.0148567, 0.00821569] | 0.5656 | 0.8038 |
| severe | C5-MILP - C4-Mean | mean_censored_waiting_delay_s | 212.931 | [-92.6947, 518.556] | 0.1678 | 0.4384 |
| severe | C5-MILP - C4-Mean | urgent_on_time_rate | -0.000471513 | [-0.000969236, 2.62102e-05] | 0.06282 | 0.2423 |
| severe | C5-MILP - C4-Mean | pad_utilization | 0.000418186 | [8.89135e-05, 0.000747459] | 0.01387 | 0.06242 |
| severe | C5-MILP - C4-Mean | min_soc | -9.53921e-05 | [-0.000257591, 6.68068e-05] | 0.243 | 0.5788 |
| severe | C5-MILP - C4-Mean | mean_terminal_soc | 0.000491689 | [-0.00952462, 0.010508] | 0.9218 | 1 |
| severe | C4-Risk-0.05 - C5-MILP | completion_rate | -0.000864487 | [-0.0165745, 0.0148456] | 0.9124 | 1 |
| severe | C4-Risk-0.05 - C5-MILP | mean_censored_waiting_delay_s | -133.817 | [-543.27, 275.637] | 0.5144 | 0.7508 |
| severe | C4-Risk-0.05 - C5-MILP | urgent_on_time_rate | 0.000721691 | [0.000168471, 0.00127491] | 0.01163 | 0.05382 |
| severe | C4-Risk-0.05 - C5-MILP | pad_utilization | -0.000637795 | [-0.0011712, -0.000104386] | 0.0201 | 0.08349 |
| severe | C4-Risk-0.05 - C5-MILP | min_soc | -8.62788e-05 | [-0.000320363, 0.000147805] | 0.4624 | 0.7437 |
| severe | C4-Risk-0.05 - C5-MILP | mean_terminal_soc | 0.00123158 | [-0.0101211, 0.0125842] | 0.8283 | 0.995 |
