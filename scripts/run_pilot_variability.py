from __future__ import annotations
import argparse, csv, itertools, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import yaml
import numpy as np
import pandas as pd
from src.models.scenario import ScenarioGenerator
from src.models.wpt import model_from_config
from src.models.entities import task_travel_terms
from src.policies import C1ThresholdPolicy, C2IdleFCFSPolicy, C3LowSOCPolicy
from src.sim.engine import DESEngine
from scripts.profile_paths import resolve_experiment_paths, validate_config_output

POLICIES={"C1":C1ThresholdPolicy,"C2":C2IdleFCFSPolicy,"C3":C3LowSOCPolicy}
METRICS=("completion_rate","mean_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","charging_abort_count")

def _generator(base, seed, regime, noisy=True):
    f=base["fleet"]; w=base["warehouse"]; l=base["workload"]; s=base["simulation"]; p=base["wpt"]
    model=model_from_config(p)
    return ScenarioGenerator(seed,s["horizon_s"],l["arrival_rate_per_hour"],tuple(w["picking_distances_m"]),l["urgent_ratio"],f["num_agvs"],f["init_soc_min"],f["init_soc_max"],speed_m_s=f.get("speed_m_s",1.0),picking_service_s=w["picking_service_s"],staging_service_s=w["staging_service_s"],drive_energy_kwh_per_km=f["drive_energy_kwh_per_km"],aux_power_kw=f["aux_power_kw"],loaded_speed_m_s=f.get("loaded_speed_m_s"),unloaded_speed_m_s=f.get("unloaded_speed_m_s"),drive_power_kw=f.get("drive_power_kw"),deadline_kind=l["deadline_kind"],urgent_slack_s=l["urgent_slack_s"],normal_slack_s=l["normal_slack_s"],wpt_model=model,alignment_regime=regime,prediction_error_enabled=noisy)

def _theory(base, regime, mode):
    f=base["fleet"]; w=base["warehouse"]; l=base["workload"]; p=base["wpt"]
    m=model_from_config(p)
    noisy = mode in ("variable_noisy", "mean_matched_constant")
    if mode == "aligned_constant":
        mean = float(p["nominal_power_kw"])
        harmonic = mean
    else:
        dist=m.get_realized_distribution(regime,noisy)
        mean=m.mean_power_kw(dist)
        harmonic=mean if mode=="mean_matched_constant" else m.harmonic_mean_power_kw(dist)
    # Expected workload power (kW) = jobs/hour * mean energy/job.
    d=np.mean(w["picking_distances_m"])
    travel_s,drive_energy=task_travel_terms(d,f.get("speed_m_s",1.0),f["drive_energy_kwh_per_km"],loaded_speed_m_s=f.get("loaded_speed_m_s"),unloaded_speed_m_s=f.get("unloaded_speed_m_s"),drive_power_kw=f.get("drive_power_kw"))
    service=travel_s+w["picking_service_s"]+w["staging_service_s"]
    energy=drive_energy+f["aux_power_kw"]*service/3600
    demand=l["arrival_rate_per_hour"]*energy
    return demand/(p["num_pads"]*mean), demand/(p["num_pads"]*harmonic)

def build_summary(raw):
    df=pd.DataFrame(raw); rows=[]
    for (regime,policy,mode),g in df.groupby(["regime","policy","wpt_mode"],sort=True):
        row={"regime":regime,"policy":policy,"wpt_mode":mode,"rho_mean":g.rho_mean.iloc[0],"rho_eff":g.rho_eff.iloc[0],"n":len(g)}
        for metric in METRICS:
            row[metric+"_mean"]=g[metric].mean(); row[metric+"_sd"]=g[metric].std(ddof=1) if len(g)>1 else 0.
        rows.append(row)
    return pd.DataFrame(rows)

