import numpy as np
import pandas as pd

from src.analysis.supplementary_figures import (
    FIGURE_ORDER_MAPPING,
    FIGURE_STORY_ORDER,
    rho_fit_diagnostics,
    summarize_energy,
)


def test_requested_figure_story_order_and_duplicate_mapping_are_explicit():
    assert FIGURE_STORY_ORDER == (
        "fig1_variability_effect", "fig2_variability_decomposition", "fig3_policy_tradeoff",
        "fig4_policy_service_pareto", "fig5_sizing_heatmap", "fig6_rho_explanatory_power",
        "fig7_energy_sustainability", "fig8_sw_vs_hw", "fig9_swhw_paired_ci_forest",
    )
    assert FIGURE_ORDER_MAPPING["Fig. 7"] == ("Fig. 4", "Fig. 9")


def test_rho_fit_diagnostics_are_finite_and_rank_direction_is_reported():
    x = np.arange(1.0, 13.0)
    y = 1.0 / (0.5 + x)
    result = rho_fit_diagnostics(x, y)
    assert result["spearman_rho"] < -0.99
    assert np.isfinite(result["isotonic_r2_in_sample"])
    assert np.isfinite(result["isotonic_loocv_rmse"])
    assert result["isotonic_levels"] > 1


def test_energy_summary_uses_seed_level_loss_per_completed_task():
    rows = []
    for regime in ("good", "moderate", "severe"):
        for pads in (1, 2, 3, 4):
            for power in (1, 2, 3, 4, 5):
                for seed in range(1, 51):  # test-only seeds; never the reserved final block
                    tasks = seed + 10
                    ratio = (pads + power) * 0.001 * seed
                    rows.append({
                        "alignment_regime": regime,
                        "num_pads": pads,
                        "nominal_power_kw": float(power),
                        "seed": seed,
                        "wpt_loss_kwh": ratio * tasks,
                        "completed_tasks": tasks,
                        "mean_terminal_soc": 0.2 + seed / 100.0,
                    })
    result = summarize_energy(pd.DataFrame(rows))
    assert len(result) == 60
    assert result.n.eq(50).all()
    row = result[(result.alignment_regime == "good") & (result.num_pads == 1) & (result.nominal_power_kw == 1.0)].iloc[0]
    expected = np.mean([(1 + 1) * 0.001 * s for s in range(1, 51)])
    assert np.isclose(row.wpt_loss_per_completed_task_kwh_mean, expected)
    assert np.isclose(row.mean_terminal_soc_mean, np.mean([0.2 + s / 100.0 for s in range(1, 51)]))
    assert row.wpt_loss_per_completed_task_kwh_ci_low < row.wpt_loss_per_completed_task_kwh_mean
    assert row.wpt_loss_per_completed_task_kwh_ci_high > row.wpt_loss_per_completed_task_kwh_mean
    assert not np.isclose(row.pooled_wpt_loss_per_completed_task_kwh, expected)
