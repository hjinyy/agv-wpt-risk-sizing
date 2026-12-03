from pathlib import Path
import yaml
import pytest

from src.models.entities import create_task, task_travel_terms
from src.models.wpt import model_from_config

ROOT = Path(__file__).resolve().parents[1]


def load_agf_config():
    return yaml.safe_load((ROOT / "configs/agf_2a/base.yaml").read_text(encoding="utf-8"))


def test_agf_2a_parameter_profile_matches_table1_targets():
    config = load_agf_config()
    fleet = config["fleet"]
    wpt = config["wpt"]
    assert fleet["num_agvs"] == 6
    assert fleet["battery_capacity_kwh"] == pytest.approx(5.0)
    assert fleet["soc_critical"] == pytest.approx(0.20)
    assert fleet["soc_max"] == pytest.approx(0.90)
    assert fleet["loaded_speed_m_s"] == pytest.approx(1.5)
    assert fleet["unloaded_speed_m_s"] == pytest.approx(2.5)
    assert fleet["drive_power_kw"] == pytest.approx(1.5)
    assert config["simulation"]["horizon_s"] == pytest.approx(86400.0)
    assert config["workload"]["urgent_ratio"] == pytest.approx(0.20)
    assert wpt["nominal_power_kw"] == pytest.approx(3.0)
    assert config["workload"]["arrival_rate_per_hour"] == pytest.approx(60.0)
    assert config["fleet"]["aux_power_kw"] == pytest.approx(0.05)
    assert config["charging"]["opportunity_min_duration_s"] == pytest.approx(60.0)
    assert config["charging"]["opportunity_max_duration_s"] == pytest.approx(300.0)
    assert config["charging"]["risk_epsilons"] == [0.05, 0.10, 0.20, 0.50]


def test_agf_2a_policy_factory_wires_charge_caps_and_epsilon():
    from src.policies.c4_risk import C4RiskPolicy
    from scripts.profile_paths import resolve_experiment_paths
    from scripts.run_pilot_policies import make_policy

    config = load_agf_config()
    policy = make_policy("C4-Risk-0.05", config)
    assert isinstance(policy, C4RiskPolicy)
    assert policy.epsilon == pytest.approx(0.05)
    assert policy.opportunity_min_duration_s == pytest.approx(60.0)
    assert policy.opportunity_max_duration_s == pytest.approx(300.0)
    config_path, output_path = resolve_experiment_paths("agf_2a", "exp1")
    assert config_path.endswith("configs/agf_2a/exp1_variability.yaml")
    assert output_path.endswith("results/final_50seed_agf_2a/pilots/exp1")
    with pytest.raises(ValueError, match="within"):
        resolve_experiment_paths("agf_2a", "exp1", output_override="results/pilot_exp1")
    travel_s, drive_kwh = task_travel_terms(
        60.0, 1.0, 0.20, loaded_speed_m_s=1.5,
        unloaded_speed_m_s=2.5, drive_power_kw=1.5)
    assert travel_s == pytest.approx(64.0)
    assert drive_kwh == pytest.approx(1.5 * 64.0 / 3600.0)

    task = create_task(
        0, 0.0, 60.0, False, 1.0, 45.0, 45.0, 0.20, 0.05,
        "service_time_plus_urgency_slack", 240.0, 480.0,
        loaded_speed_m_s=1.5, unloaded_speed_m_s=2.5, drive_power_kw=1.5)
    assert task.min_service_s == pytest.approx(154.0)
    expected = 1.5 * 64.0 / 3600.0 + 0.05 * 154.0 / 3600.0
    assert task.energy_kwh == pytest.approx(expected)


def test_agf_2a_wpt_offsets_efficiency_and_alignment_distributions():
    config = load_agf_config()
    model = model_from_config(config["wpt"])
    assert list(model.offsets_mm) == [0, 15, 30, 50, 100, 150, 200, 250]
    assert model.eta[0] == pytest.approx(0.912)
    assert model.power_kw[0] == pytest.approx(3.0)

    supports = {
        regime: set(model.offsets_mm[model.get_predicted_distribution(regime) > 0])
        for regime in ("good", "moderate", "severe")
    }
    assert supports["good"] == {0.0, 15.0, 30.0}
    assert supports["moderate"] == {50.0, 100.0, 150.0, 200.0}
    assert supports["severe"] == {100.0, 150.0, 200.0, 250.0}
    assert max(supports["good"]) <= 30.0
    for regime in supports:
        assert model.get_predicted_distribution(regime).sum() == pytest.approx(1.0)
        assert model.get_realized_distribution(regime, True).sum() == pytest.approx(1.0)


def test_legacy_single_speed_task_model_is_unchanged():
    travel_s, drive_kwh = task_travel_terms(40.0, 1.0, 0.20)
    task = create_task(
        0, 0.0, 40.0, False, 1.0, 45.0, 45.0, 0.20, 0.05,
        "service_time_plus_urgency_slack", 240.0, 480.0)
    assert travel_s == pytest.approx(80.0)
    assert drive_kwh == pytest.approx(0.016)
    assert task.min_service_s == pytest.approx(170.0)
    assert task.energy_kwh == pytest.approx(0.016 + 0.05 * 170.0 / 3600.0)
