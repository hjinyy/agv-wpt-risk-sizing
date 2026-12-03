from __future__ import annotations
import argparse, copy, csv, gzip, hashlib, json, math, os, resource, subprocess, sys, time, uuid
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path
import multiprocessing as mp
import numpy as np
import pandas as pd
import psutil
import yaml

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
for var in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(var,"1")
FINAL_SEEDS=tuple(range(10007,10057))
PILOT_SEEDS=set(range(9000,9010))
FROZEN_SHA="6ae8c53ce79deccc143f788a4c9db50d1b76d80b"
ARCHIVE_BRANCH="archive/pre-final-50seed-6ae8c53"
AGF_FROZEN_BRANCH="archive/agf-2a-frozen"
AGF_BASE_SHA="ee4e60fcf3bf23e5ba5f3ff3e62b2ddcc60c4a46"
PROFILE_CONFIGS={
    "baseline": ("configs/exp1_variability.yaml","configs/exp2_risk_policies.yaml","configs/exp3_sizing_swhw.yaml"),
    "agf_2a": ("configs/agf_2a/exp1_variability.yaml","configs/agf_2a/exp2_risk_policies.yaml","configs/agf_2a/exp3_sizing_swhw.yaml"),
}
EXPECTED_PER_SEED={"exp1":36,"exp2":27,"exp3_sizing":60,"exp3_swhw":7}
EXPECTED_TOTAL=sum(EXPECTED_PER_SEED.values())
EXP1_METRICS=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization")
EXP2_METRICS=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","mean_terminal_soc")
from src.analysis.stats import paired_comparison,benjamini_hochberg
from src.analysis.plotting import generate_all_figures
from src.analysis.supplementary_figures import generate_additional_figures
from scripts.run_pilot_variability import _generator,_theory
from scripts.run_pilot_policies import POLICY_FACTORIES
from scripts.run_sizing_swhw import _set_case,_rho,_summarize_cells,_paired_stats,_summary_md as _pilot_exp3_md
from src.models.wpt import model_from_config
from src.policies import C1ThresholdPolicy,C2IdleFCFSPolicy,C3LowSOCPolicy
from src.sim.engine import DESEngine

POLICY_CLASSES={"C1":C1ThresholdPolicy,"C2":C2IdleFCFSPolicy,"C3":C3LowSOCPolicy}

def _now(): return datetime.now(timezone.utc).isoformat()
def _sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()
def _json_atomic(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+f".{os.getpid()}.{uuid.uuid4().hex}.tmp")
    with open(tmp,"w",encoding="utf-8") as f:
        json.dump(obj,f,indent=2,sort_keys=True,allow_nan=False); f.write("\n"); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,path)
def _git(*args): return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()
def _cgroup_path():
    try:
        for line in Path("/proc/self/cgroup").read_text().splitlines():
            if line.startswith("0::"):
                rel=line.split("::",1)[1].lstrip("/"); return Path("/sys/fs/cgroup")/rel
    except OSError: pass
    return Path("/sys/fs/cgroup")
def _cgroup_current():
    p=_cgroup_path()/"memory.current"
    try:return int(p.read_text().strip())
    except (OSError,ValueError):return None

def _load_yaml(rel): return yaml.safe_load((ROOT/rel).read_text(encoding="utf-8"))
def _profile_config_paths(profile):
    try: return PROFILE_CONFIGS[profile]
    except KeyError as exc: raise ValueError(f"unknown simulation profile: {profile}") from exc

def _validate_result(result,seed,key):
    err=float(result.energy_balance_error_kwh); util=float(result.pad_utilization)
    if not math.isfinite(err) or abs(err)>=1e-6: raise AssertionError(f"energy conservation failed seed={seed} key={key}: {err}")
    if not math.isfinite(util) or not 0.0<=util<=1.0: raise AssertionError(f"pad utilization failed seed={seed} key={key}: {util}")
    for name,value in result.__dict__.items():
        if isinstance(value,(float,np.floating)) and not math.isfinite(float(value)):
            raise AssertionError(f"nonfinite KPI seed={seed} key={key} field={name}")

def _result_row(result,policy_obj,seed,**tags):
    row={**tags,"seed":int(seed),**{k:getattr(result,k) for k in result.__dataclass_fields__}}
    calls=np.asarray(getattr(policy_obj,"solver_times_ms",[]),dtype=float)
    if calls.size and not np.all(np.isfinite(calls)): raise AssertionError("non-finite C5 solver timing")
    row.update({"fallback_count":int(getattr(policy_obj,"fallback_count",0)),"solver_call_count":int(calls.size),"solver_call_mean_ms":float(calls.mean()) if calls.size else 0.0,"solver_call_p95_ms":float(np.percentile(calls,95)) if calls.size else 0.0,"solver_call_times_ms_json":json.dumps(calls.tolist(),separators=(",",":"))})
    return row

def _append_jsonl(path,row):
    encoded=json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n"
    with open(path,"a",encoding="utf-8") as f:
        f.write(encoded); f.flush(); os.fsync(f.fileno())

