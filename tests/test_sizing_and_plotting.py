from __future__ import annotations
import subprocess,sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from src.analysis.stats import paired_comparison,benjamini_hochberg
from src.models.wpt import WPTModel
from src.policies import C3LowSOCPolicy
from src.sim.engine import DESEngine
from scripts.run_pilot_variability import _generator

ROOT=Path(__file__).resolve().parents[1]

def test_paired_stats_and_bh():
    b=np.arange(10,dtype=float)
    diffs=np.array([1.00,1.10,.90,1.05,.95,1.02,.98,1.08,.92,1.01])
    stat=paired_comparison(b+diffs,b)
    assert stat["mean_diff"]>0 and stat["p_value"]<.01 and stat["ci_low"]>0
    assert paired_comparison(b+1.0,b)["p_value"]==1.0
    p=[.01,.04,.03,.002,.7]; q=benjamini_hochberg(p)
    assert all(0<=v<=1 for v in q)
    ordered=sorted(zip(p,q))
    assert [v for _,v in ordered]==sorted(v for _,v in ordered)

def test_sizing_monotonicity():
    base=yaml.safe_load((ROOT/"configs/base.yaml").read_text())
    # Disjoint from the pilot seed block; used only as a deterministic test fixture.
    scenario=_generator(base,8123457,"moderate",True).generate(10000)
    results=[]
    for pads in (1,3):
        case={k:(dict(v) if isinstance(v,dict) else v) for k,v in base.items()}
        case["wpt"]["num_pads"]=pads
        results.append(DESEngine(case).run(C3LowSOCPolicy(),scenario))  # type: ignore[arg-type]
    assert results[1].completion_rate>results[0].completion_rate
    assert results[1].mean_censored_waiting_delay_s<results[0].mean_censored_waiting_delay_s

def test_figure_generation_smoke(tmp_path):
    regimes=["good","moderate","severe"]
    modes=["aligned_constant","mean_matched_constant","variable_noisy"]
    variability=[]
    for ri,regime in enumerate(regimes):
        for policy in ("C1","C2","C3"):
            for mi,mode in enumerate(modes):
                variability.append({"regime":regime,"policy":policy,"wpt_mode":mode,"completion_rate_mean":.8-ri*.1-mi*.03,"completion_rate_sd":.02,"rho_mean":.8+ri*.2,"rho_eff":.9+ri*.3})
    policies=[]
    for ri,regime in enumerate(regimes):
        for pi,policy in enumerate(("C1","C2","C3","C4-Mean","C4-Risk-0.05","C4-Risk-0.10","C4-Risk-0.20","C4-Risk-0.50","C5-MILP")):
            policies.append({"regime":regime,"policy":policy,"completion_rate_mean":.85-ri*.1-pi*.01,"completion_rate_sd":.02,"mean_censored_waiting_delay_s_mean":10000+ri*2000+pi*100,"mean_censored_waiting_delay_s_sd":300,"urgent_on_time_rate_mean":.5,"urgent_on_time_rate_sd":.03})
    sizing=[]
    for regime in regimes:
        for pads in (1,2,3,4):
            for power in (1.,2.,3.,4.,5.):
                completion=min(.99,.4+.07*pads+.04*power)
                sizing.append({"alignment_regime":regime,"num_pads":pads,"nominal_power_kw":power,"completion_rate_mean":completion,"feasible_95":completion>=.95})
    cases=("H0_Baseline","H1a_SW_C4Risk","H1b_SW_C5MILP","H2_HW_2Pads","H3_HW_GoodAlign","H4_HW_5kW","H5_Combined")
    swhw=[]
    for i,case in enumerate(cases):
        swhw.append({"case":case,"completion_rate_mean":.6+i*.03,"completion_rate_sd":.02,"mean_censored_waiting_delay_s_mean":20000-i*500,"mean_censored_waiting_delay_s_sd":1000})
    paths={"variability":tmp_path/"v.csv","policy":tmp_path/"p.csv","sizing":tmp_path/"z.csv","swhw":tmp_path/"h.csv"}
    for name,rows in (("variability",variability),("policy",policies),("sizing",sizing),("swhw",swhw)):pd.DataFrame(rows).to_csv(paths[name],index=False)
    out=tmp_path/"figures"; script=ROOT/"scripts/generate_figures.py"
    result=subprocess.run([sys.executable,str(script),"--variability-csv",str(paths["variability"]),"--policy-csv",str(paths["policy"]),"--sizing-csv",str(paths["sizing"]),"--swhw-csv",str(paths["swhw"]),"--output-dir",str(out)],cwd=ROOT,text=True,capture_output=True)
    assert result.returncode==0,result.stdout+result.stderr
    for name in ("fig1_variability_effect","fig3_policy_tradeoff","fig5_sizing_heatmap","fig8_sw_vs_hw"):
        for ext in ("png","pdf"):
            f=out/f"{name}.{ext}"
            assert f.is_file() and f.stat().st_size>0
