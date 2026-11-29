import math
from dataclasses import asdict
from src.sim.engine import DESEngine
from src.models.entities import create_task
from src.models.scenario import WPTRealization
from src.policies import C1ThresholdPolicy, C2IdleFCFSPolicy, C3LowSOCPolicy


def _scenario(tasks, socs, realizations=None):
    return {"tasks": tasks, "initial_socs": socs, "wpt_realizations": realizations or {}}


def test_hand_calculable_one_agv_two_tasks():
    # Two 40 m jobs each draw .016 kWh traction + .0025 kWh auxiliary.
    from src.models.entities import Task
    tasks=[Task(0,0,40,False,90,.0185,1000),Task(1,200,40,False,90,.0185,1200)]
    result=DESEngine("configs/base.yaml").run(C1ThresholdPolicy(),_scenario(tasks,[.5]))
    assert result.completed_tasks == 2
    assert result.consumed_energy_kwh == pytest.approx(.037,abs=1e-6)
    assert result.terminal_battery_energy_kwh == pytest.approx(2.463,abs=1e-6)
    assert result.energy_balance_error_kwh == pytest.approx(0,abs=1e-6)


def test_horizon_clipping_energy_and_utilization():
    from src.models.entities import Task
    # Work stretches beyond T; last task is only charged for its in-horizon fraction.
    tasks=[Task(i,float(i*10000),40,False,9000,.5,1e9) for i in range(20)]
    result=DESEngine("configs/base.yaml").run(C1ThresholdPolicy(),_scenario(tasks,[.8]))
    assert 0 <= result.pad_utilization <= 1
    assert abs(result.energy_balance_error_kwh)<1e-6
    assert result.completed_tasks <= result.total_tasks


def test_unusable_power_aborts_without_nonfinite():
    from src.models.entities import Task
    task=Task(0,0,40,False,60,.01,500)
    bad=WPTRealization(0,250,0.0,.8,False)
    result=DESEngine("configs/base.yaml").run(C2IdleFCFSPolicy(),_scenario([task],[.1],{0:bad}))
    assert result.charging_abort_count>0
    assert all(math.isfinite(v) for v in asdict(result).values())


def test_policy_smoke_determinism():
    engine=DESEngine("configs/base.yaml")
    for policy_cls in (C1ThresholdPolicy,C2IdleFCFSPolicy,C3LowSOCPolicy):
        p=policy_cls(); a=engine.run(p,seed=41); b=engine.run(policy_cls(),seed=41)
        assert asdict(a)==asdict(b)
        assert abs(a.energy_balance_error_kwh)<1e-6
        assert a.pad_utilization<=1.

import pytest


def test_parallel_agv_execution():
    import yaml
    from src.models.entities import Task
    base=yaml.safe_load(open("configs/base.yaml",encoding="utf-8"))
    base["fleet"]["num_agvs"]=2; base["wpt"]["num_pads"]=2
    tasks=[Task(0,0.,10.,False,200.,.01,1000.),Task(1,0.,10.,False,200.,.01,1000.)]
    engine=DESEngine(base)
    result=engine.run(C1ThresholdPolicy(),_scenario(tasks,[.8,.8]))
    assert result.completed_tasks==2
    assert engine.task_completion_times_s==[(0,200.),(1,200.)]


def test_charging_session_clips_at_horizon_with_conservation():
    import yaml
    from src.models.entities import Task
    from src.models.scenario import WPTRealization
    base=yaml.safe_load(open("configs/base.yaml",encoding="utf-8"))
    base["simulation"]["horizon_s"]=100.0
    base["fleet"]["num_agvs"]=1; base["wpt"]["num_pads"]=1
    task=Task(0,0.,10.,False,20.,.01,1000.)
    real=WPTRealization(0.,0.,3.,.7569,True)
    result=DESEngine(base).run(C1ThresholdPolicy(),_scenario([task],[.1],{0:real}))
    assert result.pad_utilization==pytest.approx(.9,abs=1e-12)
    assert result.delivered_energy_kwh>0
    assert abs(result.energy_balance_error_kwh)<1e-6


def test_good_aligned_high_completion():
    import yaml
    from src.models.wpt import WPTModel
    from scripts.run_pilot_variability import _generator
    base=yaml.safe_load(open("configs/base.yaml",encoding="utf-8"))
    p=base["wpt"]; model=WPTModel(p["data_path"],p["nominal_power_kw"],p["p_min_usable_kw"])
    scenario=_generator(base,9000,"good",False).generate(10000,constant_override=(3.0,float(model.eta[0])))
    result=DESEngine(base).run(C2IdleFCFSPolicy(),scenario)
    assert result.completion_rate>0.80
    assert abs(result.energy_balance_error_kwh)<1e-6
    assert 0<=result.pad_utilization<=1
