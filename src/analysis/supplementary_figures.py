from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, t

from .stats import benjamini_hochberg, paired_comparison

SEEDS = tuple(range(10007, 10057))
REGIMES = ("good", "moderate", "severe")
POLICIES = ("C1", "C2", "C3")
MODES = ("aligned_constant", "mean_matched_constant", "variable_perfect", "variable_noisy")
MODE_LABELS = ("Aligned\nconstant", "Mean-matched\nconstant", "Variable\nperfect", "Variable\nnoisy")
SIZING_KEYS = ("alignment_regime", "num_pads", "nominal_power_kw")
FIGURE_NAMES = (
    "fig6_rho_explanatory_power", "fig2_variability_decomposition",
    "fig4_policy_service_pareto", "fig7_energy_sustainability",
)
FIGURE_9_NAME = "fig9_swhw_paired_ci_forest"
FIGURE_STORY_ORDER = (
    "fig1_variability_effect", "fig2_variability_decomposition", "fig3_policy_tradeoff",
    "fig4_policy_service_pareto", "fig5_sizing_heatmap", "fig6_rho_explanatory_power",
    "fig7_energy_sustainability", "fig8_sw_vs_hw", FIGURE_9_NAME,
)
FIGURE_ORDER_MAPPING = {
    "Fig. 6": "Fig. 2", "Fig. 2": "Fig. 3", "Fig. 7": ("Fig. 4", "Fig. 9"),
    "Fig. 3": "Fig. 5", "Fig. 5": "Fig. 6", "Fig. 8": "Fig. 7", "Fig. 4": "Fig. 8",
}
REGIME_COLORS = {"good": "#009E73", "moderate": "#E69F00", "severe": "#D55E00"}
POLICY_COLORS = {
    "C1": "#4C78A8", "C2": "#F2A541", "C3": "#D9534F",
    "C4-Mean": "#59A14F", "C4-Risk-0.05": "#76B7B2",
    "C4-Risk-0.10": "#FF9DA7", "C4-Risk-0.20": "#9C755F",
    "C4-Risk-0.50": "#BAB0AC", "C5-MILP": "#B07AA1",
}
PAD_MARKERS = {1: "o", 2: "s", 3: "^", 4: "D"}
PAD_COLORS = {1: "#0072B2", 2: "#E69F00", 3: "#009E73", 4: "#CC79A7"}
CASE_ORDER = ("H1a_SW_C4Risk", "H1b_SW_C5MILP", "H2_HW_2Pads", "H3_HW_GoodAlign", "H4_HW_5kW", "H5_Combined")
CASE_LABELS = {
    "H1a_SW_C4Risk": "H1a · SW C4-Risk",
    "H1b_SW_C5MILP": "H1b · SW C5-MILP",
    "H2_HW_2Pads": "H2 · HW 2 pads",
    "H3_HW_GoodAlign": "H3 · HW good alignment",
    "H4_HW_5kW": "H4 · HW 5 kW",
    "H5_Combined": "H5 · Combined",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _mean_ci(values, confidence: float = 0.95) -> tuple[float, float, float, float]:
    x = np.asarray(values, dtype=float)
    if x.size < 2 or not np.isfinite(x).all():
        raise ValueError("confidence intervals require at least two finite observations")
    mean = float(x.mean())
    sd = float(x.std(ddof=1))
    half = float(t.ppf((1.0 + confidence) / 2.0, x.size - 1) * sd / np.sqrt(x.size))
    return mean, sd, mean - half, mean + half


def _isotonic_nonincreasing(x, y) -> tuple[np.ndarray, np.ndarray]:
    """Pool-adjacent-violators fit with tied x-values weighted by cell count."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    unique_x, inverse = np.unique(x, return_inverse=True)
    weights = np.bincount(inverse).astype(float)
    means = np.bincount(inverse, weights=y) / weights
    blocks: list[list[float | int]] = []
    for i, (mean, weight) in enumerate(zip(means, weights)):
        blocks.append([i, i, float(mean), float(weight)])
        while len(blocks) > 1 and blocks[-2][2] < blocks[-1][2]:
            right = blocks.pop()
            left = blocks.pop()
            total_weight = float(left[3]) + float(right[3])
            pooled_mean = (float(left[2]) * float(left[3]) + float(right[2]) * float(right[3])) / total_weight
            blocks.append([int(left[0]), int(right[1]), pooled_mean, total_weight])
    fitted = np.empty_like(unique_x)
    for start, stop, mean, _ in blocks:
        fitted[int(start):int(stop) + 1] = float(mean)
    return unique_x, fitted


def rho_fit_diagnostics(x, y) -> dict[str, float]:
    """Pooled rank and monotone-fit diagnostics; descriptive, not causal."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.size != y.size or x.size < 5 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("rho diagnostics require paired finite vectors of length >= 5")
    fit_x, fit_y = _isotonic_nonincreasing(x, y)
    fitted = np.interp(x, fit_x, fit_y)
    denom = float(np.sum((y - y.mean()) ** 2))
    r2 = float(1.0 - np.sum((y - fitted) ** 2) / denom) if denom > 0 else float("nan")
    loo = np.empty_like(y)
    for i in range(len(x)):
        mask = np.arange(len(x)) != i
        train_x, train_y = _isotonic_nonincreasing(x[mask], y[mask])
        loo[i] = np.interp(x[i], train_x, train_y, left=train_y[0], right=train_y[-1])
    rho_s = float(spearmanr(x, y).statistic)
    return {
        "spearman_rho": rho_s,
        "isotonic_r2_in_sample": r2,
        "isotonic_loocv_rmse": float(np.sqrt(np.mean((loo - y) ** 2))),
        "isotonic_levels": float(np.unique(fit_y).size),
    }


def summarize_energy(raw: pd.DataFrame) -> pd.DataFrame:
    """Summarize per-seed WPT loss/task and terminal SOC with t-based 95% CIs."""
    required = {*SIZING_KEYS, "seed", "wpt_loss_kwh", "completed_tasks", "mean_terminal_soc"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"sizing raw data missing columns: {sorted(missing)}")
    d = raw.copy()
    if (d.completed_tasks <= 0).any():
        raise ValueError("cannot calculate per-completed-task energy with zero completed tasks")
    d["wpt_loss_per_completed_task_kwh"] = d.wpt_loss_kwh / d.completed_tasks
    rows = []
    for key, g in d.groupby(list(SIZING_KEYS), sort=True):
        if len(g) != 50 or g.seed.nunique() != 50:
            raise ValueError(f"expected 50 distinct seed rows for sizing cell {key}")
        loss = _mean_ci(g.wpt_loss_per_completed_task_kwh)
        soc = _mean_ci(g.mean_terminal_soc)
        rows.append({
            **dict(zip(SIZING_KEYS, key)), "n": len(g),
            "wpt_loss_per_completed_task_kwh_mean": loss[0],
            "wpt_loss_per_completed_task_kwh_sd": loss[1],
            "wpt_loss_per_completed_task_kwh_ci_low": loss[2],
            "wpt_loss_per_completed_task_kwh_ci_high": loss[3],
            "mean_terminal_soc_mean": soc[0], "mean_terminal_soc_sd": soc[1],
            "mean_terminal_soc_ci_low": soc[2], "mean_terminal_soc_ci_high": soc[3],
            "total_wpt_loss_kwh": float(g.wpt_loss_kwh.sum()),
            "total_completed_tasks": int(g.completed_tasks.sum()),
            "pooled_wpt_loss_per_completed_task_kwh": float(g.wpt_loss_kwh.sum() / g.completed_tasks.sum()),
        })
    result = pd.DataFrame(rows)
    if len(result) != 60:
        raise ValueError(f"expected 60 sizing cells; found {len(result)}")
    return result


def validate_final_inputs(input_root: str | Path) -> dict[str, pd.DataFrame]:
    root = Path(input_root)
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"final manifest missing: {manifest_path}")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("status") != "COMPLETED" or manifest.get("seeds") != list(SEEDS):
        raise ValueError("input is not the completed canonical 50-seed final result")
    specs = {
        "exp1": ("exp1/raw.csv", 1800),
        "exp2": ("exp2/raw.csv", 1350),
        "sizing": ("exp3/sizing_raw.csv", 3000),
        "swhw": ("exp3/swhw_raw.csv", 350),
    }
    frames = {}
    for name, (relative, expected_rows) in specs.items():
        path = root / relative
        if not path.is_file():
            raise FileNotFoundError(f"required final raw data missing: {path}")
        df = pd.read_csv(path)
        if len(df) != expected_rows or set(df.seed.astype(int)) != set(SEEDS):
            raise ValueError(f"unexpected row/seed coverage in {relative}: {len(df)} rows")
        if not df.energy_balance_error_kwh.abs().lt(1e-6).all():
            raise ValueError(f"energy conservation check failed in {relative}")
        if not df.pad_utilization.between(0.0, 1.0).all():
            raise ValueError(f"pad-utilization bounds failed in {relative}")
        frames[name] = df
    if len(pd.read_csv(root / "exp3/sizing_summary.csv")) != 60:
        raise ValueError("expected the 60-cell final sizing summary")
    if len(pd.read_csv(root / "exp3/swhw_paired_stats.csv")) != 36:
        raise ValueError("unexpected final SW/HW paired-stat coverage")
    if len(pd.read_csv(root / "exp2/paired_stats.csv")) != 162:
        raise ValueError("unexpected final Exp2 paired-stat coverage")
    return frames


