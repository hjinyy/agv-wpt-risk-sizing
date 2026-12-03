# Option 2-A profile — 3 kW pallet-truck AGF

This preset is separate from `configs/base.yaml`; it is selected with `--profile agf_2a` and its final outputs are isolated under `results/final_50seed_agf_2a/`.

## Frozen parameters

- Fleet: 6 vehicles; battery 5.0 kWh; SOC critical/max = 0.20/0.90. Existing SOC minimum 0.15 and initial range 0.50–0.80 are retained.
- Horizontal task: empty outbound leg at 2.5 m/s, loaded return at 1.5 m/s. For one-way pick distance `d`, travel time is `d/2.5 + d/1.5`; task service time adds 45 s picking and 45 s staging.
- Traction draw: 1.5 kW nominal while travelling; auxiliary/handling draw remains 0.05 kW across task service. Task energy is `1.5 × travel_time/3600 + 0.05 × service_time/3600` kWh. At the 60 m mean distance, this is 154 s and 0.0288056 kWh/task. The 1.5 kW anchor matches the lower-bound drive-motor rating for the 1.4–1.6 t Linde L14/L16 AS pedestrian pallet stacker; the data sheet also reports 1.47 kWh/h in its VDI cycle. These are benchmark anchors, not a direct measurement of an AGF's horizontal-cycle average.
- Workload: homogeneous Poisson arrivals at 60 tasks/hour; 20% urgent; one-way horizontal pick distances {40, 50, 60, 70, 80} m.
- WPT: rated input power 3.0 kW; pads baseline 1 (Exp3A: 1–4); SOC-/charging-policy settings otherwise preserved. Exp3A power sweep is 1–5 kW.
- Efficiency: aligned `eta(0 mm)=0.912`, anchored to the typical 91% whole-system efficiency stated for Wiferion etaLINK 3000. The input offset curve uses the prior empirical table's relative shape, linearly interpolated to the eight AGF states and scaled so the 0 mm point is 91.2%. It is not a manufacturer-published offset-efficiency curve.
- Offset states: [0, 15, 30, 50, 100, 150, 200, 250] mm. Good nominal offsets (≤30 mm) use weights [0.55, 0.35, 0.10] at 0/15/30 mm. Moderate weights [0.20, 0.35, 0.30, 0.15] map to 50/100/150/200 mm. Severe weights [0.10, 0.35, 0.30, 0.25] map to 100/150/200/250 mm. These moderate/severe distributions are explicit profile assumptions, not vendor occurrence data.
- `variable_noisy`: predicted index is perturbed by -1/0/+1 state with probabilities 0.20/0.60/0.20; edge states are clipped. Thus nominal Good offsets are ≤30 mm, while noisy realized offsets may cross that boundary.
- Simulation horizon 86,400 s; 50-seed CRN block 10007–10056. This block was used in preceding domain runs and calibration smokes, and is intentionally reused for paired reanalysis; it is not described as unseen. The lambda-90 and lambda-40 smoke attempts and the 50/55/60 lambda sweep remain preserved separately.
- Opportunity charge duration is explicitly configured as 60–300 s. C4-Risk epsilon values are configured as 0.05, 0.10, 0.20, and 0.50; primary is 0.05.

## Run and output isolation

```bash
pytest -q
python scripts/run_agf_2a_lambda_sweep.py
python scripts/run_final_50seed.py --profile agf_2a --preflight-only
python scripts/run_final_50seed.py --profile agf_2a --workers 2
python scripts/generate_agf_2a_figures.py
```

The current operating point is `lambda=60` tasks/hour. The `smoke_sweep_lambda/` calibration evidence (50/55/60 tasks/hour; seeds 10007–10009) is preserved with the earlier lambda-90 and lambda-40 attempts. The user selected lambda 60 for the full run after reviewing its non-ceiling hierarchy; this explicit selection supersedes the former strict 1-pad/2-pad smoke thresholds and is recorded in the final manifest. The final runner validates the complete calibration-sweep artifacts and selected lambda before starting.

The profile-aware pilot entrypoints also accept `--profile agf_2a` and route outputs inside `results/final_50seed_agf_2a/pilots/`; outputs outside that root are rejected.

Rendered images are confined to `results/final_50seed_agf_2a/figures/` (PNG/PDF only). Plot data and the figure-order note are stored separately in `figure_data/`.

## Source anchors

- Linde L14–L16 AS/AP technical data (Series 1173): https://www.linde-mh.com/media/Datasheets/EN_ds_l14_l16_as_ap_1173_en_a_0221_view.pdf
- Wiferion etaLINK FAQ: https://www.wiferion.com/en/faq/faq-etalink/
