# Exp2 — Risk-aware policies and C5-MILP (50-seed CRN replications)

All statistics are paired by seed within regime. Rates/SOC/utilization are fractions and delays are seconds.

## Summary

| Regime | Policy | Completion mean ± SD | Censored wait s mean ± SD | Urgent on-time mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD | Fallbacks | Solver calls |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| good | C1 | 0.998 ± 0.001 | 45.6 ± 71.9 | 0.963 ± 0.046 | 0.580 ± 0.027 | 0.293 ± 0.001 | 0.501 ± 0.019 | 0 | 0 |
| good | C2 | 0.998 ± 0.001 | 2.8 ± 0.6 | 0.999 ± 0.003 | 0.871 ± 0.011 | 0.528 ± 0.043 | 0.895 ± 0.004 | 0 | 0 |
| good | C3 | 0.998 ± 0.001 | 2.8 ± 0.5 | 0.999 ± 0.003 | 0.872 ± 0.011 | 0.546 ± 0.038 | 0.896 ± 0.003 | 0 | 0 |
| good | C4-Mean | 0.998 ± 0.001 | 2.7 ± 0.5 | 0.999 ± 0.003 | 0.871 ± 0.011 | 0.546 ± 0.038 | 0.896 ± 0.003 | 0 | 0 |
| good | C4-Risk-0.05 | 0.998 ± 0.001 | 2.7 ± 0.5 | 0.999 ± 0.003 | 0.871 ± 0.011 | 0.546 ± 0.038 | 0.896 ± 0.003 | 0 | 0 |
| good | C4-Risk-0.10 | 0.998 ± 0.001 | 2.7 ± 0.5 | 0.999 ± 0.003 | 0.871 ± 0.011 | 0.546 ± 0.038 | 0.896 ± 0.003 | 0 | 0 |
| good | C4-Risk-0.20 | 0.998 ± 0.001 | 2.7 ± 0.5 | 0.999 ± 0.003 | 0.871 ± 0.011 | 0.546 ± 0.038 | 0.896 ± 0.003 | 0 | 0 |
| good | C4-Risk-0.50 | 0.998 ± 0.001 | 2.7 ± 0.5 | 0.999 ± 0.003 | 0.871 ± 0.011 | 0.546 ± 0.038 | 0.896 ± 0.003 | 0 | 0 |
| good | C5-MILP | 0.998 ± 0.001 | 2.7 ± 0.5 | 0.999 ± 0.003 | 0.796 ± 0.026 | 0.546 ± 0.038 | 0.892 ± 0.003 | 0 | 84441 |
| moderate | C1 | 0.471 ± 0.129 | 16834.6 ± 4914.7 | 0.257 ± 0.043 | 0.816 ± 0.028 | 0.294 ± 0.001 | 0.361 ± 0.032 | 0 | 0 |
| moderate | C2 | 0.619 ± 0.121 | 10169.0 ± 3597.4 | 0.405 ± 0.058 | 0.991 ± 0.002 | 0.194 ± 0.001 | 0.303 ± 0.061 | 0 | 0 |
| moderate | C3 | 0.599 ± 0.106 | 10613.3 ± 2853.0 | 0.435 ± 0.052 | 0.989 ± 0.003 | 0.194 ± 0.001 | 0.306 ± 0.058 | 0 | 0 |
| moderate | C4-Mean | 0.801 ± 0.071 | 2590.7 ± 1519.7 | 0.750 ± 0.089 | 0.954 ± 0.006 | 0.194 ± 0.001 | 0.310 ± 0.061 | 0 | 0 |
| moderate | C4-Risk-0.05 | 0.782 ± 0.083 | 2807.8 ± 1740.8 | 0.747 ± 0.089 | 0.954 ± 0.006 | 0.195 ± 0.001 | 0.301 ± 0.061 | 0 | 0 |
| moderate | C4-Risk-0.10 | 0.782 ± 0.083 | 2807.8 ± 1740.8 | 0.747 ± 0.089 | 0.954 ± 0.006 | 0.195 ± 0.001 | 0.301 ± 0.061 | 0 | 0 |
| moderate | C4-Risk-0.20 | 0.793 ± 0.073 | 2649.3 ± 1589.7 | 0.748 ± 0.089 | 0.954 ± 0.006 | 0.194 ± 0.001 | 0.295 ± 0.060 | 0 | 0 |
| moderate | C4-Risk-0.50 | 0.801 ± 0.071 | 2590.7 ± 1519.7 | 0.750 ± 0.089 | 0.954 ± 0.006 | 0.194 ± 0.001 | 0.310 ± 0.061 | 0 | 0 |
| moderate | C5-MILP | 0.802 ± 0.080 | 2609.4 ± 1718.1 | 0.750 ± 0.088 | 0.953 ± 0.006 | 0.194 ± 0.001 | 0.300 ± 0.050 | 0 | 51249 |
| severe | C1 | 0.351 ± 0.056 | 20758.4 ± 3028.4 | 0.249 ± 0.039 | 0.817 ± 0.028 | 0.294 ± 0.001 | 0.347 ± 0.019 | 0 | 0 |
| severe | C2 | 0.445 ± 0.090 | 15666.0 ± 2938.7 | 0.346 ± 0.041 | 0.992 ± 0.003 | 0.194 ± 0.001 | 0.268 ± 0.027 | 0 | 0 |
| severe | C3 | 0.453 ± 0.068 | 15370.0 ± 2072.7 | 0.367 ± 0.042 | 0.989 ± 0.003 | 0.194 ± 0.001 | 0.254 ± 0.025 | 0 | 0 |
| severe | C4-Mean | 0.475 ± 0.079 | 14096.2 ± 2367.7 | 0.402 ± 0.047 | 0.973 ± 0.003 | 0.194 ± 0.001 | 0.271 ± 0.029 | 0 | 0 |
| severe | C4-Risk-0.05 | 0.469 ± 0.067 | 14160.0 ± 2073.4 | 0.402 ± 0.047 | 0.973 ± 0.003 | 0.194 ± 0.001 | 0.265 ± 0.027 | 0 | 0 |
| severe | C4-Risk-0.10 | 0.469 ± 0.067 | 14160.0 ± 2073.4 | 0.402 ± 0.047 | 0.973 ± 0.003 | 0.194 ± 0.001 | 0.265 ± 0.027 | 0 | 0 |
| severe | C4-Risk-0.20 | 0.469 ± 0.067 | 14160.0 ± 2073.4 | 0.402 ± 0.047 | 0.973 ± 0.003 | 0.194 ± 0.001 | 0.265 ± 0.027 | 0 | 0 |
| severe | C4-Risk-0.50 | 0.475 ± 0.073 | 14021.0 ± 2169.9 | 0.402 ± 0.047 | 0.973 ± 0.003 | 0.194 ± 0.001 | 0.268 ± 0.029 | 0 | 0 |
| severe | C5-MILP | 0.475 ± 0.070 | 14119.0 ± 2188.7 | 0.402 ± 0.047 | 0.972 ± 0.003 | 0.194 ± 0.001 | 0.263 ± 0.031 | 0 | 31089 |