def _make_fig5(root: Path, sizing_raw: pd.DataFrame, out: Path, data_out: Path) -> list[Path]:
    summary = pd.read_csv(root / "exp3/sizing_summary.csv")
    keys = list(SIZING_KEYS)
    raw_cells = sizing_raw.groupby(keys).completion_rate.agg(["mean", "std", "count"]).reset_index()
    if len(raw_cells) != 60 or not raw_cells["count"].eq(50).all():
        raise ValueError("Fig. 5 requires 60 configurations with 50 replications each")
    data = summary.merge(raw_cells, on=keys, validate="one_to_one", suffixes=("_summary", "_raw"))
    if not np.allclose(data.completion_rate_mean, data["mean"], atol=1e-9):
        raise ValueError("sizing completion means do not reproduce from raw rows")
    if not np.allclose(data.completion_rate_sd, data["std"], atol=1e-9):
        raise ValueError("sizing completion SDs do not reproduce from raw rows")
    crit = float(t.ppf(.975, 49))
    half = data["std"].to_numpy() / np.sqrt(50) * crit
    data["completion_rate_ci_low"] = np.maximum(0.0, data["mean"].to_numpy() - half)
    data["completion_rate_ci_high"] = np.minimum(1.0, data["mean"].to_numpy() + half)
    diagnostics = []
    curves = []
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.8), sharey=True)
    pad_handles = [Line2D([0], [0], marker=PAD_MARKERS[p], color="#444444", linestyle="None", label=f"{p} pad(s)") for p in sorted(PAD_MARKERS)]
    regime_handles = [Line2D([0], [0], marker="o", color=REGIME_COLORS[r], linestyle="None", label=r.title()) for r in REGIMES]
    for ax, predictor, title in zip(axes, ("rho_mean", "rho_eff"), (r"Mean-power ratio $\rho_{mean}$", r"Effective harmonic-power ratio $\rho_{eff}$")):
        x = data[predictor].to_numpy(dtype=float)
        y = data.completion_rate_mean.to_numpy(dtype=float)
        diag = rho_fit_diagnostics(x, y)
        diagnostics.append({"rho_basis": predictor, **diag, "n_sizing_cells": len(data)})
        for _, row in data.iterrows():
            ax.errorbar(row[predictor], row.completion_rate_mean * 100,
                        yerr=[[max(0, row.completion_rate_mean-row.completion_rate_ci_low)*100],
                              [max(0, row.completion_rate_ci_high-row.completion_rate_mean)*100]],
                        fmt=PAD_MARKERS[int(row.num_pads)], color=REGIME_COLORS[row.alignment_regime],
                        markersize=6, capsize=2, elinewidth=.8, alpha=.82)
        fit_x, fit_y = _isotonic_nonincreasing(x, y)
        ax.plot(fit_x, fit_y * 100, color="#222222", linewidth=1.8, drawstyle="steps-post", label="Monotone isotonic descriptive fit")
        for cx, cy in zip(fit_x, fit_y):
            curves.append({"rho_basis": predictor, "rho": float(cx), "completion_rate_fit": float(cy)})
        ax.axvline(1.0, color="#777777", linestyle="--", linewidth=1, alpha=.7)
        ax.set_title(f"{title}\nSpearman r={diag['spearman_rho']:.3f}; isotonic LOOCV RMSE={diag['isotonic_loocv_rmse']:.3f}")
        ax.set_xlabel(predictor.replace("_", " "))
        ax.grid(alpha=.22)
        ax.set_ylim(0, 103)
    axes[0].set_ylabel("Mean task completion rate (%)")
    axes[0].text(.98, .97, "Dashed line: $\\rho=1$", transform=axes[0].transAxes, ha="right", va="top", fontsize=8)
    fig.suptitle(r"Sizing adequacy: $\rho_{mean}$ versus $\rho_{eff}$ across 60 configurations", y=.99, fontweight="bold")
    fig.legend(handles=regime_handles, loc="upper center", bbox_to_anchor=(.35, .92), ncol=3, frameon=False)
    fig.legend(handles=pad_handles, loc="upper center", bbox_to_anchor=(.78, .92), ncol=4, frameon=False)
    fig.subplots_adjust(left=.08, right=.98, top=.79, bottom=.13, wspace=.13)
    _save(fig, out, FIGURE_NAMES[0])
    data.to_csv(data_out / "fig6_rho_cell_data.csv", index=False)
    pd.DataFrame(curves).to_csv(data_out / "fig6_isotonic_fit_data.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(data_out / "fig6_fit_diagnostics.csv", index=False)
    obsolete_fit = data_out / "fig5_quadratic_fit_data.csv"
    if obsolete_fit.exists():
        obsolete_fit.unlink()
    return [out / f"{FIGURE_NAMES[0]}.{ext}" for ext in ("png", "pdf")] + [data_out / "fig6_rho_cell_data.csv", data_out / "fig6_isotonic_fit_data.csv", data_out / "fig6_fit_diagnostics.csv"]


def _make_fig6(exp1: pd.DataFrame, out: Path, data_out: Path) -> list[Path]:
    mode_index = {m: i for i, m in enumerate(MODES)}
    rows = []
    for (regime, policy, mode), g in exp1.groupby(["regime", "policy", "wpt_mode"], sort=True):
        if set(g.seed.astype(int)) != set(SEEDS) or len(g) != 50:
            raise ValueError(f"incomplete Exp1 cell: {regime}/{policy}/{mode}")
        mean, sd, lo, hi = _mean_ci(g.completion_rate)
        rows.append({"regime": regime, "policy": policy, "wpt_mode": mode, "mode_order": mode_index[mode], "n": 50,
                     "completion_rate_mean": mean, "completion_rate_sd": sd, "completion_rate_ci_low": lo, "completion_rate_ci_high": hi})
    summary = pd.DataFrame(rows)
    stage_pairs = (
        ("mean_power_adequacy", "aligned_constant", "mean_matched_constant"),
        ("variability_with_perfect_information", "mean_matched_constant", "variable_perfect"),
        ("noisy_vs_perfect_information", "variable_perfect", "variable_noisy"),
    )
    effects = []
    for regime in REGIMES:
        for policy in POLICIES:
            g = exp1[(exp1.regime == regime) & (exp1.policy == policy)]
            for stage, before, after in stage_pairs:
                a = g[g.wpt_mode == after].sort_values("seed")
                b = g[g.wpt_mode == before].sort_values("seed")
                z = paired_comparison(a.completion_rate.to_numpy(), b.completion_rate.to_numpy())
                effects.append({"regime": regime, "policy": policy, "stage": stage, "before_mode": before,
                                "after_mode": after, "contrast": f"{after} - {before}", **z})
    effects_df = pd.DataFrame(effects)
    effects_df["p_value_bh"] = benjamini_hochberg(effects_df.p_value.to_list())
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.5), sharey=True)
    x = np.arange(len(MODES))
    for ax, regime in zip(axes, REGIMES):
        for policy in POLICIES:
            g = summary[(summary.regime == regime) & (summary.policy == policy)].set_index("wpt_mode").reindex(MODES)
            mean = g.completion_rate_mean.to_numpy() * 100
            low = (g.completion_rate_mean - g.completion_rate_ci_low).to_numpy() * 100
            high = (g.completion_rate_ci_high - g.completion_rate_mean).to_numpy() * 100
            ax.errorbar(x, mean, yerr=np.vstack((low, high)), marker="o", linewidth=1.8, capsize=3,
                        color=POLICY_COLORS[policy], label=policy)
        for pos in (.5, 1.5, 2.5):
            ax.axvline(pos, color="#999999", linestyle=":", linewidth=.9)
        ax.set_title(regime.title())
        ax.set_xticks(x, MODE_LABELS, fontsize=8)
        ax.grid(axis="y", alpha=.22)
        ax.set_ylim(0, 100)
    axes[0].set_ylabel("Task completion rate (%) · 95% t-CI")
    fig.suptitle("Four-condition view of WPT variability and information effects", y=.99, fontweight="bold")
    handles, labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .91), ncol=3, frameon=False)
    fig.text(.5, .035, "Transitions: mean-power adequacy → variability with perfect information → noisy information. These are scenario contrasts, not isolated causal components.", ha="center", fontsize=8)
    fig.subplots_adjust(left=.07, right=.99, top=.82, bottom=.20, wspace=.15)
    _save(fig, out, FIGURE_NAMES[1])
    summary.to_csv(data_out / "fig2_mode_summary_data.csv", index=False)
    effects_df.to_csv(data_out / "fig2_paired_stage_effects.csv", index=False)
    return [out / f"{FIGURE_NAMES[1]}.{ext}" for ext in ("png", "pdf")] + [data_out / "fig2_mode_summary_data.csv", data_out / "fig2_paired_stage_effects.csv"]