def _worker_one_seed(seed,part_path,attempt_path,profile="baseline"):
    started=time.monotonic(); part_path=Path(part_path); attempt_path=Path(attempt_path)
    part_path.parent.mkdir(parents=True,exist_ok=True)
    _json_atomic(attempt_path,{"seed":seed,"status":"STARTED","started_at_utc":_now(),"pid":os.getpid()})
    if part_path.exists(): raise RuntimeError(f"refusing to overwrite existing raw part {part_path}")
    exp1=[]; exp2=[]; sizing=[]; swhw=[]
    try:
        cfg1_path,cfg2_path,cfg3_path=_profile_config_paths(profile)
        cfg1=_load_yaml(cfg1_path); base1=_load_yaml(cfg1["base_config"]); p1=base1["wpt"]
        model1=model_from_config(p1)
        for regime in cfg1["pilot"]["regimes"]:
            dist=model1.get_realized_distribution(regime,True); matched=(model1.mean_power_kw(dist),model1.effective_usable_eta(dist))
            for pname in cfg1["pilot"]["policies"]:
                for mode in cfg1["pilot"]["wpt_modes"]:
                    noisy=mode!="variable_perfect"; gen=_generator(base1,seed,regime,noisy)
                    override=(model1.power_kw[0],model1.eta[0]) if mode=="aligned_constant" else matched if mode=="mean_matched_constant" else None
                    scenario=gen.generate(cfg1["pilot"].get("charging_opportunities",10000),constant_override=override)
                    policy=POLICY_CLASSES[pname](); result=DESEngine(base1).run(policy,scenario)
                    key=f"exp1/{regime}/{pname}/{mode}"; _validate_result(result,seed,key)
                    rho_mean,rho_eff=_theory(base1,regime,mode)
                    exp1.append(_result_row(result,policy,seed,profile=profile,regime=regime,policy=pname,wpt_mode=mode,rho_mean=rho_mean,rho_eff=rho_eff))
                    _append_jsonl(part_path,{"experiment":"exp1","row":exp1[-1]})

        cfg2=_load_yaml(cfg2_path); base2=_load_yaml(cfg2["base_config"])
        for regime in cfg2["pilot"]["regimes"]:
            scenario=_generator(base2,seed,regime,True).generate(cfg2["pilot"].get("charging_opportunities",10000))
            for pname in cfg2["pilot"]["policies"]:
                policy=POLICY_FACTORIES[pname](base2); result=DESEngine(base2).run(policy,scenario)
                key=f"exp2/{regime}/{pname}"; _validate_result(result,seed,key)
                exp2.append(_result_row(result,policy,seed,profile=profile,regime=regime,policy=pname,wpt_mode="variable_noisy"))
                _append_jsonl(part_path,{"experiment":"exp2","row":exp2[-1]})

        cfg3=_load_yaml(cfg3_path); base3=_load_yaml(cfg3["base_config"]); pilot3=cfg3["pilot"]
        for regime in pilot3["alignment_regimes"]:
            for pads in cfg3["sizing"]["num_pads"]:
                for power in cfg3["sizing"]["nominal_power_kw"]:
                    case=_set_case(base3,pads,power,regime); rho_mean,rho_eff=_rho(case)
                    scenario=_generator(case,seed,regime,True).generate(pilot3.get("charging_opportunities",10000))
                    policy=C3LowSOCPolicy(); result=DESEngine(case).run(policy,scenario)
                    key=f"exp3/sizing/{regime}/pads={pads}/power={power}"; _validate_result(result,seed,key)
                    row=_result_row(result,policy,seed,profile=profile,alignment_regime=regime,num_pads=int(pads),nominal_power_kw=float(power),policy_name="C3",rho_mean=rho_mean,rho_eff=rho_eff)
                    row["feasible_seed"]=bool(result.completion_rate>=.95 and result.min_soc>=.15 and result.soc_min_violation_count==0)
                    sizing.append(row); _append_jsonl(part_path,{"experiment":"exp3_sizing","row":row})
        for case_cfg in cfg3["swhw_cases"]:
            case=_set_case(base3,case_cfg["num_pads"],case_cfg["nominal_power_kw"],case_cfg["alignment_regime"]); rho_mean,rho_eff=_rho(case)
            policy=POLICY_FACTORIES[case_cfg["policy"]](case); scenario=_generator(case,seed,case_cfg["alignment_regime"],True).generate(pilot3.get("charging_opportunities",10000))
            result=DESEngine(case).run(policy,scenario); key=f"exp3/swhw/{case_cfg['case']}"; _validate_result(result,seed,key)
            row=_result_row(result,policy,seed,profile=profile,case=case_cfg["case"],policy=case_cfg["policy"],num_pads=int(case_cfg["num_pads"]),nominal_power_kw=float(case_cfg["nominal_power_kw"]),alignment_regime=case_cfg["alignment_regime"],wpt_mode="variable_noisy",rho_mean=rho_mean,rho_eff=rho_eff)
            swhw.append(row); _append_jsonl(part_path,{"experiment":"exp3_swhw","row":row})
        counts={"exp1":len(exp1),"exp2":len(exp2),"exp3_sizing":len(sizing),"exp3_swhw":len(swhw)}
        if counts!=EXPECTED_PER_SEED: raise AssertionError(f"seed {seed} produced unexpected cell counts: {counts}")
        return {"seed":int(seed),"counts":counts,"duration_s":time.monotonic()-started,"pid":os.getpid(),"peak_rss_bytes":int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)}
    except BaseException as exc:
        _json_atomic(attempt_path,{"seed":seed,"status":"FAILED_CONSUMPTION_UNCERTAIN","failed_at_utc":_now(),"pid":os.getpid(),"error":repr(exc),"part_path":str(part_path)})
        raise

def _read_jsonl(path):
    rows=[]
    with open(path,encoding="utf-8") as f:
        for lineno,line in enumerate(f,1):
            try: rows.append(json.loads(line))
            except Exception as exc: raise RuntimeError(f"malformed durable row {path}:{lineno}: {exc}") from exc
    return rows

def _read_part(root,seed):
    part=root/"raw/parts"/f"seed_{seed}.jsonl"; attempt=root/"attempts"/f"seed_{seed}.json"
    if not part.is_file() or not attempt.is_file(): raise RuntimeError(f"missing durable part/attempt for seed {seed}")
    a=json.loads(attempt.read_text(encoding="utf-8"))
    if a.get("status")!="COMPLETED": raise RuntimeError(f"seed {seed} is not completed ({a.get('status')}); unseen seeds cannot be replayed")
    parsed=_read_jsonl(part)
    counts={x:0 for x in EXPECTED_PER_SEED}
    aliases={"exp3_sizing":"exp3_sizing","exp3_swhw":"exp3_swhw"}
    for item in parsed:
        name=item.get("experiment")
        if name=="exp1": counts["exp1"]+=1
        elif name=="exp2": counts["exp2"]+=1
        elif name in aliases:counts[aliases[name]]+=1
        else:raise RuntimeError(f"unknown experiment row in seed {seed}: {name}")
    if counts!=EXPECTED_PER_SEED: raise RuntimeError(f"seed {seed} durable counts mismatch: {counts}")
    if a.get("row_count")!=EXPECTED_TOTAL: raise RuntimeError(f"seed {seed} attempt count mismatch")
    return parsed

