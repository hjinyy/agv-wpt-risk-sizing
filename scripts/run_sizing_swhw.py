from __future__ import annotations
import argparse, copy, itertools, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import yaml
from src.models.wpt import WPTModel
from src.policies import C3LowSOCPolicy,C4RiskPolicy,C5MILPPolicy
from src.sim.engine import DESEngine
from src.analysis.stats import paired_comparison,benjamini_hochberg
from scripts.run_pilot_variability import _generator

METRICS=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","mean_terminal_soc")
POLICY_FACTORY={"C3":lambda base:C3LowSOCPolicy(),"C4-Risk-0.05":lambda base:C4RiskPolicy(.05),"C5-MILP":lambda base:C5MILPPolicy(num_pads=base["wpt"]["num_pads"])}
CASE_METRICS=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","mean_terminal_soc")

def _set_case(base,num_pads,power_kw,regime):
    c=copy.deepcopy(base); c["wpt"]["num_pads"]=int(num_pads); c["wpt"]["nominal_power_kw"]=float(power_kw); c["wpt"]["alignment_regime"]=regime
    return c

def _rho(base):
    f=base["fleet"]; w=base["warehouse"]; l=base["workload"]; p=base["wpt"]
    model=WPTModel(p["data_path"],p["nominal_power_kw"],p["p_min_usable_kw"])
    probs=model.get_realized_distribution(p["alignment_regime"],True)
    d=float(np.mean(w["picking_distances_m"])); service=2*d/f["speed_m_s"]+w["picking_service_s"]+w["staging_service_s"]
    e=f["drive_energy_kwh_per_km"]*(2*d/1000.)+f["aux_power_kw"]*service/3600.
    demand=l["arrival_rate_per_hour"]*e
    return demand/(p["num_pads"]*model.mean_power_kw(probs)),demand/(p["num_pads"]*model.harmonic_mean_power_kw(probs))

def _run_one(base,seed,policy_name):
    policy=POLICY_FACTORY[policy_name](base)
    scenario=_generator(base,seed,base["wpt"]["alignment_regime"],True).generate(10000)
    result=DESEngine(base).run(policy,scenario)
    if abs(result.energy_balance_error_kwh)>=1e-6: raise AssertionError(f"energy balance failed seed={seed}, policy={policy_name}")
    if not 0<=result.pad_utilization<=1: raise AssertionError("pad utilization outside [0,1]")
    return result,policy

def _summarize_cells(df,keys,with_feasibility=False):
    rows=[]
    for key,g in df.groupby(keys,sort=True):
        if not isinstance(key,tuple): key=(key,)
        row=dict(zip(keys,key));
        for k in ("rho_mean","rho_eff"):
            row[k]=float(g[k].iloc[0])
        row["n"]=int(len(g))
        for metric in METRICS:
            row[metric+"_mean"]=float(g[metric].mean()); row[metric+"_sd"]=float(g[metric].std(ddof=1)) if len(g)>1 else 0.
        row["soc_min_violation_count_total"]=int(g.soc_min_violation_count.sum())
        row["energy_balance_error_max_abs_kwh"]=float(g.energy_balance_error_kwh.abs().max())
        if with_feasibility:
            row["feasible_95"]=bool(row["completion_rate_mean"]>=.95 and float(g.min_soc.min())>=.15 and row["soc_min_violation_count_total"]==0)
        rows.append(row)
    return pd.DataFrame(rows)

def _paired_stats(swhw):
    baseline=swhw[swhw.case=="H0_Baseline"].set_index("seed")
    rows=[]
    for case in sorted(set(swhw.case)-{"H0_Baseline"}):
        candidate=swhw[swhw.case==case].set_index("seed")
        if set(candidate.index)!=set(baseline.index): raise ValueError(f"Unpaired seed set for {case}")
        for metric in CASE_METRICS:
            stat=paired_comparison(candidate.loc[baseline.index,metric].to_numpy(),baseline[metric].to_numpy())
            rows.append({"case":case,"metric":metric,**stat})
    adj=benjamini_hochberg([r["p_value"] for r in rows])
    for r,q in zip(rows,adj):r["p_value_bh"]=q
    return pd.DataFrame(rows)