def _make_fig7(root: Path, out: Path, data_out: Path) -> list[Path]:
    exp2 = pd.read_csv(root / "exp2/summary.csv")
    paired_exp2 = pd.read_csv(root / "exp2/paired_stats.csv")
    forest = pd.read_csv(root / "exp3/swhw_paired_stats.csv")
    if len(exp2) != 27 or len(paired_exp2) != 162:
        raise ValueError("incomplete Exp2 comparison data")
    if set(exp2.regime) != set(REGIMES) or len(forest) != 36:
        raise ValueError("incomplete regime/H0-H5 statistics")
    fdata = forest[(forest.case.isin(CASE_ORDER)) & forest.metric.isin(("completion_rate", "urgent_on_time_rate", "mean_censored_waiting_delay_s"))].copy()
    if len(fdata) != 18:
        raise ValueError("expected six interventions across three forest-plot metrics")
    fdata["case_order"] = fdata.case.map({c: i for i, c in enumerate(CASE_ORDER)})
    fdata = fdata.sort_values(["metric", "case_order"])

    # New Fig. 4 is the Exp2 service Pareto panel from old Fig. 7.
    fig4, axp = plt.subplots(figsize=(8.6, 6.2))
    regime_markers = {"good": "o", "moderate": "s", "severe": "^"}
    for policy in POLICY_COLORS:
        for regime in REGIMES:
            g = exp2[(exp2.policy == policy) & (exp2.regime == regime)]
            axp.scatter(g.completion_rate_mean * 100, g.urgent_on_time_rate_mean * 100,
                        color=POLICY_COLORS[policy], marker=regime_markers[regime], s=75,
                        edgecolor="white", linewidth=.7, zorder=3)
    axp.set_xlabel("Mean task completion rate (%)")
    axp.set_ylabel("Mean urgent on-time rate (%)")
    axp.set_title("Each point: regime × policy mean")
    axp.grid(alpha=.23)
    policy_handles = [Line2D([0], [0], marker="o", color=POLICY_COLORS[p], linestyle="None", label=p) for p in POLICY_COLORS]
    regime_handles = [Line2D([0], [0], marker=regime_markers[r], color="#333333", linestyle="None", label=r.title()) for r in REGIMES]
    axp.legend(handles=regime_handles, loc="upper left", title="Regime", fontsize=8, frameon=False)
    fig4.legend(handles=policy_handles, loc="lower center", bbox_to_anchor=(.5, .015), ncol=3, fontsize=9, frameon=False)
    fig4.suptitle("Exp2 · policy service trade-off", y=.98, fontweight="bold")
    fig4.subplots_adjust(left=.12, right=.97, top=.88, bottom=.34)
    _save(fig4, out, FIGURE_NAMES[2])

    # New Fig. 9 is the paired Exp3 forest-plot panel from old Fig. 7.
    fig9, axes = plt.subplots(3, 1, figsize=(9.2, 9.0))
    forest_specs = (
        ("completion_rate", "Completion-rate difference (percentage points)"),
        ("urgent_on_time_rate", "Urgent on-time difference (percentage points)"),
        ("mean_censored_waiting_delay_s", "Censored waiting-delay difference (minutes)"),
    )
    for i, (metric, xlabel) in enumerate(forest_specs):
        ax = axes[i]
        q = fdata[fdata.metric == metric].set_index("case").reindex(CASE_ORDER)
        scale = (1.0 / 60.0) if metric.endswith("_s") else 100.0
        vals = q.mean_diff.to_numpy(dtype=float) * scale
        lo = (q.mean_diff.to_numpy(dtype=float) - q.ci_low.to_numpy(dtype=float)) * scale
        hi = (q.ci_high.to_numpy(dtype=float) - q.mean_diff.to_numpy(dtype=float)) * scale
        x_min = min(0.0, float(np.min(q.ci_low.to_numpy(dtype=float) * scale)))
        x_max = max(0.0, float(np.max(q.ci_high.to_numpy(dtype=float) * scale)))
        span = max(x_max - x_min, 1e-6)
        q_label_x = x_max + .42 * span
        ax.set_xlim(x_min - .08 * span, x_max + .48 * span)
        colors = ["#0072B2" if p < .05 else "#737373" for p in q.p_value_bh]
        for j, (value, low_err, high_err, color) in enumerate(zip(vals, lo, hi, colors)):
            ax.errorbar(value, j, xerr=[[max(0, low_err)], [max(0, high_err)]], fmt="o", color=color, capsize=3, markersize=5, linewidth=1.4)
            ax.text(q_label_x, j, f"q={q.p_value_bh.iloc[j]:.2g}", ha="right", va="center", fontsize=7, color="#222222")
        ax.axvline(0, color="#333333", linewidth=1, linestyle="--")
        ax.set_yticks(np.arange(len(CASE_ORDER)), [CASE_LABELS[c] for c in CASE_ORDER], fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel(xlabel, fontsize=9)
        ax.set_title(xlabel, fontsize=10, loc="left")
        ax.grid(axis="x", alpha=.2)
    fig9.suptitle("Exp3 · paired software/hardware effects vs H0", y=.99, fontweight="bold")
    fig9.text(.5, .015, "Paired 95% t-CI; q = BH-adjusted p. Blue denotes q < 0.05.", ha="center", fontsize=8)
    fig9.subplots_adjust(left=.20, right=.98, top=.92, bottom=.08, hspace=.55)
    _save(fig9, out, FIGURE_9_NAME)

    exp2.to_csv(data_out / "fig4_exp2_pareto_data.csv", index=False)
    paired_exp2.to_csv(data_out / "fig4_exp2_paired_stats_data.csv", index=False)
    fdata.to_csv(data_out / "fig9_exp3_forest_data.csv", index=False)
    obsolete_forest = data_out / "fig4_exp3_forest_data.csv"
    if obsolete_forest.exists():
        obsolete_forest.unlink()
    return [out / f"{name}.{ext}" for name in (FIGURE_NAMES[2], FIGURE_9_NAME) for ext in ("png", "pdf")] + [data_out / "fig4_exp2_pareto_data.csv", data_out / "fig4_exp2_paired_stats_data.csv", data_out / "fig9_exp3_forest_data.csv"]


def _make_fig8(sizing_raw: pd.DataFrame, out: Path, data_out: Path) -> list[Path]:
    summary = summarize_energy(sizing_raw)
    fig, axes = plt.subplots(2, 3, figsize=(15.5, 8.0), sharex="col")
    powers = sorted(sizing_raw.nominal_power_kw.unique())
    for j, regime in enumerate(REGIMES):
        ax_energy, ax_soc = axes[:, j]
        for pads in sorted(PAD_MARKERS):
            g = summary[(summary.alignment_regime == regime) & (summary.num_pads == pads)].sort_values("nominal_power_kw")
            ax_energy.errorbar(g.nominal_power_kw, g.wpt_loss_per_completed_task_kwh_mean,
                               yerr=[g.wpt_loss_per_completed_task_kwh_mean - g.wpt_loss_per_completed_task_kwh_ci_low,
                                     g.wpt_loss_per_completed_task_kwh_ci_high - g.wpt_loss_per_completed_task_kwh_mean],
                               marker=PAD_MARKERS[pads], color=PAD_COLORS[pads], linewidth=1.5, capsize=2, label=f"{pads} pad(s)")
            ax_soc.errorbar(g.nominal_power_kw, g.mean_terminal_soc_mean * 100,
                            yerr=[(g.mean_terminal_soc_mean - g.mean_terminal_soc_ci_low) * 100,
                                  (g.mean_terminal_soc_ci_high - g.mean_terminal_soc_mean) * 100],
                            marker=PAD_MARKERS[pads], color=PAD_COLORS[pads], linewidth=1.5, capsize=2, label=f"{pads} pad(s)")
        ax_energy.set_title(regime.title())
        ax_energy.grid(alpha=.22); ax_soc.grid(alpha=.22)
        ax_soc.set_xticks(powers)
        ax_soc.set_xlabel("Nominal WPT power (kW)")
    axes[0, 0].set_ylabel("WPT loss per completed task (kWh/task)")
    axes[1, 0].set_ylabel("Mean terminal SOC (%)")
    handles, labels = axes[0, -1].get_legend_handles_labels()
    fig.suptitle("Energy cost and battery state across sizing conditions", y=.99, fontweight="bold")
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .94), ncol=4, frameon=False)
    fig.text(.5, .025, "Loss/task is the per-seed WPT loss divided by completed tasks, averaged equally across 50 seeds; error bars are 95% t-CIs.", ha="center", fontsize=8)
    fig.subplots_adjust(left=.09, right=.99, top=.85, bottom=.13, wspace=.20, hspace=.30)
    _save(fig, out, FIGURE_NAMES[3])
    summary.to_csv(data_out / "fig7_energy_summary_data.csv", index=False)
    return [out / f"{FIGURE_NAMES[3]}.{ext}" for ext in ("png", "pdf")] + [data_out / "fig7_energy_summary_data.csv"]