def _write_raw_parts(root,seeds,workers,progress_path=None,profile="baseline"):
    root=Path(root); parts=root/"raw/parts"; attempts=root/"attempts"; parts.mkdir(parents=True,exist_ok=True); attempts.mkdir(parents=True,exist_ok=True)
    for seed in seeds:
        ap=attempts/f"seed_{seed}.json"; part=parts/f"seed_{seed}.jsonl"
        if ap.exists() or part.exists():
            _read_part(root,seed)
            print(f"already complete; using durable seed {seed} part (no simulation replay)",flush=True)
        else:_json_atomic(ap,{"seed":seed,"status":"QUEUED","queued_at_utc":_now()})
    pending=[]; reports=[]; telemetry={"workers_requested":workers,"max_live_children":0,"max_child_rss_bytes":0,"max_aggregate_child_rss_bytes":0,"parent_peak_rss_bytes":0,"cgroup_peak_bytes":0}
    proc=psutil.Process(); executor=None
    missing=[]
    for seed in seeds:
        if not (attempts/f"seed_{seed}.json").exists() or json.loads((attempts/f"seed_{seed}.json").read_text()).get("status")!="COMPLETED": missing.append(seed)
    if not missing:
        all_rows=[]
        for seed in seeds:all_rows.extend(_read_part(root,seed))
        return all_rows,reports,telemetry
    if workers<1:raise ValueError("workers must be >=1")
    print(f"Launching {len(missing)} not-yet-complete seed work units with {workers} worker(s)",flush=True)
    executor=ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context("spawn"),max_tasks_per_child=1)
    futures={}
    for seed in missing:
        fut=executor.submit(_worker_one_seed,seed,str(parts/f"seed_{seed}.jsonl"),str(attempts/f"seed_{seed}.json"),profile); futures[fut]=seed
    done_count=len(seeds)-len(missing); last_heartbeat=time.monotonic()
    try:
        while futures:
            children=proc.children(recursive=True); live=[c for c in children if c.is_running()]
            telemetry["max_live_children"]=max(telemetry["max_live_children"],len(live))
            rss=[c.memory_info().rss for c in live if c.is_running()]
            if rss:
                telemetry["max_child_rss_bytes"]=max(telemetry["max_child_rss_bytes"],max(rss))
                telemetry["max_aggregate_child_rss_bytes"]=max(telemetry["max_aggregate_child_rss_bytes"],sum(rss))
            telemetry["parent_peak_rss_bytes"]=max(telemetry["parent_peak_rss_bytes"],proc.memory_info().rss)
            cg=_cgroup_current()
            if cg is not None:telemetry["cgroup_peak_bytes"]=max(telemetry["cgroup_peak_bytes"],cg)
            completed,_=wait(tuple(futures),timeout=1.0,return_when=FIRST_COMPLETED)
            if not completed:
                if time.monotonic()-last_heartbeat>=300:
                    print(f"progress: {done_count}/{len(seeds)} seed units committed; live workers={len(live)}",flush=True); last_heartbeat=time.monotonic()
                continue
            for fut in completed:
                seed=futures.pop(fut); report=fut.result()
                parsed=_read_jsonl(parts/f"seed_{seed}.jsonl")
                counts={x:0 for x in EXPECTED_PER_SEED}
                for entry in parsed:
                    x=entry["experiment"]
                    counts["exp1" if x=="exp1" else "exp2" if x=="exp2" else x]+=1
                if counts!=EXPECTED_PER_SEED or len(parsed)!=EXPECTED_TOTAL:raise RuntimeError(f"persisted seed {seed} failed completeness validation: {counts}")
                report.update({"status":"COMPLETED","completed_at_utc":_now(),"row_count":len(parsed),"max_energy_balance_error_kwh":max(abs(x["row"]["energy_balance_error_kwh"]) for x in parsed),"pad_utilization_min":min(x["row"]["pad_utilization"] for x in parsed),"pad_utilization_max":max(x["row"]["pad_utilization"] for x in parsed)})
                _json_atomic(attempts/f"seed_{seed}.json",report); reports.append(report); done_count+=1
                print(f"committed seed {seed}: {done_count}/{len(seeds)} ({report['duration_s']:.1f}s; pid={report['pid']})",flush=True)
                if progress_path:_json_atomic(progress_path,{"updated_at_utc":_now(),"completed_seeds":done_count,"total_seeds":len(seeds),"recent_seed":seed,"telemetry":telemetry})
    except BaseException:
        if hasattr(executor,"terminate_workers"):executor.terminate_workers()
        else:executor.shutdown(wait=True,cancel_futures=True)
        raise
    else:executor.shutdown(wait=True)
    all_rows=[]
    for seed in seeds:all_rows.extend(_read_part(root,seed))
    return all_rows,reports,telemetry

def _records_by_exp(parsed):
    out={"exp1":[],"exp2":[],"exp3_sizing":[],"exp3_swhw":[]}
    for entry in parsed:out[entry["experiment"]].append(entry["row"])
    return out

def _exp1_summary(df):
    metrics=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","mean_terminal_soc","charging_abort_count")
    rows=[]
    for (regime,policy,mode),g in df.groupby(["regime","policy","wpt_mode"],sort=True):
        row={"regime":regime,"policy":policy,"wpt_mode":mode,"rho_mean":float(g.rho_mean.iloc[0]),"rho_eff":float(g.rho_eff.iloc[0]),"n":int(len(g))}
        for m in metrics:row[m+"_mean"]=float(g[m].mean());row[m+"_sd"]=float(g[m].std(ddof=1)) if len(g)>1 else 0.0
        rows.append(row)
    return pd.DataFrame(rows)

def _exp1_stats(df):
    rows=[]
    for (regime,policy),g in df.groupby(["regime","policy"],sort=True):
        pivot=g.pivot(index="seed",columns="wpt_mode")
        for metric in EXP1_METRICS:
            stat=paired_comparison(pivot[metric]["variable_noisy"].to_numpy(),pivot[metric]["mean_matched_constant"].to_numpy())
            rows.append({"regime":regime,"policy":policy,"contrast":"variable_noisy - mean_matched_constant","metric":metric,**stat})
    q=benjamini_hochberg([r["p_value"] for r in rows])
    for r,v in zip(rows,q):r["p_value_bh"]=v
    return pd.DataFrame(rows)

def _exp2_summary(df):
    metrics=("completion_rate","mean_censored_waiting_delay_s","urgent_on_time_rate","pad_utilization","min_soc","mean_terminal_soc")
    rows=[]
    for (regime,policy),g in df.groupby(["regime","policy"],sort=True):
        row={"regime":regime,"policy":policy,"n":int(len(g))}
        for m in metrics:row[m+"_mean"]=float(g[m].mean());row[m+"_sd"]=float(g[m].std(ddof=1)) if len(g)>1 else 0.0
        row["soc_min_violation_count_total"]=int(g.soc_min_violation_count.sum());row["low_soc_stop_count_total"]=int(g.low_soc_stop_count.sum())
        row["fallback_count_total"]=int(g.fallback_count.sum());row["solver_call_count_total"]=int(g.solver_call_count.sum())
        rows.append(row)
    return pd.DataFrame(rows)

def _exp2_stats(df):
    rows=[]
    for regime,g in df.groupby("regime",sort=True):
        baseline=g[g.policy=="C4-Mean"].set_index("seed")
        for policy in sorted(set(g.policy)-{"C4-Mean"}):
            cand=g[g.policy==policy].set_index("seed")
            for metric in EXP2_METRICS:
                stat=paired_comparison(cand.loc[baseline.index,metric].to_numpy(),baseline[metric].to_numpy())
                rows.append({"regime":regime,"candidate":policy,"reference":"C4-Mean","contrast":f"{policy} - C4-Mean","metric":metric,**stat})
        c4=g[g.policy=="C4-Risk-0.05"].set_index("seed"); c5=g[g.policy=="C5-MILP"].set_index("seed")
        for metric in EXP2_METRICS:
            stat=paired_comparison(c4.loc[c5.index,metric].to_numpy(),c5[metric].to_numpy())
            rows.append({"regime":regime,"candidate":"C4-Risk-0.05","reference":"C5-MILP","contrast":"C4-Risk-0.05 - C5-MILP","metric":metric,**stat})
    q=benjamini_hochberg([r["p_value"] for r in rows])
    for r,v in zip(rows,q):r["p_value_bh"]=v
    return pd.DataFrame(rows)

def _exp3_summary(sizing_raw,swhw_raw):
    sizing=_summarize_cells(sizing_raw,["alignment_regime","num_pads","nominal_power_kw"],True)
    feasibility=sizing_raw.groupby(["alignment_regime","num_pads","nominal_power_kw"],sort=True).feasible_seed.agg(["sum","count"] ).reset_index()
    feasibility=feasibility.rename(columns={"sum":"feasible_seed_count","count":"seed_count"})
    feasibility["feasible_seed_fraction"]=feasibility.feasible_seed_count/feasibility.seed_count
    sizing=sizing.merge(feasibility,on=["alignment_regime","num_pads","nominal_power_kw"],validate="one_to_one")
    swhw=_summarize_cells(swhw_raw,["case","policy","num_pads","nominal_power_kw","alignment_regime"])
    stats=_paired_stats(swhw_raw)
    return sizing,swhw,stats