def _summary_md(sizing,swhw,paired,seeds):
    lines=["# Step 5 — Infrastructure sizing and software/hardware pilot","","Pilot seeds: "+", ".join(map(str,sorted(seeds)))+". Raw files and CSV metrics retain SI units; rates are fractions and delay is in seconds.","","## Part A — Infrastructure sizing","","| Regime | Pads | Rated power kW | ρ_mean | ρ_eff | Completion mean ± SD | Censored wait s mean ± SD | Urgent on-time mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD | Feasible ≥95% |","|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|"]
    for _,r in sizing.iterrows():
        lines.append(f"| {r.alignment_regime} | {int(r.num_pads)} | {r.nominal_power_kw:.1f} | {r.rho_mean:.3f} | {r.rho_eff:.3f} | {r.completion_rate_mean:.3f} ± {r.completion_rate_sd:.3f} | {r.mean_censored_waiting_delay_s_mean:.1f} ± {r.mean_censored_waiting_delay_s_sd:.1f} | {r.urgent_on_time_rate_mean:.3f} ± {r.urgent_on_time_rate_sd:.3f} | {r.pad_utilization_mean:.3f} ± {r.pad_utilization_sd:.3f} | {r.min_soc_mean:.3f} ± {r.min_soc_sd:.3f} | {r.mean_terminal_soc_mean:.3f} ± {r.mean_terminal_soc_sd:.3f} | {'Yes' if r.feasible_95 else 'No'} |")
    lines += ["","## Part B — Software vs. hardware cases","","| Case | Policy | Pads | Rated kW | Regime | Completion mean ± SD | Censored wait s mean ± SD | Urgent on-time mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD |","|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    for _,r in swhw.iterrows():
        lines.append(f"| {r.case} | {r.policy} | {int(r.num_pads)} | {r.nominal_power_kw:.1f} | {r.alignment_regime} | {r.completion_rate_mean:.3f} ± {r.completion_rate_sd:.3f} | {r.mean_censored_waiting_delay_s_mean:.1f} ± {r.mean_censored_waiting_delay_s_sd:.1f} | {r.urgent_on_time_rate_mean:.3f} ± {r.urgent_on_time_rate_sd:.3f} | {r.pad_utilization_mean:.3f} ± {r.pad_utilization_sd:.3f} | {r.min_soc_mean:.3f} ± {r.min_soc_sd:.3f} | {r.mean_terminal_soc_mean:.3f} ± {r.mean_terminal_soc_sd:.3f} |")
    lines += ["","## Paired comparisons vs H0_Baseline","","Differences are candidate minus baseline, paired by seed. `p_value_bh` is BH-adjusted across all case × KPI tests.","","| Case | KPI | Mean paired diff | 95% CI | p | BH-adjusted p |","|---|---|---:|---:|---:|---:|"]
    for _,r in paired.iterrows():
        lines.append(f"| {r.case} | {r.metric} | {r.mean_diff:.6g} | [{r.ci_low:.6g}, {r.ci_high:.6g}] | {r.p_value:.4g} | {r.p_value_bh:.4g} |")
    lines += ["","All individual runs were checked for energy conservation (`<1e-6 kWh`) and pad utilization in `[0,1]`."]
    return "\n".join(lines)

def run_experiment(config_path="configs/exp3_sizing_swhw.yaml",output_dir="results/pilot_exp3",seeds=None):
    cfg=yaml.safe_load(Path(config_path).read_text(encoding="utf-8")); base=yaml.safe_load(Path(cfg["base_config"]).read_text(encoding="utf-8")); pilot=cfg["pilot"]
    seed_list=list(seeds if seeds is not None else pilot["seeds"]); out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    sizing_raw=[]
    grid=itertools.product(pilot["alignment_regimes"],cfg["sizing"]["num_pads"],cfg["sizing"]["nominal_power_kw"],seed_list)
    for regime,pads,power,seed in grid:
        c=_set_case(base,pads,power,regime); rho_mean,rho_eff=_rho(c)
        scenario=_generator(c,seed,regime,True).generate(pilot.get("charging_opportunities",10000)); result=DESEngine(c).run(C3LowSOCPolicy(),scenario)
        if abs(result.energy_balance_error_kwh)>=1e-6 or not 0<=result.pad_utilization<=1: raise AssertionError("sizing run violated energy/pad invariant")
        sizing_raw.append({"alignment_regime":regime,"num_pads":int(pads),"nominal_power_kw":float(power),"policy":"C3","seed":int(seed),"rho_mean":rho_mean,"rho_eff":rho_eff,**{k:getattr(result,k) for k in result.__dataclass_fields__}})
    sizing_df=pd.DataFrame(sizing_raw); sizing_summary=_summarize_cells(sizing_df,["alignment_regime","num_pads","nominal_power_kw"],True)
    sizing_df.to_csv(out/"sizing_raw.csv",index=False); sizing_summary.to_csv(out/"sizing_summary.csv",index=False)
    swhw_raw=[]
    for case in cfg["swhw_cases"]:
        for seed in seed_list:
            c=_set_case(base,case["num_pads"],case["nominal_power_kw"],case["alignment_regime"]); rho_mean,rho_eff=_rho(c)
            result,policy=_run_one(c,seed,case["policy"])
            swhw_raw.append({"case":case["case"],"policy":case["policy"],"num_pads":int(case["num_pads"]),"nominal_power_kw":float(case["nominal_power_kw"]),"alignment_regime":case["alignment_regime"],"wpt_mode":"variable_noisy","seed":int(seed),"rho_mean":rho_mean,"rho_eff":rho_eff,"fallback_count":int(getattr(policy,"fallback_count",0)),**{k:getattr(result,k) for k in result.__dataclass_fields__}})
    swhw_df=pd.DataFrame(swhw_raw); swhw_summary=_summarize_cells(swhw_df,["case","policy","num_pads","nominal_power_kw","alignment_regime"])
    paired=_paired_stats(swhw_df)
    swhw_df.to_csv(out/"swhw_raw.csv",index=False); swhw_summary.to_csv(out/"swhw_summary.csv",index=False); paired.to_csv(out/"swhw_paired_stats.csv",index=False)
    report=_summary_md(sizing_summary,swhw_summary,paired,seed_list); (out/"summary.md").write_text(report+"\n",encoding="utf-8"); print(report)
    return sizing_df,sizing_summary,swhw_df,swhw_summary,paired

def _parse_seeds(values):
    if not values:return None
    return [int(piece) for item in values for piece in item.split(",") if piece.strip()]

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--config",default="configs/exp3_sizing_swhw.yaml"); parser.add_argument("--output",default="results/pilot_exp3"); parser.add_argument("--seeds",nargs="+",default=None,help="seed integers, optionally comma-separated")
    args=parser.parse_args(); run_experiment(args.config,args.output,_parse_seeds(args.seeds))