def _write_notes(root: Path, diagnostics: pd.DataFrame) -> Path:
    by_basis = diagnostics.set_index("rho_basis")
    rho_mean = by_basis.loc["rho_mean"]
    rho_eff = by_basis.loc["rho_eff"]
    profile=json.loads((root / "manifest.json").read_text()).get("profile","baseline")
    lines = [
        "# Figure order, data locations, and notes",
        "",
        f"All plotted files are PNG/PDF in `{root.name}/figures/`. Machine-readable plot data and this note live in `{root.name}/figure_data/`.",
        "",
        "## Requested story order",
        "",
        "1. Fig. 1 — WPT variability effect (unchanged).",
        "2. Fig. 2 — Four-condition variability decomposition (previous Fig. 6).",
        "3. Fig. 3 — Policy trade-off (previous Fig. 2).",
        "4. Fig. 4 — Exp2 policy service Pareto (Pareto panel from previous Fig. 7).",
        "5. Fig. 5 — Infrastructure sizing heatmap (previous Fig. 3).",
        "6. Fig. 6 — `rho_mean` vs. `rho_eff` (previous Fig. 5).",
        "7. Fig. 7 — Energy sustainability (previous Fig. 8).",
        "8. Fig. 8 — Software vs. hardware (previous Fig. 4).",
        "9. Fig. 9 — Exp3 paired-CI forest plot (forest panel from previous Fig. 7).",
        "",
        "## Interpretation notes",
        "",
        f"- **Fig. 2:** Mean completion and 95% t intervals by regime/policy for aligned constant, mean-matched constant, variable-perfect, and variable-noisy conditions. The stages are scenario contrasts, not isolated causal effects; noisy-vs-perfect can be positive for some cells. Paired effects and BH q-values are in `figure_data/fig2_paired_stage_effects.csv`.",
        "- **Fig. 4:** Exp2 policy service Pareto: mean completion vs. urgent on-time rate across policy/regime cells; points distinguish policy by color and regime by marker. Data are in `figure_data/fig4_exp2_pareto_data.csv` and the paired-stat companion CSV.",
        "- **Fig. 9:** Exp3 H1a–H5 minus H0 paired effects, 95% paired t-CIs, and BH-adjusted q-values. Negative waiting-delay differences indicate improvement. Forest data are in `figure_data/fig9_exp3_forest_data.csv`.",
        f"- **Fig. 6:** The 60 sizing cells use 95% t intervals over 50 seeds and a monotone isotonic descriptive fit. Pooled Spearman correlations: `rho_mean`={rho_mean.spearman_rho:.3f}, `rho_eff`={rho_eff.spearman_rho:.3f}; isotonic leave-one-cell-out RMSE: {rho_mean.isotonic_loocv_rmse:.3f} vs. {rho_eff.isotonic_loocv_rmse:.3f}. The monotonic shape is constrained by construction; the comparison is descriptive, not causal validation. Within each fixed alignment regime, the rho measures are proportional in this experiment. See `figure_data/fig6_fit_diagnostics.csv`.",
        "- **Fig. 7:** WPT loss per completed task is calculated per seed and averaged equally across 50 seeds; terminal SOC remains a fraction in CSV and is converted to percent only on the plotted axis. Error bars are 95% t-CIs; pooled loss/task is retained as an audit field in `figure_data/fig7_energy_summary_data.csv`.",
        "",
        "## Provenance and validation",
        "",
        f"Sources are the completed 50-seed `{profile}` raw/summary/paired-stat CSVs under `{root.name}/`; this generator only post-processes stored results and does not rerun simulations. The manifest records the profile, exact seed provenance, and source hashes. It checks exact seeds 10007–10056, expected row counts, per-cell replication counts, energy residuals below 1e-6 kWh, pad utilization in [0,1], and relevant stored summary values before plotting.",
        "",
        "Mapping applied exactly as requested: Fig. 6→2, Fig. 2→3, Fig. 7→4, Fig. 3→5, Fig. 5→6, Fig. 8→7, Fig. 4→8, and Fig. 7→9.",
        "",
    ]
    p = root / "figure_data" / "figure_order_and_notes.md"
    p.write_text("\n".join(lines))
    return p



