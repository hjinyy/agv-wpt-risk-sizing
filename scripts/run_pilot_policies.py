from __future__ import annotations
import argparse, itertools, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import yaml
import pandas as pd
from src.policies import (C1ThresholdPolicy,C2IdleFCFSPolicy,C3LowSOCPolicy,C4MeanPolicy,C4RiskPolicy,C5MILPPolicy)
from src.sim.engine import DESEngine
from scripts.run_pilot_variability import _generator
from scripts.profile_paths import resolve_experiment_paths, validate_config_output

def make_policy(name, base):
    charging=base.get("charging", {})
    minimum=float(charging.get("opportunity_min_duration_s",60.0))
    maximum=float(charging.get("opportunity_max_duration_s",300.0))
    if name == "C1": return C1ThresholdPolicy()
    if name == "C2": return C2IdleFCFSPolicy()
    if name == "C3": return C3LowSOCPolicy()
    if name == "C4-Mean": return C4MeanPolicy(minimum,maximum)
    if name.startswith("C4-Risk-"):
        epsilon=float(name.rsplit("-",1)[1])
        supported=tuple(float(x) for x in charging.get("risk_epsilons",(0.05,0.10,0.20,0.50)))
        if not any(abs(epsilon-x)<1e-12 for x in supported):
            raise ValueError(f"{name} is not configured in charging.risk_epsilons={supported}")
        return C4RiskPolicy(epsilon,minimum,maximum)
    if name == "C5-MILP": return C5MILPPolicy(num_pads=base["wpt"]["num_pads"])
    raise KeyError(f"Unknown policy: {name}")

POLICY_FACTORIES={name:(lambda base, policy_name=name: make_policy(policy_name,base)) for name in (
    "C1","C2","C3","C4-Mean","C4-Risk-0.50","C4-Risk-0.20",
    "C4-Risk-0.10","C4-Risk-0.05","C5-MILP")}
METRICS=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","mean_terminal_soc","solver_mean_ms")

def build_summary(records):
    df=pd.DataFrame(records); rows=[]
    for (regime,policy),g in df.groupby(["regime","policy"],sort=True):
        row={"regime":regime,"policy":policy,"n":len(g)}
        for metric in METRICS:
            row[metric+"_mean"]=float(g[metric].mean())
            row[metric+"_sd"]=float(g[metric].std(ddof=1)) if len(g)>1 else 0.0
        row["fallback_count_mean"]=float(g["fallback_count"].mean())
        rows.append(row)
    return pd.DataFrame(rows)

def render_markdown(summary):
    lines=["# Step 4 — Risk-aware charging policy pilot","","Mean ± sample SD across pilot seeds. Percent-valued KPIs are displayed as percentages. Censored waiting delay averages over all tasks arriving before the horizon, assigning `horizon - arrival` to tasks not yet started. To enforce the requested conservative epsilon ordering even when a discrete lower-tail median exceeds its mean, C4-Risk caps its reference quantile at mean power; chosen quantum durations remain clipped to 60–300 s.","","## Results","","| Regime | Policy | Completion % | Censored wait s | Urgent on-time % | Pad util % | Min SOC % | Terminal SOC % | Solver mean ms | Fallbacks/run |","|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _,r in summary.iterrows():
        def fmt(metric,scale=1.): return f"{r[metric+'_mean']*scale:.2f} ± {r[metric+'_sd']*scale:.2f}"
        solver="-" if r.policy!="C5-MILP" else fmt("solver_mean_ms")
        lines.append(f"| {r.regime} | {r.policy} | {fmt('completion_rate',100)} | {fmt('mean_censored_waiting_delay_s')} | {fmt('urgent_on_time_rate',100)} | {fmt('pad_utilization',100)} | {fmt('min_soc',100)} | {fmt('mean_terminal_soc',100)} | {solver} | {r.fallback_count_mean:.2f} |")
    lines += ["","## Comparison to C4-Mean","","Deltas are policy mean minus C4-Mean in the same regime. Negative completion/censored delay indicates improvement; positive pad utilization means greater pad occupancy.",""]
    for regime,g in summary.groupby("regime",sort=True):
        mean=g[g.policy=="C4-Mean"].iloc[0]
        lines.append(f"### {regime}")
        for _,r in g.iterrows():
            if r.policy=="C4-Mean": continue
            deltas=[]
            for metric in ("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization"):
                d=float(r[metric+"_mean"]-mean[metric+"_mean"])
                scale=100 if metric in ("completion_rate","urgent_on_time_rate","pad_utilization") else 1
                unit="pp" if scale==100 else "s"
                deltas.append(f"{metric} {d*scale:+.2f} {unit}")
            lines.append(f"- {r.policy}: "+"; ".join(deltas))
        lines.append("")
    return "\n".join(lines)

def run_experiment(config_path="configs/exp2_risk_policies.yaml",output_dir="results/pilot_exp2",seeds=None):
    cfg=yaml.safe_load(Path(config_path).read_text(encoding="utf-8")); base_path=Path(cfg["base_config"]); base_path=base_path if base_path.is_absolute() else ROOT/base_path; base=yaml.safe_load(base_path.read_text(encoding="utf-8")); pilot=cfg["pilot"]
    out=validate_config_output(base,output_dir); out.mkdir(parents=True,exist_ok=True); engine=DESEngine(base); rows=[]
    seed_list=list(seeds if seeds is not None else pilot["seeds"])
    for regime,seed in itertools.product(pilot["regimes"],seed_list):
        scenario=_generator(base,seed,regime,True).generate(pilot.get("charging_opportunities",10000))
        for policy_name in pilot["policies"]:
            policy=POLICY_FACTORIES[policy_name](base); result=engine.run(policy,scenario)
            if abs(result.energy_balance_error_kwh)>=1e-6: raise AssertionError(f"energy balance failed: {regime}/{policy_name}/{seed}")
            if not 0<=result.pad_utilization<=1: raise AssertionError("pad utilization outside [0,1]")
            records={k:getattr(result,k) for k in result.__dataclass_fields__}
            fallback=int(getattr(policy,"fallback_count",0))
            rows.append({"regime":regime,"policy":policy_name,"seed":seed,"fallback_count":fallback,**records})
    raw=pd.DataFrame(rows); summary=build_summary(rows)
    raw.to_csv(out/"raw.csv",index=False); summary.to_csv(out/"summary.csv",index=False)
    report=render_markdown(summary); (out/"summary.md").write_text(report+"\n",encoding="utf-8"); print(report)
    return raw,summary

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--profile",choices=("baseline","agf_2a"),default="baseline")
    parser.add_argument("--config",default=None); parser.add_argument("--output",default=None)
    args=parser.parse_args(); config,output=resolve_experiment_paths(args.profile,"exp2",args.config,args.output)
    run_experiment(config,output)