def _fmt(mean,sd,digits=3):return f"{mean:.{digits}f} ± {sd:.{digits}f}"
def _write_exp1_md(summary,stats,path):
    lines=["# Exp1 — WPT variability (50-seed CRN replications)","","Comparison uses common random numbers per seed. Rates/utilization/SOC remain fractions; delays are seconds.","","## Summary","","| Regime | Policy | WPT mode | ρ_mean | ρ_eff | Completion mean ± SD | Censored wait s mean ± SD | Urgent on-time mean ± SD | Pad utilization mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD |","|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summary.itertuples():lines.append(f"| {r.regime} | {r.policy} | {r.wpt_mode} | {r.rho_mean:.3f} | {r.rho_eff:.3f} | {_fmt(r.completion_rate_mean,r.completion_rate_sd)} | {_fmt(r.mean_censored_waiting_delay_s_mean,r.mean_censored_waiting_delay_s_sd,1)} | {_fmt(r.urgent_on_time_rate_mean,r.urgent_on_time_rate_sd)} | {_fmt(r.pad_utilization_mean,r.pad_utilization_sd)} | {_fmt(r.min_soc_mean,r.min_soc_sd)} | {_fmt(r.mean_terminal_soc_mean,r.mean_terminal_soc_sd)} |")
    lines += ["","## Paired effect: variable_noisy − mean_matched_constant","","BH correction is across all regime × policy × KPI tests.","","| Regime | Policy | KPI | Mean difference | 95% CI | p | BH-adjusted p |","|---|---|---|---:|---:|---:|---:|"]
    for r in stats.itertuples():lines.append(f"| {r.regime} | {r.policy} | {r.metric} | {r.mean_diff:.6g} | [{r.ci_low:.6g}, {r.ci_high:.6g}] | {r.p_value:.4g} | {r.p_value_bh:.4g} |")
    Path(path).write_text("\n".join(lines)+"\n",encoding="utf-8")
def _write_exp2_md(summary,stats,raw,path):
    lines=["# Exp2 — Risk-aware policies and C5-MILP (50-seed CRN replications)","","All statistics are paired by seed within regime. Rates/SOC/utilization are fractions and delays are seconds.","","## Summary","","| Regime | Policy | Completion mean ± SD | Censored wait s mean ± SD | Urgent on-time mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD | Fallbacks | Solver calls |","|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summary.itertuples():lines.append(f"| {r.regime} | {r.policy} | {_fmt(r.completion_rate_mean,r.completion_rate_sd)} | {_fmt(r.mean_censored_waiting_delay_s_mean,r.mean_censored_waiting_delay_s_sd,1)} | {_fmt(r.urgent_on_time_rate_mean,r.urgent_on_time_rate_sd)} | {_fmt(r.pad_utilization_mean,r.pad_utilization_sd)} | {_fmt(r.min_soc_mean,r.min_soc_sd)} | {_fmt(r.mean_terminal_soc_mean,r.mean_terminal_soc_sd)} | {r.fallback_count_total} | {r.solver_call_count_total} |")
    c5=raw[raw.policy=="C5-MILP"]; all_calls=[]
    for val in c5.solver_call_times_ms_json:all_calls.extend(json.loads(val))
    lines += ["","## C5-MILP solver time and fallback summary","",f"- Solver calls: {len(all_calls)}; call-time mean: {float(np.mean(all_calls)):.6g} ms; call-time P95: {float(np.percentile(all_calls,95)):.6g} ms; maximum: {float(np.max(all_calls)):.6g} ms.",f"- Total fallback count across all C5-MILP replications: {int(c5.fallback_count.sum())}.","","## Paired statistics","","All policies versus C4-Mean; additionally C4-Risk-0.05 versus C5-MILP. BH correction is across every comparison and KPI in this table.","","| Regime | Contrast | KPI | Mean difference | 95% CI | p | BH-adjusted p |","|---|---|---|---:|---:|---:|---:|"]
    for r in stats.itertuples():lines.append(f"| {r.regime} | {r.contrast} | {r.metric} | {r.mean_diff:.6g} | [{r.ci_low:.6g}, {r.ci_high:.6g}] | {r.p_value:.4g} | {r.p_value_bh:.4g} |")
    Path(path).write_text("\n".join(lines)+"\n",encoding="utf-8")
def _write_exp3_md(sizing,swhw,paired,path):
    lines=["# Exp3 — Infrastructure sizing and software/hardware (50-seed CRN replications)","","Rates and utilization are fractions; waiting delay is seconds. Feasible-seed fraction counts replications with completion ≥0.95, min SOC ≥0.15, and no SOC-min violations.","","## Part A — Sizing","","| Regime | Pads | Rated kW | ρ_mean | ρ_eff | Completion mean ± SD | Censored wait s mean ± SD | Urgent rate mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD | Feasible seed fraction | Feasible seeds / 50 |","|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in sizing.itertuples():lines.append(f"| {r.alignment_regime} | {int(r.num_pads)} | {r.nominal_power_kw:.1f} | {r.rho_mean:.3f} | {r.rho_eff:.3f} | {_fmt(r.completion_rate_mean,r.completion_rate_sd)} | {_fmt(r.mean_censored_waiting_delay_s_mean,r.mean_censored_waiting_delay_s_sd,1)} | {_fmt(r.urgent_on_time_rate_mean,r.urgent_on_time_rate_sd)} | {_fmt(r.pad_utilization_mean,r.pad_utilization_sd)} | {_fmt(r.min_soc_mean,r.min_soc_sd)} | {_fmt(r.mean_terminal_soc_mean,r.mean_terminal_soc_sd)} | {r.feasible_seed_fraction:.3f} | {int(r.feasible_seed_count)}/{int(r.seed_count)} |")
    lines += ["","## Part B — SW/HW cases","","| Case | Policy | Pads | Rated kW | Regime | Completion mean ± SD | Censored wait s mean ± SD | Urgent rate mean ± SD | Pad util mean ± SD | Min SOC mean ± SD | Terminal SOC mean ± SD |","|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    for r in swhw.itertuples():lines.append(f"| {r.case} | {r.policy} | {int(r.num_pads)} | {r.nominal_power_kw:.1f} | {r.alignment_regime} | {_fmt(r.completion_rate_mean,r.completion_rate_sd)} | {_fmt(r.mean_censored_waiting_delay_s_mean,r.mean_censored_waiting_delay_s_sd,1)} | {_fmt(r.urgent_on_time_rate_mean,r.urgent_on_time_rate_sd)} | {_fmt(r.pad_utilization_mean,r.pad_utilization_sd)} | {_fmt(r.min_soc_mean,r.min_soc_sd)} | {_fmt(r.mean_terminal_soc_mean,r.mean_terminal_soc_sd)} |")
    lines += ["","## Paired comparisons vs H0_Baseline","","Differences are candidate minus baseline, paired by seed; BH correction covers all case × KPI tests.","","| Case | KPI | Mean difference | 95% CI | p | BH-adjusted p |","|---|---|---:|---:|---:|---:|"]
    for r in paired.itertuples():lines.append(f"| {r.case} | {r.metric} | {r.mean_diff:.6g} | [{r.ci_low:.6g}, {r.ci_high:.6g}] | {r.p_value:.4g} | {r.p_value_bh:.4g} |")
    Path(path).write_text("\n".join(lines)+"\n",encoding="utf-8")

def _atomic_csv(df,path):
    path=Path(path); tmp=path.with_name(path.name+f".{os.getpid()}.tmp")
    df.to_csv(tmp,index=False); os.replace(tmp,path)
def _validate_sets(raw1,raw2,sizing,swhw,seeds):
    if len(raw1)!=1800 or len(raw2)!=1350 or len(sizing)!=3000 or len(swhw)!=350:raise RuntimeError("final raw row counts do not match planned 1800/1350/3000/350")
    for df in (raw1,raw2,sizing,swhw):
        if set(df.seed.astype(int))!=set(seeds):raise RuntimeError("raw seed set differs from frozen final seed block")
        if df.duplicated([c for c in df.columns if c not in {"solver_call_times_ms_json"}]).any():raise RuntimeError("duplicate raw run row")
    if raw1.groupby(["regime","policy","wpt_mode"]).size().ne(50).any():raise RuntimeError("exp1 incomplete cell counts")
    if raw2.groupby(["regime","policy"]).size().ne(50).any():raise RuntimeError("exp2 incomplete cell counts")
    if sizing.groupby(["alignment_regime","num_pads","nominal_power_kw"]).size().ne(50).any():raise RuntimeError("exp3 sizing incomplete cell counts")
    if swhw.groupby("case").size().ne(50).any():raise RuntimeError("exp3 SWHW incomplete cell counts")
    for df in (raw1,raw2,sizing,swhw):
        if (df.energy_balance_error_kwh.abs()>=1e-6).any() or (~np.isfinite(df.energy_balance_error_kwh)).any():raise RuntimeError("raw data has invalid energy-conservation result")
        if ((df.pad_utilization<0)|(df.pad_utilization>1)|(~np.isfinite(df.pad_utilization))).any():raise RuntimeError("raw data has invalid pad utilization")

def _finalize(root,seeds,manifest):
    root=Path(root); parsed=[]
    for seed in seeds:parsed.extend(_read_part(root,seed))
    records=_records_by_exp(parsed)
    raw1=pd.DataFrame(records["exp1"]);raw2=pd.DataFrame(records["exp2"]);sizing_raw=pd.DataFrame(records["exp3_sizing"]);swhw_raw=pd.DataFrame(records["exp3_swhw"])
    _validate_sets(raw1,raw2,sizing_raw,swhw_raw,seeds)
    exp1=_exp1_summary(raw1); exp1stats=_exp1_stats(raw1)
    exp2=_exp2_summary(raw2); exp2stats=_exp2_stats(raw2)
    sizing,swhw,swhwstats=_exp3_summary(sizing_raw,swhw_raw)
    out=root
    for sub in ("exp1","exp2","exp3","figures"): (out/sub).mkdir(parents=True,exist_ok=True)
    _atomic_csv(raw1,out/"exp1/raw.csv");_atomic_csv(exp1,out/"exp1/summary.csv");_atomic_csv(exp1stats,out/"exp1/paired_stats.csv")
    _atomic_csv(raw2,out/"exp2/raw.csv");_atomic_csv(exp2,out/"exp2/summary.csv");_atomic_csv(exp2stats,out/"exp2/paired_stats.csv")
    _atomic_csv(sizing_raw,out/"exp3/sizing_raw.csv");_atomic_csv(sizing,out/"exp3/sizing_summary.csv");_atomic_csv(swhw_raw,out/"exp3/swhw_raw.csv");_atomic_csv(swhw,out/"exp3/swhw_summary.csv");_atomic_csv(swhwstats,out/"exp3/swhw_paired_stats.csv")
    _write_exp1_md(exp1,exp1stats,out/"exp1/summary.md");_write_exp2_md(exp2,exp2stats,raw2,out/"exp2/summary.md");_write_exp3_md(sizing,swhw,swhwstats,out/"exp3/summary.md")
    figs=generate_all_figures(out/"exp1/summary.csv",out/"exp2/summary.csv",out/"exp3/sizing_summary.csv",out/"exp3/swhw_summary.csv",out/"figures")
    for f in figs:
        if not f.is_file() or f.stat().st_size==0:raise RuntimeError(f"missing/empty figure {f}")
    all_raw=pd.concat([raw1,raw2,sizing_raw,swhw_raw],ignore_index=True,sort=False)
    c5=raw2[raw2.policy=="C5-MILP"]
    c5_all=pd.concat([c5,swhw_raw[swhw_raw.policy=="C5-MILP"]],ignore_index=True)
    reports=[]
    for seed in seeds:reports.append(json.loads((root/f"attempts/seed_{seed}.json").read_text(encoding="utf-8")))
    solver_times=[float(x) for field in c5_all.solver_call_times_ms_json for x in json.loads(field)]
    worker_max=max((int(r["peak_rss_bytes"]) for r in reports),default=0)
    manifest.update({
        "status":"COMPLETED",
        "completed_at_utc":_now(),
        "duration_s":float(time.monotonic()-manifest["_timer_start"]),
        "run_counts":{"exp1":len(raw1),"exp2":len(raw2),"exp3_sizing":len(sizing_raw),"exp3_swhw":len(swhw_raw),"total":len(all_raw)},
        "max_abs_energy_balance_error_kwh":float(all_raw.energy_balance_error_kwh.abs().max()),
        "pad_utilization_min":float(all_raw.pad_utilization.min()),
        "pad_utilization_max":float(all_raw.pad_utilization.max()),
        "c5_fallback_count_total":int(c5_all.fallback_count.sum()),
        "c5_solver":{"call_count":int(c5_all.solver_call_count.sum()),"mean_call_ms":float(np.mean(solver_times)),"p95_call_ms":float(np.percentile(solver_times,95))},
        "seed_work_units_completed":len(reports),
        "workers":{"requested":manifest["execution"]["workers"],"max_live_children":manifest["execution"]["telemetry"].get("max_live_children",0),"max_worker_peak_rss_bytes":worker_max,"telemetry":manifest["execution"]["telemetry"]},
        "artifacts":{}
    })
    manifest.pop("_timer_start",None)
    for f in sorted(root.rglob("*")):
        if f.is_file() and f.name!="manifest.json":manifest["artifacts"][str(f.relative_to(root))]={"size_bytes":f.stat().st_size,"sha256":_sha256(f)}
    _json_atomic(root/"manifest.json",manifest)
    generate_additional_figures(root)
    from src.analysis.supplementary_figures import FIGURE_STORY_ORDER
    expected={f"{stem}.{ext}" for stem in FIGURE_STORY_ORDER for ext in ("png","pdf")}
    figure_dir=root/"figures"; actual={p.name for p in figure_dir.iterdir() if p.is_file()}
    if actual!=expected:raise RuntimeError(f"final figure set mismatch: unexpected={sorted(actual-expected)}, missing={sorted(expected-actual)}")
    figs=sorted((figure_dir/name for name in expected),key=lambda p:p.name)
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    return {"manifest":manifest,"figures":figs,"summary_paths":[out/"exp1/summary.md",out/"exp2/summary.md",out/"exp3/summary.md"]}

def _source_freeze(profile="baseline"):
    exp1,exp2,exp3=_profile_config_paths(profile)
    base_configs=sorted({_load_yaml(exp1)["base_config"],_load_yaml(exp2)["base_config"],_load_yaml(exp3)["base_config"]})
    configs=sorted(set((exp1,exp2,exp3,*base_configs)))
    code=["src/models/entities.py","src/models/scenario.py","src/models/wpt.py","src/policies/__init__.py","src/policies/base.py","src/policies/heuristics.py","src/policies/c4_risk.py","src/policies/c5_milp.py","src/sim/engine.py","src/sim/metrics.py"]
    tooling=["scripts/run_final_50seed.py","scripts/run_agf_2a_smoke.py","scripts/run_agf_2a_lambda_sweep.py","scripts/generate_agf_2a_figures.py","scripts/generate_figures.py","scripts/generate_additional_figures.py","scripts/profile_paths.py","scripts/run_pilot_variability.py","scripts/run_pilot_policies.py","scripts/run_sizing_swhw.py","src/analysis/stats.py","src/analysis/plotting.py","src/analysis/supplementary_figures.py"]
    data_paths=sorted({_load_yaml(_load_yaml(x)["base_config"])["wpt"]["data_path"] for x in (exp1,exp2,exp3)})
    return {"profile":profile,"config_sha256":{p:_sha256(ROOT/p) for p in configs},"frozen_model_code_sha256":{p:_sha256(ROOT/p) for p in code},"runner_and_analysis_sha256":{p:_sha256(ROOT/p) for p in tooling},"input_data_sha256":{p:_sha256(ROOT/p) for p in data_paths}}


def _check_preconditions(root,profile="baseline",require_clean=True):
    if profile not in PROFILE_CONFIGS:raise RuntimeError(f"unknown profile {profile}")
    if set(FINAL_SEEDS)&PILOT_SEEDS:raise RuntimeError("final seeds overlap pilot block")
    if tuple(sorted(FINAL_SEEDS))!=tuple(range(10007,10057)):raise RuntimeError("unexpected final seed block")
    if require_clean and _git("status","--porcelain"):raise RuntimeError("working tree must be clean before final evaluation")
    if profile=="baseline":
        anchor=FROZEN_SHA; archive_branch=ARCHIVE_BRANCH
        ancestor=subprocess.run(["git","merge-base","--is-ancestor",anchor,"HEAD"],cwd=ROOT)
        if ancestor.returncode:raise RuntimeError("current HEAD does not descend from the frozen Step 5 commit")
        if _git("rev-parse",archive_branch)!=anchor:raise RuntimeError("archive branch SHA does not match frozen Step 5 commit")
        protected=["results/final_50seed","results/figures","results/pilot_exp1","results/pilot_exp2","results/pilot_exp3"]
        if Path(root).exists():raise RuntimeError(f"final output root already exists; refusing to overwrite/replay unseen seeds: {root}")
    else:
        if _git("branch","--show-current")!="feat/agf-option2a-reanchor":raise RuntimeError("AGF 2-A full run is restricted to feat/agf-option2a-reanchor")
        archive_branch=AGF_FROZEN_BRANCH
        anchor=_git("rev-parse",archive_branch)
        if subprocess.run(["git","merge-base","--is-ancestor",anchor,"HEAD"],cwd=ROOT).returncode:raise RuntimeError("AGF HEAD does not descend from the frozen Option 2-A archive commit")
        protected=["results/final_50seed","results/figures","results/pilot_exp1","results/pilot_exp2","results/pilot_exp3"]
        changed=subprocess.check_output(["git","diff","--name-only",AGF_BASE_SHA,"HEAD","--",*protected],cwd=ROOT,text=True).strip()
        if changed:raise RuntimeError("protected baseline/pilot files changed in the AGF branch: "+changed)
        root=Path(root)
        smoke=root/"smoke_sweep_lambda"
        if not smoke.is_dir():raise RuntimeError("AGF 2-A full run requires the completed lambda calibration sweep")
        sm=json.loads((smoke/"manifest.json").read_text(encoding="utf-8"))
        expected_smoke_cases=[{"num_pads":1,"policy":"C1"},{"num_pads":1,"policy":"C3"},{"num_pads":1,"policy":"C4-Risk-0.05"},{"num_pads":2,"policy":"C3"}]
        provenance=sm.get("seed_provenance",{})
        if sm.get("status")!="COMPLETED" or sm.get("profile")!="agf_2a" or provenance.get("seeds")!=[10007,10008,10009] or provenance.get("explicitly_reused_for_user_requested_lambda_calibration") is not True or sm.get("arrival_rates_per_hour")!=[50.0,55.0,60.0] or sm.get("run_cases")!=expected_smoke_cases or sm.get("expected_rows")!=36 or sm.get("completed_rows")!=36 or sm.get("attempt_status_counts")!={"COMPLETED":36}:raise RuntimeError("AGF lambda calibration sweep is incomplete or does not match the requested seed/case matrix")
        for artifact in ("raw.csv","summary.csv"):
            artifact_path=smoke/artifact
            if not artifact_path.is_file() or sm.get(artifact.replace(".csv","_sha256"))!=_sha256(artifact_path):raise RuntimeError(f"AGF lambda sweep artifact missing or hash mismatch: {artifact}")
        with (smoke/"summary.csv").open(newline="",encoding="utf-8") as stream:
            selected_rows=[row for row in csv.DictReader(stream) if float(row["arrival_rate_per_hour"])==60.0]
        selected_cases={(int(row["num_pads"]),str(row["policy"])) for row in selected_rows}
        if selected_cases!={(1,"C1"),(1,"C3"),(1,"C4-Risk-0.05"),(2,"C3")} or len(selected_rows)!=4 or any(int(row["n"])!=3 for row in selected_rows):raise RuntimeError("lambda-60 calibration results do not contain the exact requested cells/seed counts")
        exp1,_,_=_profile_config_paths(profile)
        base_config=_load_yaml(_load_yaml(exp1)["base_config"])
        if float(base_config["workload"]["arrival_rate_per_hour"])!=60.0:raise RuntimeError("agf_2a base config is not locked to lambda=60 tasks/hour")
        extra=sorted(p.name for p in root.iterdir() if p.name not in {"smoke_test","smoke_test_lambda40","smoke_test_lambda60","smoke_sweep_lambda","pilots"})
        if extra:raise RuntimeError(f"AGF result root contains unexpected pre-existing files: {extra}")
    anchor_files=list(_profile_config_paths(profile))
    base_configs=sorted({_load_yaml(p)["base_config"] for p in anchor_files})
    anchor_files+=base_configs+["src/models/entities.py","src/models/scenario.py","src/models/wpt.py","src/policies/base.py","src/policies/heuristics.py","src/policies/c4_risk.py","src/policies/c5_milp.py","src/sim/engine.py","src/sim/metrics.py"]
    if profile=="baseline":
        anchor_files+= ["configs/base.yaml","configs/exp1_variability.yaml","configs/exp2_risk_policies.yaml","configs/exp3_sizing_swhw.yaml"]
        changed=subprocess.check_output(["git","diff","--name-only",FROZEN_SHA,"HEAD","--",*anchor_files],cwd=ROOT,text=True).strip()
        if changed:raise RuntimeError("frozen model/config files changed after Step 5: "+changed)
    exp_configs=_profile_config_paths(profile)
    exact=[]
    for cfgname in exp_configs:
        seed_vals=_load_yaml(cfgname).get("pilot",{}).get("seeds",[])
        if any(int(s) in FINAL_SEEDS for s in seed_vals):exact.append(cfgname)
    if exact:raise RuntimeError("final seeds appear in pilot configs: "+", ".join(exact))
    pilot_files=("results/pilot_exp1/raw.csv","results/pilot_exp2/raw.csv","results/pilot_exp3/sizing_raw.csv","results/pilot_exp3/swhw_raw.csv")
    audit={}
    for rel in pilot_files:
        f=ROOT/rel
        if f.is_file():
            seed_col=pd.read_csv(f,usecols=["seed"])["seed"].astype(int)
            overlap=sorted(set(seed_col)&set(FINAL_SEEDS))
            if overlap:raise RuntimeError(f"final seed block already appears in pilot raw data {rel}: {overlap}")
            values=seed_col.to_numpy(dtype=int)
            audit[rel]={"rows":int(len(values)),"seed_min":int(np.min(values)),"seed_max":int(np.max(values)),"final_overlap":overlap}
    remote=subprocess.check_output(["git","ls-remote","origin",f"refs/heads/{archive_branch}"],cwd=ROOT,text=True).strip().split()
    if not remote or remote[0]!=anchor:raise RuntimeError("remote archive branch missing or SHA mismatch")
    disk_free=shutil_disk_free(ROOT)
    if disk_free<2*1024**3:raise RuntimeError(f"insufficient free disk for final batch: {disk_free} bytes")
    if psutil.virtual_memory().available<2*1024**3:raise RuntimeError("insufficient available memory for isolated two-worker execution")
    freeze=_source_freeze(profile);freeze["pilot_seed_disjointness_audit"]=audit
    freeze["baseline_protection"]={rel:_git("rev-parse",f"{AGF_BASE_SHA}:{rel}") for rel in protected if Path(rel).exists()}
    freeze["seed_block_reuse"]="same CRN block 10007-10056 is intentionally reused from the previous domain run; do not label as unseen"
    return freeze


def _preflight(temp_root,workers=2,profile="baseline"):
    # Test-only seeds are disjoint from every pilot/final seed block.
    seeds=(8123457,8123458); root=Path(temp_root)
    serial=root/"serial"; parallel=root/"parallel"; partial=root/"incomplete"
    serial.mkdir(parents=True);parallel.mkdir(parents=True);partial.mkdir(parents=True)
    serial_rows,_,serial_tel=_write_raw_parts(serial,seeds,1,profile=profile)
    # Exercise complete-part reuse: this must return persisted rows without any simulator calls.
    serial_again,_,_=_write_raw_parts(serial,seeds,1,profile=profile)
    if len(serial_rows)!=len(serial_again) or serial_rows!=serial_again:raise RuntimeError("persistence/reuse preflight mismatch")
    parallel_rows,_,parallel_tel=_write_raw_parts(parallel,seeds,2,profile=profile)
    def stable(rows):
        kept=[]
        ignored={"solver_mean_ms","solver_call_mean_ms","solver_call_p95_ms","solver_call_times_ms_json","solver_call_count"}
        for entry in rows:
            r=dict(entry["row"])
            for key in ignored:r.pop(key,None)
            kept.append((entry["experiment"],json.dumps(r,sort_keys=True,separators=(",",":"),allow_nan=False)))
        return sorted(kept)
    if stable(serial_rows)!=stable(parallel_rows):raise RuntimeError("serial-vs-parallel determinism preflight mismatch")
    # Verify an interrupted/unknown seed is not replayable.
    _json_atomic(partial/"attempts/seed_8123457.json",{"seed":8123457,"status":"STARTED"})
    try:_write_raw_parts(partial,(8123457,),1,profile=profile)
    except RuntimeError:pass
    else:raise RuntimeError("preflight did not reject an incomplete, potentially consumed seed")
    if parallel_tel["max_live_children"]<2:raise RuntimeError(f"parallel telemetry did not observe two live workers: {parallel_tel}")
    result={"status":"PASS","test_seed_block":list(seeds),"runs_per_seed":EXPECTED_TOTAL,"serial_parallel_rows_identical_excluding_solver_timing":True,"complete_part_reuse_without_rerun":True,"incomplete_attempt_refused":True,"serial_telemetry":serial_tel,"parallel_telemetry":parallel_tel,"completed_at_utc":_now()}
    return result

def main():
    p=argparse.ArgumentParser(description="Run the selected 50-seed CRN profile once, then finalize from durable raw rows.")
    p.add_argument("--profile",choices=tuple(PROFILE_CONFIGS),default="baseline");p.add_argument("--output",default=None);p.add_argument("--workers",type=int,default=2);p.add_argument("--preflight-only",action="store_true");p.add_argument("--finalize-only",action="store_true")
    args=p.parse_args()
    output=args.output or ("results/final_50seed_agf_2a" if args.profile=="agf_2a" else "results/final_50seed")
    if args.profile=="agf_2a" and (ROOT/output).resolve()!=(ROOT/"results/final_50seed_agf_2a").resolve():
        raise SystemExit("agf_2a output is fixed to results/final_50seed_agf_2a; use a separate profile/runner for other paths")
    root=(ROOT/output).resolve() if not Path(output).is_absolute() else Path(output).resolve()
    if args.preflight_only:
        parent=ROOT/"results"; parent.mkdir(exist_ok=True); temp=parent/f".preflight_final50_{uuid.uuid4().hex}"
        try:
            report=_preflight(temp,args.workers,args.profile)
            frozen_sha=_git("rev-parse",AGF_FROZEN_BRANCH) if args.profile=="agf_2a" else FROZEN_SHA
            report.update({"manifest_generated_from_sha":_git("rev-parse","HEAD"),"frozen_experiment_sha":frozen_sha,"profile":args.profile,"runner_script_sha256":_sha256(Path(__file__)),"source_hashes":_source_freeze(args.profile),"finished_at_utc":_now()})
            report_path=Path.home()/".hermes/cache/scratch"/f"final_50seed_preflight_{_git('rev-parse','HEAD')}_{args.profile}.json"
            report_path.parent.mkdir(parents=True,exist_ok=True);_json_atomic(report_path,report)
            print(json.dumps(report,indent=2));print(f"preflight evidence: {report_path}")
        except BaseException:
            print(f"non-official preflight attempt preserved at {temp}",file=sys.stderr,flush=True)
            raise
        else:
            import shutil
            shutil.rmtree(temp,ignore_errors=True)
        return
    if args.finalize_only:
        if not root.is_dir():raise SystemExit(f"final output root does not exist: {root}")
        manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
        if manifest.get("profile","baseline")!=args.profile:raise SystemExit("requested profile does not match existing result manifest")
        if manifest.get("status") not in ("RUNNING","FINALIZATION_FAILED","COMPLETED"):raise SystemExit("manifest has invalid state")
        if manifest.get("status")=="COMPLETED":raise SystemExit("final outputs already completed; refusing duplicate finalization")
        manifest["finalization_recovery"]={"started_at_utc":_now(),"simulations_rerun":False}
        manifest["_timer_start"]=time.monotonic()
        result=_finalize(root,FINAL_SEEDS,manifest)
        print(json.dumps({"status":"COMPLETED","finalization_only":True,"figures":[str(x) for x in result["figures"]]},indent=2));return
    if args.workers<1:raise SystemExit("--workers must be >=1")
    if args.workers>2:raise SystemExit("preflight validated at most two workers on this host; rerun an approved preflight before increasing")
    freeze=_check_preconditions(root,args.profile)
    # Require a successful non-official persistence/resume/concurrency probe for this exact commit and source tree.
    head=_git("rev-parse","HEAD")
    evidence=Path.home()/".hermes/cache/scratch"/f"final_50seed_preflight_{head}_{args.profile}.json"
    if not evidence.is_file():raise SystemExit("missing successful non-official preflight evidence for this commit; run --preflight-only first")
    pre=json.loads(evidence.read_text(encoding="utf-8"))
    if pre.get("status")!="PASS" or pre.get("manifest_generated_from_sha")!=head:raise SystemExit("preflight state/commit mismatch")
    if pre.get("runner_script_sha256")!=_sha256(Path(__file__)) or pre.get("source_hashes")!=_source_freeze(args.profile):raise SystemExit("preflight source hashes differ from final runner inputs")
    if pre.get("serial_parallel_rows_identical_excluding_solver_timing") is not True or pre.get("complete_part_reuse_without_rerun") is not True or pre.get("incomplete_attempt_refused") is not True or pre.get("parallel_telemetry",{}).get("max_live_children",0)<2:raise SystemExit("required preflight checks did not pass")
    root.mkdir(parents=True,exist_ok=(args.profile=="agf_2a")); (root/"raw/parts").mkdir(parents=True,exist_ok=False); (root/"attempts").mkdir(exist_ok=False)
    import shutil
    shutil.copy2(evidence,root/"preflight_evidence.json")
    run_started=time.monotonic(); planned={"exp1":1800,"exp2":1350,"exp3_sizing":3000,"exp3_swhw":350,"total":6500}
    frozen_sha=_git("rev-parse",AGF_FROZEN_BRANCH) if args.profile=="agf_2a" else FROZEN_SHA
    archive_branch=AGF_FROZEN_BRANCH if args.profile=="agf_2a" else ARCHIVE_BRANCH
    calibration_sweep_manifest_sha=_sha256(root/"smoke_sweep_lambda/manifest.json") if args.profile=="agf_2a" else None
    manifest={"manifest_version":1,"profile":args.profile,"status":"RUNNING","created_at_utc":_now(),"frozen_experiment_sha":frozen_sha,"manifest_generated_from_sha":head,"final_results_commit_sha":None,"pre_final_archive_branch":archive_branch,"pre_final_archive_sha":frozen_sha,"seeds":list(FINAL_SEEDS),"pilot_seed_block":sorted(PILOT_SEEDS),"seed_overlap":[10007,10008,10009] if args.profile=="agf_2a" else [],"seed_provenance":{"reused_from_previous_domain_profile":args.profile=="agf_2a","same_seed_block_for_crn":list(FINAL_SEEDS) if args.profile=="agf_2a" else [],"lambda_calibration_sweep_manifest_sha256":calibration_sweep_manifest_sha,"selected_arrival_rate_per_hour":60.0 if args.profile=="agf_2a" else None,"user_explicitly_approved_previous_sanity_gate_override":args.profile=="agf_2a","sanity_gate_override_note":"User explicitly selected lambda=60/h after reviewing the 50/55/60 smoke sweep; this overrides the former strict one-pad 55–85% and two-pad C3 >=90% gate." if args.profile=="agf_2a" else None},"planned_run_counts":planned,"configs_and_model_hashes":freeze,"execution":{"workers":args.workers,"start_wall_clock_epoch":time.time(),"host_cpus":os.cpu_count(),"host_available_memory_bytes":psutil.virtual_memory().available,"disk_free_bytes_start":shutil_disk_free(ROOT),"preflight_evidence_sha256":_sha256(evidence),"preflight_evidence_path":"preflight_evidence.json","telemetry":{}},"_timer_start":run_started}
    _json_atomic(root/"manifest.json",manifest)
    progress=root/"progress.json"
    try:
        _,reports,telemetry=_write_raw_parts(root,FINAL_SEEDS,args.workers,progress,args.profile)
        manifest["execution"]["telemetry"]=telemetry
        manifest["seed_attempts"]={str(r["seed"]):{"status":r["status"],"duration_s":r["duration_s"],"row_count":r["row_count"],"peak_rss_bytes":r["peak_rss_bytes"],"max_energy_balance_error_kwh":r["max_energy_balance_error_kwh"],"pad_utilization_min":r["pad_utilization_min"],"pad_utilization_max":r["pad_utilization_max"]} for r in reports}
        manifest["_timer_start"]=run_started
        try:result=_finalize(root,FINAL_SEEDS,manifest)
        except BaseException as exc:
            manifest.update({"status":"FINALIZATION_FAILED","finalization_error":repr(exc),"simulations_rerun":False,"duration_s":time.monotonic()-run_started});manifest.pop("_timer_start",None);_json_atomic(root/"manifest.json",manifest);raise
        print(json.dumps({"status":"COMPLETED","manifest":str(root/"manifest.json"),"run_counts":manifest["run_counts"],"max_abs_energy_balance_error_kwh":manifest["max_abs_energy_balance_error_kwh"],"pad_utilization_min":manifest["pad_utilization_min"],"pad_utilization_max":manifest["pad_utilization_max"],"c5_fallback_count_total":manifest["c5_fallback_count_total"],"duration_s":manifest["duration_s"],"figures":[str(x) for x in result["figures"]]},indent=2),flush=True)
    except BaseException as exc:
        current=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
        if current.get("status")=="FINALIZATION_FAILED":raise
        current.update({"status":"RUN_FAILED_CONSUMPTION_UNCERTAIN","failure_at_utc":_now(),"failure":repr(exc),"completed_attempts":sum(1 for pth in (root/"attempts").glob("seed_*.json") if json.loads(pth.read_text()).get("status")=="COMPLETED"),"duration_s":time.monotonic()-run_started});current.pop("_timer_start",None);_json_atomic(root/"manifest.json",current);raise

def shutil_disk_free(path):
    import shutil
    return shutil.disk_usage(path).free

if __name__=="__main__":main()