def generate_additional_figures(input_root: str | Path = "results/final_50seed") -> list[Path]:
    root = Path(input_root)
    frames = validate_final_inputs(root)
    out = root / "figures"
    data_out = root / "figure_data"
    out.mkdir(parents=True, exist_ok=True)
    data_out.mkdir(parents=True, exist_ok=True)
    # The core story-order figures are Fig. 1, 3, 5, and 8; preserve their bytes.
    core_prefixes = ("fig1_", "fig3_", "fig5_", "fig8_")
    existing = {p.name: _sha256(p) for p in out.iterdir() if p.is_file() and p.suffix in (".png", ".pdf") and p.name.startswith(core_prefixes)}
    generated = []
    generated.extend(_make_fig5(root, frames["sizing"], out, data_out))
    generated.extend(_make_fig6(frames["exp1"], out, data_out))
    generated.extend(_make_fig7(root, out, data_out))
    generated.extend(_make_fig8(frames["sizing"], out, data_out))
    diagnostics = pd.read_csv(data_out / "fig6_fit_diagnostics.csv")
    notes = _write_notes(root, diagnostics)
    generated.append(notes)
    for name, digest in existing.items():
        if _sha256(out / name) != digest:
            raise RuntimeError(f"existing core story-order figure was modified unexpectedly: {name}")
    image_names = {p.name for p in out.iterdir() if p.is_file()}
    expected_images = {f"{stem}.{ext}" for stem in FIGURE_STORY_ORDER for ext in ("png", "pdf")}
    if image_names != expected_images:
        raise RuntimeError(f"figures directory must contain exactly the ordered PNG/PDF set; unexpected={sorted(image_names-expected_images)}, missing={sorted(expected_images-image_names)}")
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    code_paths = [Path("src/analysis/plotting.py"), Path("src/analysis/supplementary_figures.py"), Path("scripts/generate_figures.py"), Path("scripts/generate_additional_figures.py")]
    source_hashes = {str(p): _sha256(p) for p in code_paths if p.is_file()}
    input_paths = [root / p for p in (
        "exp1/raw.csv", "exp2/summary.csv", "exp2/paired_stats.csv",
        "exp3/sizing_raw.csv", "exp3/sizing_summary.csv", "exp3/swhw_paired_stats.csv")]
    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        head = None
    old_record = manifest.pop("supplementary_figures_5_8", {})
    manifest["figure_order_revision"] = {
        "simulation_rerun": False,
        "mapping": FIGURE_ORDER_MAPPING,
        "figure_story_order": FIGURE_STORY_ORDER,
        "figures_directory_contains_only": [".png", ".pdf"],
        "plot_data_directory": "figure_data/",
        "old_fig7_split_note": "Prior Fig. 7 contained two panels, split into new Fig. 4 (Exp2 Pareto) and Fig. 9 (Exp3 paired-CI forest); their plot-data CSVs are stored separately.",
        "generated_from_git_head": head,
        "source_sha256": source_hashes,
        "input_sha256": {str(p.relative_to(root)): _sha256(p) for p in input_paths},
        "previous_supplementary_record": {k: old_record[k] for k in ("source_sha256", "input_sha256", "generated_at_utc") if k in old_record},
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    artifacts = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            rel = str(p.relative_to(root))
            artifacts[rel] = {"sha256": _sha256(p), "size_bytes": p.stat().st_size}
    manifest["artifacts"] = artifacts
    manifest["artifact_inventory_count"] = len(artifacts)
    tmp = root / ".manifest.json.tmp"
    tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(manifest_path)
    return generated



def _save(fig, out: Path, name: str) -> None:
    fig.savefig(out / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
