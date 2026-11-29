import yaml
import numpy as np
import pandas as pd
from src.models.wpt import WPTModel
from scripts.run_pilot_variability import _generator, run_experiment


def _base():
    return yaml.safe_load(open("configs/base.yaml",encoding="utf-8"))


def test_modes_preserve_crn_task_and_soc_streams():
    base=_base(); p=base["wpt"]
    model=WPTModel(p["data_path"],p["nominal_power_kw"],p["p_min_usable_kw"])
    matched=(model.mean_power_kw(model.get_realized_distribution("moderate",True)),model.effective_usable_eta(model.get_realized_distribution("moderate",True)))
    scenarios=[]
    for noisy,override in [(True,None),(False,None),(True,matched),(True,(model.power_kw[0],model.eta[0]))]:
        scenarios.append(_generator(base,9012,"moderate",noisy).generate(100,constant_override=override))
    reference=scenarios[0]
    for s in scenarios[1:]:
        assert s["initial_socs"].tobytes()==reference["initial_socs"].tobytes()
        assert [(t.arrival_s,t.distance_m,t.is_urgent,t.deadline_s) for t in s["tasks"]]==[(t.arrival_s,t.distance_m,t.is_urgent,t.deadline_s) for t in reference["tasks"]]


def test_exact_mean_match_and_constant_ratios():
    model=WPTModel("data/wpt_table2.csv",3.,.1)
    for regime in ("good","moderate","severe"):
        dist=model.get_realized_distribution(regime,True)
        power=model.mean_power_kw(dist); eta=model.effective_usable_eta(dist)
        assert np.isclose(eta, power / np.sum((dist[model.power_kw>=model.p_min_usable_kw]/dist[model.power_kw>=model.p_min_usable_kw].sum()) * (model.power_kw[model.power_kw>=model.p_min_usable_kw]/model.eta[model.power_kw>=model.p_min_usable_kw])))
        assert power>0 and 0<eta<=1


def test_pilot_runner_smoke(tmp_path):
    raw,summary=run_experiment(output_dir=tmp_path,seeds=[9000])
    assert len(raw)==3*3*4
    assert (tmp_path/"raw.csv").exists() and (tmp_path/"summary.csv").exists() and (tmp_path/"summary.md").exists()
    assert np.all(np.abs(raw.energy_balance_error_kwh)<1e-6)
    assert raw.pad_utilization.between(0,1).all()
    assert set(summary.wpt_mode)=={"aligned_constant","mean_matched_constant","variable_perfect","variable_noisy"}