## C5-MILP solver time and fallback summary

- Solver calls: 166779; call-time mean: 2.65862 ms; call-time P95: 7.24375 ms; maximum: 88.7375 ms.
- Total fallback count across all C5-MILP replications: 0.

## Paired statistics

All policies versus C4-Mean; additionally C4-Risk-0.05 versus C5-MILP. BH correction is across every comparison and KPI in this table.

| Regime | Contrast | KPI | Mean difference | 95% CI | p | BH-adjusted p |
|---|---|---|---:|---:|---:|---:|
| good | C1 - C4-Mean | completion_rate | -5.5849e-05 | [-0.000123541, 1.18425e-05] | 0.1037 | 0.2546 |
| good | C1 - C4-Mean | mean_censored_waiting_delay_s | 42.8414 | [22.4129, 63.2699] | 0.0001072 | 0.0003947 |
| good | C1 - C4-Mean | urgent_on_time_rate | -0.0356117 | [-0.0485841, -0.0226394] | 1.288e-06 | 5.349e-06 |
| good | C1 - C4-Mean | pad_utilization | -0.290556 | [-0.295471, -0.28564] | 5.813e-62 | 2.354e-60 |
| good | C1 - C4-Mean | min_soc | -0.252526 | [-0.263404, -0.241647] | 2.873e-42 | 4.654e-41 |
| good | C1 - C4-Mean | mean_terminal_soc | -0.395141 | [-0.400485, -0.389797] | 1.032e-66 | 5.572e-65 |
| good | C2 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C2 - C4-Mean | mean_censored_waiting_delay_s | 0.0630851 | [0.0261702, 0.1] | 0.001218 | 0.00387 |
| good | C2 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C2 - C4-Mean | pad_utilization | 0.000379293 | [0.000129834, 0.000628751] | 0.00363 | 0.01131 |
| good | C2 - C4-Mean | min_soc | -0.0182209 | [-0.0243122, -0.0121296] | 2.249e-07 | 1.012e-06 |
| good | C2 - C4-Mean | mean_terminal_soc | -0.00090614 | [-0.00129526, -0.000517015] | 2.299e-05 | 8.867e-05 |
| good | C3 - C4-Mean | completion_rate | -1.40449e-05 | [-4.22693e-05, 1.41794e-05] | 0.3222 | 0.6037 |
| good | C3 - C4-Mean | mean_censored_waiting_delay_s | 0.0673364 | [0.0332139, 0.101459] | 0.0002381 | 0.0007871 |
| good | C3 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C3 - C4-Mean | pad_utilization | 0.000560017 | [0.000326571, 0.000793462] | 1.426e-05 | 5.635e-05 |
| good | C3 - C4-Mean | min_soc | 0.000328374 | [-0.000118854, 0.000775602] | 0.1465 | 0.3489 |
| good | C3 - C4-Mean | mean_terminal_soc | 8.29807e-05 | [-5.70371e-05, 0.000222999] | 0.2394 | 0.5037 |
| good | C4-Risk-0.05 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C4-Mean | mean_censored_waiting_delay_s | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C4-Mean | pad_utilization | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C4-Mean | mean_terminal_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.10 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.10 - C4-Mean | mean_censored_waiting_delay_s | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.10 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.10 - C4-Mean | pad_utilization | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.10 - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.10 - C4-Mean | mean_terminal_soc | 0 | [0, 0] | 1 | 1 |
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
| good | C5-MILP - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C5-MILP - C4-Mean | mean_censored_waiting_delay_s | 0.00128947 | [-0.0238213, 0.0264003] | 0.9182 | 1 |
| good | C5-MILP - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C5-MILP - C4-Mean | pad_utilization | -0.0753158 | [-0.0797896, -0.0708419] | 1.233e-35 | 1.051e-34 |
| good | C5-MILP - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| good | C5-MILP - C4-Mean | mean_terminal_soc | -0.00460061 | [-0.00486842, -0.00433279] | 4.764e-36 | 4.54e-35 |
| good | C4-Risk-0.05 - C5-MILP | completion_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C5-MILP | mean_censored_waiting_delay_s | -0.00128947 | [-0.0264003, 0.0238213] | 0.9182 | 1 |
| good | C4-Risk-0.05 - C5-MILP | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C5-MILP | pad_utilization | 0.0753158 | [0.0708419, 0.0797896] | 1.233e-35 | 1.051e-34 |
| good | C4-Risk-0.05 - C5-MILP | min_soc | 0 | [0, 0] | 1 | 1 |
| good | C4-Risk-0.05 - C5-MILP | mean_terminal_soc | 0.00460061 | [0.00433279, 0.00486842] | 4.764e-36 | 4.54e-35 |
| moderate | C1 - C4-Mean | completion_rate | -0.330354 | [-0.365473, -0.295236] | 3.74e-24 | 2.525e-23 |
| moderate | C1 - C4-Mean | mean_censored_waiting_delay_s | 14243.9 | [12952.6, 15535.2] | 3.409e-27 | 2.51e-26 |
| moderate | C1 - C4-Mean | urgent_on_time_rate | -0.492288 | [-0.512314, -0.472262] | 1.838e-43 | 5.954e-42 |
| moderate | C1 - C4-Mean | pad_utilization | -0.137465 | [-0.145009, -0.129922] | 2.93e-37 | 3.165e-36 |
| moderate | C1 - C4-Mean | min_soc | 0.0997546 | [0.0993356, 0.100174] | 1.421e-91 | 2.302e-89 |
| moderate | C1 - C4-Mean | mean_terminal_soc | 0.0512989 | [0.0317232, 0.0708746] | 3.086e-06 | 1.25e-05 |
| moderate | C2 - C4-Mean | completion_rate | -0.182651 | [-0.212267, -0.153035] | 1.021e-16 | 5.511e-16 |
| moderate | C2 - C4-Mean | mean_censored_waiting_delay_s | 7578.3 | [6716.68, 8439.92] | 6.665e-23 | 4.319e-22 |
| moderate | C2 - C4-Mean | urgent_on_time_rate | -0.344169 | [-0.362758, -0.325581] | 1.383e-37 | 1.6e-36 |
| moderate | C2 - C4-Mean | pad_utilization | 0.0376037 | [0.0360294, 0.0391781] | 7.315e-43 | 1.975e-41 |
| moderate | C2 - C4-Mean | min_soc | -0.000160377 | [-0.000642988, 0.000322234] | 0.5074 | 0.8562 |
| moderate | C2 - C4-Mean | mean_terminal_soc | -0.00730696 | [-0.0324654, 0.0178515] | 0.5621 | 0.9123 |
| moderate | C3 - C4-Mean | completion_rate | -0.20285 | [-0.232327, -0.173374] | 1.532e-18 | 8.56e-18 |
| moderate | C3 - C4-Mean | mean_censored_waiting_delay_s | 8022.54 | [7354.23, 8690.86] | 7.616e-29 | 6.169e-28 |
| moderate | C3 - C4-Mean | urgent_on_time_rate | -0.314548 | [-0.331135, -0.297961] | 4.447e-38 | 5.541e-37 |
| moderate | C3 - C4-Mean | pad_utilization | 0.0349933 | [0.033497, 0.0364896] | 2.015e-42 | 4.08e-41 |
| moderate | C3 - C4-Mean | min_soc | -0.000122587 | [-0.000580278, 0.000335104] | 0.5928 | 0.9509 |
| moderate | C3 - C4-Mean | mean_terminal_soc | -0.00444083 | [-0.0279326, 0.019051] | 0.7057 | 1 |
| moderate | C4-Risk-0.05 - C4-Mean | completion_rate | -0.0191637 | [-0.0396435, 0.00131601] | 0.066 | 0.1663 |
| moderate | C4-Risk-0.05 - C4-Mean | mean_censored_waiting_delay_s | 217.005 | [-15.5433, 449.554] | 0.06672 | 0.1663 |
| moderate | C4-Risk-0.05 - C4-Mean | urgent_on_time_rate | -0.00215177 | [-0.00363393, -0.000669617] | 0.005313 | 0.01565 |
| moderate | C4-Risk-0.05 - C4-Mean | pad_utilization | 0.000701289 | [0.000535945, 0.000866634] | 3.06e-11 | 1.416e-10 |
| moderate | C4-Risk-0.05 - C4-Mean | min_soc | 0.000327721 | [-0.000135993, 0.000791434] | 0.1619 | 0.3746 |
| moderate | C4-Risk-0.05 - C4-Mean | mean_terminal_soc | -0.00946553 | [-0.0330742, 0.0141431] | 0.4243 | 0.7236 |
| moderate | C4-Risk-0.10 - C4-Mean | completion_rate | -0.0191637 | [-0.0396435, 0.00131601] | 0.066 | 0.1663 |
| moderate | C4-Risk-0.10 - C4-Mean | mean_censored_waiting_delay_s | 217.005 | [-15.5433, 449.554] | 0.06672 | 0.1663 |
| moderate | C4-Risk-0.10 - C4-Mean | urgent_on_time_rate | -0.00215177 | [-0.00363393, -0.000669617] | 0.005313 | 0.01565 |
| moderate | C4-Risk-0.10 - C4-Mean | pad_utilization | 0.000701289 | [0.000535945, 0.000866634] | 3.06e-11 | 1.416e-10 |
| moderate | C4-Risk-0.10 - C4-Mean | min_soc | 0.000327721 | [-0.000135993, 0.000791434] | 0.1619 | 0.3746 |
| moderate | C4-Risk-0.10 - C4-Mean | mean_terminal_soc | -0.00946553 | [-0.0330742, 0.0141431] | 0.4243 | 0.7236 |
| moderate | C4-Risk-0.20 - C4-Mean | completion_rate | -0.00848516 | [-0.0254254, 0.0084551] | 0.3191 | 0.6037 |
| moderate | C4-Risk-0.20 - C4-Mean | mean_censored_waiting_delay_s | 58.58 | [-129.727, 246.887] | 0.5348 | 0.8931 |
| moderate | C4-Risk-0.20 - C4-Mean | urgent_on_time_rate | -0.00116318 | [-0.00237033, 4.39673e-05] | 0.0586 | 0.1582 |
| moderate | C4-Risk-0.20 - C4-Mean | pad_utilization | 0.00031179 | [0.000203335, 0.000420246] | 5.15e-07 | 2.196e-06 |
| moderate | C4-Risk-0.20 - C4-Mean | min_soc | 0.000242216 | [-0.000288556, 0.000772989] | 0.3636 | 0.6403 |
| moderate | C4-Risk-0.20 - C4-Mean | mean_terminal_soc | -0.0149343 | [-0.0386631, 0.00879448] | 0.2119 | 0.4578 |
| moderate | C4-Risk-0.50 - C4-Mean | completion_rate | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | mean_censored_waiting_delay_s | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | urgent_on_time_rate | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | pad_utilization | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | min_soc | 0 | [0, 0] | 1 | 1 |
| moderate | C4-Risk-0.50 - C4-Mean | mean_terminal_soc | 0 | [0, 0] | 1 | 1 |
| moderate | C5-MILP - C4-Mean | completion_rate | 0.000330646 | [-0.0204949, 0.0211561] | 0.9747 | 1 |
| moderate | C5-MILP - C4-Mean | mean_censored_waiting_delay_s | 18.6544 | [-210.971, 248.28] | 0.871 | 1 |
| moderate | C5-MILP - C4-Mean | urgent_on_time_rate | 0.000513717 | [-0.000733809, 0.00176124] | 0.412 | 0.7176 |
| moderate | C5-MILP - C4-Mean | pad_utilization | -0.000289279 | [-0.000388721, -0.000189837] | 4.04e-07 | 1.769e-06 |
| moderate | C5-MILP - C4-Mean | min_soc | -0.000232915 | [-0.000702926, 0.000237096] | 0.3242 | 0.6037 |
| moderate | C5-MILP - C4-Mean | mean_terminal_soc | -0.0102662 | [-0.031574, 0.0110416] | 0.3377 | 0.6217 |
| moderate | C4-Risk-0.05 - C5-MILP | completion_rate | -0.0194944 | [-0.0370044, -0.00198436] | 0.02985 | 0.08337 |
| moderate | C4-Risk-0.05 - C5-MILP | mean_censored_waiting_delay_s | 198.351 | [3.38884, 393.313] | 0.0463 | 0.1271 |
| moderate | C4-Risk-0.05 - C5-MILP | urgent_on_time_rate | -0.00266549 | [-0.00421707, -0.00111392] | 0.001155 | 0.003741 |
| moderate | C4-Risk-0.05 - C5-MILP | pad_utilization | 0.000990568 | [0.000797335, 0.0011838] | 7.437e-14 | 3.765e-13 |
| moderate | C4-Risk-0.05 - C5-MILP | min_soc | 0.000560635 | [0.000174486, 0.000946785] | 0.005311 | 0.01565 |
| moderate | C4-Risk-0.05 - C5-MILP | mean_terminal_soc | 0.000800679 | [-0.0194516, 0.021053] | 0.937 | 1 |
| severe | C1 - C4-Mean | completion_rate | -0.123647 | [-0.150706, -0.0965892] | 3.151e-12 | 1.547e-11 |
| severe | C1 - C4-Mean | mean_censored_waiting_delay_s | 6662.2 | [5777.76, 7546.65] | 4.171e-20 | 2.503e-19 |
| severe | C1 - C4-Mean | urgent_on_time_rate | -0.1533 | [-0.159825, -0.146775] | 1.617e-42 | 3.742e-41 |
| severe | C1 - C4-Mean | pad_utilization | -0.155257 | [-0.162864, -0.14765] | 1.353e-39 | 1.827e-38 |
| severe | C1 - C4-Mean | min_soc | 0.0997656 | [0.0992935, 0.100238] | 4.885e-89 | 3.957e-87 |
| severe | C1 - C4-Mean | mean_terminal_soc | 0.0756969 | [0.0660638, 0.0853299] | 7.421e-21 | 4.624e-20 |
| severe | C2 - C4-Mean | completion_rate | -0.0294875 | [-0.060619, 0.00164408] | 0.06286 | 0.1663 |
| severe | C2 - C4-Mean | mean_censored_waiting_delay_s | 1569.72 | [868.388, 2271.06] | 4.223e-05 | 0.0001591 |
| severe | C2 - C4-Mean | urgent_on_time_rate | -0.0561114 | [-0.0609587, -0.0512642] | 3.925e-28 | 3.028e-27 |
| severe | C2 - C4-Mean | pad_utilization | 0.0187853 | [0.0179794, 0.0195911] | 2.353e-42 | 4.235e-41 |
| severe | C2 - C4-Mean | min_soc | -0.000627411 | [-0.00110166, -0.000153162] | 0.01057 | 0.03004 |
| severe | C2 - C4-Mean | mean_terminal_soc | -0.00337569 | [-0.0144772, 0.00772584] | 0.544 | 0.8992 |
| severe | C3 - C4-Mean | completion_rate | -0.0214621 | [-0.0483762, 0.00545189] | 0.1155 | 0.2792 |
| severe | C3 - C4-Mean | mean_censored_waiting_delay_s | 1273.8 | [664.197, 1883.4] | 0.0001126 | 0.0004054 |
| severe | C3 - C4-Mean | urgent_on_time_rate | -0.0345103 | [-0.038156, -0.0308646] | 2.853e-24 | 2.009e-23 |
| severe | C3 - C4-Mean | pad_utilization | 0.0165113 | [0.0157801, 0.0172425] | 1.081e-41 | 1.593e-40 |
| severe | C3 - C4-Mean | min_soc | -0.000292002 | [-0.000722096, 0.000138091] | 0.1787 | 0.4021 |
| severe | C3 - C4-Mean | mean_terminal_soc | -0.0171939 | [-0.0292808, -0.00510699] | 0.006231 | 0.01803 |
| severe | C4-Risk-0.05 - C4-Mean | completion_rate | -0.00601433 | [-0.0300768, 0.0180482] | 0.6177 | 0.9622 |
| severe | C4-Risk-0.05 - C4-Mean | mean_censored_waiting_delay_s | 63.7509 | [-421.055, 548.556] | 0.7927 | 1 |
| severe | C4-Risk-0.05 - C4-Mean | urgent_on_time_rate | 0.000489468 | [-0.000364034, 0.00134297] | 0.2547 | 0.5158 |
| severe | C4-Risk-0.05 - C4-Mean | pad_utilization | 0.000139986 | [7.0008e-05, 0.000209964] | 0.0002003 | 0.000676 |
| severe | C4-Risk-0.05 - C4-Mean | min_soc | -0.00019906 | [-0.000632818, 0.000234698] | 0.3609 | 0.6403 |
| severe | C4-Risk-0.05 - C4-Mean | mean_terminal_soc | -0.00558013 | [-0.0163404, 0.00518018] | 0.3025 | 0.5833 |
| severe | C4-Risk-0.10 - C4-Mean | completion_rate | -0.00601433 | [-0.0300768, 0.0180482] | 0.6177 | 0.9622 |
| severe | C4-Risk-0.10 - C4-Mean | mean_censored_waiting_delay_s | 63.7509 | [-421.055, 548.556] | 0.7927 | 1 |
| severe | C4-Risk-0.10 - C4-Mean | urgent_on_time_rate | 0.000489468 | [-0.000364034, 0.00134297] | 0.2547 | 0.5158 |
| severe | C4-Risk-0.10 - C4-Mean | pad_utilization | 0.000139986 | [7.0008e-05, 0.000209964] | 0.0002003 | 0.000676 |
| severe | C4-Risk-0.10 - C4-Mean | min_soc | -0.00019906 | [-0.000632818, 0.000234698] | 0.3609 | 0.6403 |
| severe | C4-Risk-0.10 - C4-Mean | mean_terminal_soc | -0.00558013 | [-0.0163404, 0.00518018] | 0.3025 | 0.5833 |
| severe | C4-Risk-0.20 - C4-Mean | completion_rate | -0.00601433 | [-0.0300768, 0.0180482] | 0.6177 | 0.9622 |
| severe | C4-Risk-0.20 - C4-Mean | mean_censored_waiting_delay_s | 63.7509 | [-421.055, 548.556] | 0.7927 | 1 |
| severe | C4-Risk-0.20 - C4-Mean | urgent_on_time_rate | 0.000489468 | [-0.000364034, 0.00134297] | 0.2547 | 0.5158 |
| severe | C4-Risk-0.20 - C4-Mean | pad_utilization | 0.000139986 | [7.0008e-05, 0.000209964] | 0.0002003 | 0.000676 |
| severe | C4-Risk-0.20 - C4-Mean | min_soc | -0.00019906 | [-0.000632818, 0.000234698] | 0.3609 | 0.6403 |
| severe | C4-Risk-0.20 - C4-Mean | mean_terminal_soc | -0.00558013 | [-0.0163404, 0.00518018] | 0.3025 | 0.5833 |
| severe | C4-Risk-0.50 - C4-Mean | completion_rate | 0.000194489 | [-0.0128317, 0.0132207] | 0.9762 | 1 |
| severe | C4-Risk-0.50 - C4-Mean | mean_censored_waiting_delay_s | -75.2557 | [-335.028, 184.516] | 0.5631 | 0.9123 |
| severe | C4-Risk-0.50 - C4-Mean | urgent_on_time_rate | 0.000129505 | [-0.000463968, 0.000722978] | 0.6629 | 1 |
| severe | C4-Risk-0.50 - C4-Mean | pad_utilization | 1.61958e-05 | [-1.09709e-05, 4.33624e-05] | 0.2367 | 0.5037 |
| severe | C4-Risk-0.50 - C4-Mean | min_soc | -1.64051e-05 | [-0.000346951, 0.000314141] | 0.921 | 1 |
| severe | C4-Risk-0.50 - C4-Mean | mean_terminal_soc | -0.00320662 | [-0.00817064, 0.0017574] | 0.2003 | 0.4445 |
| severe | C5-MILP - C4-Mean | completion_rate | 5.32539e-05 | [-0.0257183, 0.0258248] | 0.9967 | 1 |
| severe | C5-MILP - C4-Mean | mean_censored_waiting_delay_s | 22.7945 | [-439.474, 485.063] | 0.9215 | 1 |
| severe | C5-MILP - C4-Mean | urgent_on_time_rate | -7.96404e-07 | [-0.000646063, 0.000644471] | 0.998 | 1 |
| severe | C5-MILP - C4-Mean | pad_utilization | -0.000343602 | [-0.000404169, -0.000283035] | 2.176e-15 | 1.137e-14 |
| severe | C5-MILP - C4-Mean | min_soc | -0.000260695 | [-0.000673487, 0.000152097] | 0.2104 | 0.4578 |
| severe | C5-MILP - C4-Mean | mean_terminal_soc | -0.00798561 | [-0.019665, 0.0036938] | 0.1757 | 0.4009 |
| severe | C4-Risk-0.05 - C5-MILP | completion_rate | -0.00606758 | [-0.0337026, 0.0215675] | 0.661 | 1 |
| severe | C4-Risk-0.05 - C5-MILP | mean_censored_waiting_delay_s | 40.9564 | [-487.663, 569.576] | 0.8769 | 1 |
| severe | C4-Risk-0.05 - C5-MILP | urgent_on_time_rate | 0.000490265 | [-0.000416392, 0.00139692] | 0.2825 | 0.565 |
| severe | C4-Risk-0.05 - C5-MILP | pad_utilization | 0.000483588 | [0.0004154, 0.000551776] | 4.678e-19 | 2.707e-18 |
| severe | C4-Risk-0.05 - C5-MILP | min_soc | 6.16347e-05 | [-0.00031506, 0.00043833] | 0.7437 | 1 |
| severe | C4-Risk-0.05 - C5-MILP | mean_terminal_soc | 0.00240548 | [-0.0110116, 0.0158226] | 0.7202 | 1 |