def render_markdown(summary):
    lines=["# Step 3 — Controlled WPT variability pilot","","Mean ± sample SD over pilot seeds. Rates/utilization/SOC are shown as percentages. The theoretical load ratio uses expected task-energy demand and usable-power distribution. Waiting delay is averaged over completed tasks only; under backlog, a lower value can reflect that fewer delayed tasks completed by the horizon rather than an improvement.","","## Results","","| Regime | Policy | WPT mode | ρ_mean | ρ_eff | Completion % | Wait s | Urgent on-time % | Pad util % | Min SOC % | Aborts |","|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _,r in summary.iterrows():
        vals=[]
        for m in METRICS:
            mean=float(r[m+"_mean"]); sd=float(r[m+"_sd"])
            if m in ("completion_rate","urgent_on_time_rate","pad_utilization","min_soc"): mean*=100; sd*=100
            vals.append(f"{mean:.2f} ± {sd:.2f}")
        lines.append(f"| {r.regime} | {r.policy} | {r.wpt_mode} | {r.rho_mean:.3f} | {r.rho_eff:.3f} | {vals[0]} | {vals[1]} | {vals[2]} | {vals[3]} | {vals[4]} | {vals[5]} |")
    lines += ["","## Variability effect: variable_noisy − mean_matched_constant","","Negative completion/urgent-on-time deltas or positive waiting-time deltas indicate worse logistics under variable power.",""]
    for (regime,policy),g in summary.groupby(["regime","policy"],sort=True):
        a=g[g.wpt_mode=="mean_matched_constant"].iloc[0]; b=g[g.wpt_mode=="variable_noisy"].iloc[0]
        lines.append(f"### {regime} / {policy}")
        for metric in METRICS:
            delta=float(b[metric+"_mean"]-a[metric+"_mean"])
            scale=100 if metric in ("completion_rate","urgent_on_time_rate","pad_utilization","min_soc") else 1
            unit="percentage points" if scale==100 else ("s" if metric=="mean_waiting_delay_s" else "sessions")
            lines.append(f"- {metric}: {delta*scale:+.3f} {unit}")
        lines.append("")
    return "\n".join(lines)

def run_experiment(config_path="configs/exp1_variability.yaml", output_dir="results/pilot_exp1", seeds=None):
    cfg=yaml.safe_load(Path(config_path).read_text()); base_path=Path(cfg["base_config"]); base_path=base_path if base_path.is_absolute() else ROOT/base_path; base=yaml.safe_load(base_path.read_text())
    p=base["wpt"]; model=model_from_config(p); out=validate_config_output(base,output_dir); out.mkdir(parents=True,exist_ok=True)
    reps=cfg["pilot"]; seed_list=list(seeds if seeds is not None else reps["seeds"]); raw=[]; engine=DESEngine(base)
    for regime, policy_name, seed in itertools.product(reps["regimes"],reps["policies"],seed_list):
        dist=model.get_realized_distribution(regime,True); matched=(model.mean_power_kw(dist),model.effective_usable_eta(dist))
        for mode in reps["wpt_modes"]:
            noisy=mode!="variable_perfect" # independent RNG stream; task/SOC draws remain same
            gen=_generator(base,seed,regime,noisy)
            override=(model.power_kw[0],model.eta[0]) if mode=="aligned_constant" else matched if mode=="mean_matched_constant" else None
            scenario=gen.generate(reps.get("charging_opportunities",10000),constant_override=override)
            policy=POLICIES[policy_name]()
            result=engine.run(policy,scenario)
            if abs(result.energy_balance_error_kwh)>=1e-6: raise AssertionError(f"energy balance failed: {regime}/{policy_name}/{mode}/{seed}")
            if not 0<=result.pad_utilization<=1: raise AssertionError("pad utilization out of bounds")
            rho_mean,rho_eff=_theory(base,regime,mode)
            row={"regime":regime,"policy":policy_name,"wpt_mode":mode,"seed":seed,"rho_mean":rho_mean,"rho_eff":rho_eff,**{k:getattr(result,k) for k in result.__dataclass_fields__}}
            raw.append(row)
    raw_df=pd.DataFrame(raw); summary=build_summary(raw)
    raw_df.to_csv(out/"raw.csv",index=False); summary.to_csv(out/"summary.csv",index=False)
    report=render_markdown(summary); (out/"summary.md").write_text(report+"\n",encoding="utf-8")
    print(report)
    return raw_df,summary

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--profile",choices=("baseline","agf_2a"),default="baseline")
    parser.add_argument("--config",default=None); parser.add_argument("--output",default=None)
    args=parser.parse_args(); config,output=resolve_experiment_paths(args.profile,"exp1",args.config,args.output)
    run_experiment(config,output)
