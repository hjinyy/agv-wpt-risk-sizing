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
