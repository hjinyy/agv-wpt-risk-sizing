import yaml
import pytest
from src.models.entities import Task
from src.models.scenario import ScenarioGenerator
from src.models.wpt import WPTModel
from src.policies import C1ThresholdPolicy, C4MeanPolicy, C4RiskPolicy, C5MILPPolicy
from src.policies.base import Observation, ChargeDecision
from src.sim.engine import DESEngine


def _obs():
    return Observation(
        now_s=120.0, agv_socs={0: 0.10, 1: 0.40},
        agv_idle_since_s={0: 20.0, 1: 40.0}, idle_agv_ids=[0, 1],
        free_pad_ids=[0], pending_tasks=[],
        wpt_stats={"mean_power_kw": 1.5, "harmonic_mean_power_kw": 1.0, "p_min_usable_kw": .1},
        wpt_quantiles={.05: .25, .10: .4, .20: .8, .50: 1.8},
        expected_task_energy_kwh=.05, battery_capacity_kwh=5.0,
        soc_min=.15, soc_critical=.20, soc_max=.90, arrival_rate_per_s=.025,
    )


def test_censored_waiting_delay():
    base=yaml.safe_load(open("configs/base.yaml",encoding="utf-8"))
    base["simulation"]["horizon_s"]=100.0
    base["fleet"]["num_agvs"]=1
    tasks=[Task(0,0.,5.,False,100.,.01,1000.),Task(1,20.,5.,False,10.,.01,1000.)]
    result=DESEngine(base).run(C1ThresholdPolicy(),{"tasks":tasks,"initial_socs":[.8],"wpt_realizations":{}})
    assert result.mean_censored_waiting_delay_s==pytest.approx(40.0,abs=1e-9)


def test_c4_risk_epsilon_monotonicity():
    obs=_obs(); agv_id=0
    durations=[C4RiskPolicy(e).required_duration_s(obs,agv_id) for e in (.05,.10,.20,.50)]
    mean=C4MeanPolicy().required_duration_s(obs,agv_id)
    assert durations[0]>=durations[1]>=durations[2]>=durations[3]>=mean
    decision=C4RiskPolicy(.05).select_opportunity_charging(obs)[0]
    assert isinstance(decision,ChargeDecision)
    assert 60.0<=decision.duration_s<=300.0


def test_c5_milp_returns_valid_decisions():
    policy=C5MILPPolicy(num_pads=1)
    decisions=policy.select_opportunity_charging(_obs())
    assert decisions
    assert all(isinstance(d,ChargeDecision) or (isinstance(d,tuple) and len(d)==2) for d in decisions)
    assert all(d.agv_id in (0,1) and d.pad_id==0 for d in decisions if isinstance(d,ChargeDecision))
    assert all(60.0<=d.duration_s<=300.0 for d in decisions if isinstance(d,ChargeDecision))
    assert policy.fallback_count==0


def test_c4_and_c5_energy_conservation_and_bounds():
    base=yaml.safe_load(open("configs/base.yaml",encoding="utf-8"))
    f=base["fleet"]; w=base["warehouse"]; l=base["workload"]; sim=base["simulation"]; p=base["wpt"]
    model=WPTModel(p["data_path"],p["nominal_power_kw"],p["p_min_usable_kw"])
    gen=ScenarioGenerator(7001,sim["horizon_s"],l["arrival_rate_per_hour"],tuple(w["picking_distances_m"]),l["urgent_ratio"],f["num_agvs"],f["init_soc_min"],f["init_soc_max"],speed_m_s=f["speed_m_s"],picking_service_s=w["picking_service_s"],staging_service_s=w["staging_service_s"],drive_energy_kwh_per_km=f["drive_energy_kwh_per_km"],aux_power_kw=f["aux_power_kw"],deadline_kind=l["deadline_kind"],urgent_slack_s=l["urgent_slack_s"],normal_slack_s=l["normal_slack_s"],wpt_model=model,alignment_regime="moderate",prediction_error_enabled=True)
    scenario=gen.generate(10000)
    for policy in (C4MeanPolicy(),C4RiskPolicy(.05),C5MILPPolicy(num_pads=p["num_pads"])):
        result=DESEngine(base).run(policy,scenario)
        assert abs(result.energy_balance_error_kwh)<1e-6
        assert 0.0<=result.pad_utilization<=1.0
        assert result.completed_tasks<=result.total_tasks
        if isinstance(policy,C5MILPPolicy):
            assert result.solver_mean_ms>=0
            assert policy.fallback_count>=0
