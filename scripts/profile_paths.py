from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGF_RESULTS = ROOT / "results/final_50seed_agf_2a"

EXPERIMENT_PATHS = {
    "baseline": {
        "exp1": ("configs/exp1_variability.yaml", "results/pilot_exp1"),
        "exp2": ("configs/exp2_risk_policies.yaml", "results/pilot_exp2"),
        "exp3": ("configs/exp3_sizing_swhw.yaml", "results/pilot_exp3"),
    },
    "agf_2a": {
        "exp1": ("configs/agf_2a/exp1_variability.yaml", "results/final_50seed_agf_2a/pilots/exp1"),
        "exp2": ("configs/agf_2a/exp2_risk_policies.yaml", "results/final_50seed_agf_2a/pilots/exp2"),
        "exp3": ("configs/agf_2a/exp3_sizing_swhw.yaml", "results/final_50seed_agf_2a/pilots/exp3"),
    },
}


def validate_config_output(base_config: dict, output_dir: str | Path) -> Path:
    output = Path(output_dir)
    output = (ROOT / output).resolve() if not output.is_absolute() else output.resolve()
    if base_config.get("profile") == "agf_2a" and not output.is_relative_to(AGF_RESULTS.resolve()):
        raise ValueError(f"agf_2a output must remain within {AGF_RESULTS}")
    return output


def resolve_experiment_paths(profile: str, experiment: str, config_override: str | None = None,
                              output_override: str | None = None) -> tuple[str, str]:
    if profile not in EXPERIMENT_PATHS or experiment not in EXPERIMENT_PATHS[profile]:
        raise ValueError(f"unsupported profile/experiment: {profile}/{experiment}")
    default_config, default_output = EXPERIMENT_PATHS[profile][experiment]
    config_arg = Path(config_override or default_config)
    config = (ROOT / config_arg).resolve() if not config_arg.is_absolute() else config_arg.resolve()
    expected_config = (ROOT / default_config).resolve()
    if profile == "agf_2a" and config != expected_config:
        raise ValueError(f"agf_2a {experiment} config is fixed to {expected_config}")
    output = Path(output_override or default_output)
    output = (ROOT / output).resolve() if not output.is_absolute() else output.resolve()
    if profile == "agf_2a" and not output.is_relative_to(AGF_RESULTS.resolve()):
        raise ValueError(f"agf_2a output must remain within {AGF_RESULTS}")
    return str(config), str(output)
