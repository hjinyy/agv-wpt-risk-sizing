from __future__ import annotations
from pathlib import Path
import heapq
import itertools
import yaml
import numpy as np
from src.models.wpt import model_from_config
from src.models.entities import task_travel_terms
from src.models.scenario import ScenarioGenerator
from src.policies.base import Observation, ChargeDecision
from src.sim.metrics import SimulationResult

class DESEngine:
    """Parallel finite-horizon DES with independent AGV events and shared pad resources."""
    def __init__(self, config="configs/base.yaml"):
        if isinstance(config, (str, Path)):
            with open(config, encoding="utf-8") as f: config = yaml.safe_load(f)
        self.config = config
        self.task_completion_times_s = []

    def run(self, policy, scenario=None, *, seed=None):
        c=self.config; sim=c.get("simulation",{}); fleet=c.get("fleet",{}); wh=c.get("warehouse",{}); work=c.get("workload",{}); wc=c.get("wpt",{})
        T=float(sim.get("horizon_s",86400.)); cap=float(fleet.get("battery_capacity_kwh",5.)); pmin=float(wc.get("p_min_usable_kw",.1)); penalty=float(wc.get("redock_penalty_s",30.)); aux=float(fleet.get("aux_power_kw",.05)); drive=float(fleet.get("drive_energy_kwh_per_km",.2)); speed=float(fleet.get("speed_m_s",1.)); loaded_speed=float(fleet.get("loaded_speed_m_s",speed)); unloaded_speed=float(fleet.get("unloaded_speed_m_s",speed)); drive_power=fleet.get("drive_power_kw"); detour=float(wh.get("detour_one_way_m",5.)); socmin=float(fleet.get("soc_min",.15)); socmax=float(fleet.get("soc_max",.9)); max_retries=5
        if min(speed,loaded_speed,unloaded_speed)<=0 or cap<=0: raise ValueError("travel speeds and battery_capacity_kwh must be positive")
        model=model_from_config(wc)
        if scenario is None:
            gen=ScenarioGenerator(seed if seed is not None else sim.get("seed",9000),T,float(work.get("arrival_rate_per_hour",90.)),tuple(wh.get("picking_distances_m",[40,50,60,70,80])),float(work.get("urgent_ratio",.2)),int(fleet.get("num_agvs",6)),float(fleet.get("init_soc_min",.5)),float(fleet.get("init_soc_max",.8)),speed_m_s=speed,picking_service_s=float(wh.get("picking_service_s",45)),staging_service_s=float(wh.get("staging_service_s",45)),drive_energy_kwh_per_km=drive,aux_power_kw=aux,loaded_speed_m_s=loaded_speed if "loaded_speed_m_s" in fleet else None,unloaded_speed_m_s=unloaded_speed if "unloaded_speed_m_s" in fleet else None,drive_power_kw=drive_power,deadline_kind=work.get("deadline_kind","service_time_plus_urgency_slack"),urgent_slack_s=float(work.get("urgent_slack_s",240)),normal_slack_s=float(work.get("normal_slack_s",480)),wpt_model=model,alignment_regime=wc.get("alignment_regime","moderate"),prediction_error_enabled=bool(wc.get("prediction_error_enabled",True)))
            scenario=gen.generate(max(10000,int(T*float(work.get("arrival_rate_per_hour",90))/3600*3)))
        tasks=sorted((t for t in scenario["tasks"] if 0<=t.arrival_s<T),key=lambda t:(t.arrival_s,t.task_id)); soc=np.asarray(scenario["initial_socs"],float).copy(); n=len(soc); num_pads=max(0,int(wc.get("num_pads",1)))
        states=["IDLE"]*n; idle_since=[0.]*n; pad_owner=[None]*num_pads; pad_free=[True]*num_pads; waiting_since={}; retries=[0]*n; pending=[]; events=[]; sequence=itertools.count(); action_id=itertools.count(); active={}; completion=[]; waiting_delays=[]; tardies=[]
        task_energy=detour_energy=aux_energy=delivered=input_energy=pad_busy=0.; aborts=0; violations=0; low_stops=0; min_soc=float(soc.min()); wi=0
        task_start_times={}
        initial=float(soc.sum()*cap); realizations=scenario.get("wpt_realizations",{}); regime=wc.get("alignment_regime","moderate")
        probs=model.get_predicted_distribution(regime); stats=scenario.get("wpt_stats",{})
        mean_power=float(stats.get("mean_power_kw",model.mean_power_kw(probs))); harmonic=float(stats.get("harmonic_mean_power_kw",model.harmonic_mean_power_kw(probs)))
        quantiles={float(eps):float(q) for eps,q in scenario.get("wpt_quantiles",{eps:model.power_quantile_kw(probs,eps) for eps in (.05,.10,.20,.50)}).items()}
        mean_dist=float(np.mean(wh.get("picking_distances_m",[40.,50.,60.,70.,80.])))
        travel_s,expected_drive_energy=task_travel_terms(mean_dist,speed,drive,loaded_speed_m_s=loaded_speed if "loaded_speed_m_s" in fleet else None,unloaded_speed_m_s=unloaded_speed if "unloaded_speed_m_s" in fleet else None,drive_power_kw=drive_power)
        mean_service=travel_s+float(wh.get("picking_service_s",45.))+float(wh.get("staging_service_s",45.))
        expected_task_energy=expected_drive_energy+aux*mean_service/3600.
        arrival_rate=float(work.get("arrival_rate_per_hour",90.))/3600.
        soc_critical=float(fleet.get("soc_critical",.20))
        obs_stats={"mean_power_kw":mean_power,"harmonic_mean_power_kw":harmonic,"p_min_usable_kw":pmin}
        def push(when,kind,data=None): heapq.heappush(events,(float(when),next(sequence),kind,data))
        for task in tasks: push(task.arrival_s,"TASK_ARRIVAL",task)
        push(T,"HORIZON_END")
        def overlap(a,b,limit): return max(0.,min(b,limit,T)-max(a,0.))
        def apply_action(a,limit):
            nonlocal task_energy,detour_energy,aux_energy,delivered,input_energy,pad_busy,min_soc,violations,low_stops
            if a["applied"]: return
            agv=a["agv"]
            for seg in a["segments"]:
                duration=seg["end"]-seg["start"]
                if duration<=0: continue
                frac=overlap(seg["start"],seg["end"],limit)/duration
                if frac<=0: continue
                kind=seg["kind"]
                if kind=="task": task_energy+=seg["energy"]*frac
                elif kind=="detour": detour_energy+=seg["energy"]*frac
                elif kind in ("charge","abort"):
                    if kind=="charge":
                        ein=seg.get("input",0.)*frac; ed=seg.get("delivered",0.)*frac
                        input_energy+=ein; delivered+=ed
                    aux_energy+=seg.get("aux",0.)*frac
                    if seg.get("pad",False): pad_busy+=overlap(seg["start"],seg["end"],limit)
            net=0.; old=float(soc[agv])
            for seg in a["segments"]:
                duration=seg["end"]-seg["start"]
                if duration<=0: continue
                frac=overlap(seg["start"],seg["end"],limit)/duration; kind=seg["kind"]
                if kind in ("task","detour"): net-=seg["energy"]*frac
                elif kind=="charge": net+=(seg.get("delivered",0.)-seg.get("aux",0.))*frac
                elif kind=="abort": net-=seg.get("aux",0.)*frac
            soc[agv]+=net/cap; min_soc=min(min_soc,float(soc[agv]))
            if old>=socmin and soc[agv]<socmin: violations+=1
            if old>0 and soc[agv]<=0: low_stops+=1
            a["applied"]=True
        def start_task(agv,task,now):
            states[agv]="BUSY_TASK"; start=float(now); end=start+max(0.,float(task.min_service_s)); aid=next(action_id)
            task_start_times[int(task.task_id)]=start
            active[aid]={"agv":agv,"segments":[{"start":start,"end":end,"kind":"task","energy":float(task.energy_kwh)}],"applied":False,"type":"task","task":task,"start":start}
            push(end,"TASK_COMPLETE",(agv,aid))
        def start_charge(agv,pad,now,mandatory,opportunity_duration_s=None):
            nonlocal wi
            if not pad_free[pad] or states[agv] not in ("IDLE","WAITING_FOR_PAD"): return False
            pad_free[pad]=False; pad_owner[pad]=agv; states[agv]="CHARGING"
            if drive_power is None:
                dtime=2.*detour/speed; de=drive*(2.*detour/1000.)+aux*dtime/3600.
            else:
                dtime=detour/unloaded_speed
                de=(float(drive_power)+aux)*dtime/3600.
            out_start=float(now); pad_start=out_start+dtime
            r=realizations.get(wi); wi+=1
            if r is None: power=mean_power; eta=.8; usable=power>=pmin
            else: power=float(r.real_power_kw); eta=float(r.real_eta); usable=bool(r.is_usable) and power>=pmin
            segs=[{"start":out_start,"end":pad_start,"kind":"detour","energy":de}]
            if not usable or eta<=0 or power*eta<=aux:
                end=pad_start+penalty; segs.append({"start":pad_start,"end":end,"kind":"abort","aux":aux*penalty/3600.,"pad":True})
                aid=next(action_id); active[aid]={"agv":agv,"segments":segs,"applied":False,"type":"abort","pad":pad,"mandatory":mandatory,"end":end}
                push(end,"CHARGE_SESSION_COMPLETE",(agv,pad,aid,False,mandatory)); return True
            after_out=float(soc[agv])-de/cap; net_kw=power*eta-aux
            if opportunity_duration_s is None:
                target=float(policy.mandatory_target_soc) if mandatory else min(socmax,float(soc[agv])+max(0.,mean_power*policy.quantum_s/(3600.*cap)))
                need=max(0.,(target-after_out)*cap); duration=need*3600./net_kw
            else:
                duration=min(300.0,max(60.0,float(opportunity_duration_s)))
                headroom=max(0.0,(socmax-after_out)*cap)
                if headroom>0: duration=min(duration,headroom*3600./net_kw)
                else: duration=0.0
            charge_end=pad_start+duration; e_in=power*duration/3600.; e_del=e_in*eta; e_aux=aux*duration/3600.
            segs.append({"start":pad_start,"end":charge_end,"kind":"charge","input":e_in,"delivered":e_del,"aux":e_aux,"pad":True})
            return_end=charge_end+dtime; segs.append({"start":charge_end,"end":return_end,"kind":"detour","energy":de})
            aid=next(action_id); active[aid]={"agv":agv,"segments":segs,"applied":False,"type":"charge","pad":pad,"mandatory":mandatory,"end":return_end}
            push(charge_end,"PAD_RELEASE",(agv,pad)); push(return_end,"CHARGE_SESSION_COMPLETE",(agv,pad,aid,True,mandatory)); return True
        def try_start_waiters(now):
            progress=False; queued=sorted(waiting_since,key=lambda i:(waiting_since[i],soc[i],i)); free=[j for j,x in enumerate(pad_free) if x]
            for agv,pad in zip(queued,free):
                waiting_since.pop(agv,None)
                if start_charge(agv,pad,now,True): progress=True
            return progress
        def dispatch(now):
            while try_start_waiters(now): pass
            progress=True
            while pending and progress:
                progress=False; idle=sorted((i for i,s in enumerate(states) if s=="IDLE"),key=lambda i:(idle_since[i],i))
                if not idle: break
                task=pending[0]
                for agv in idle:
                    if soc[agv]-float(task.energy_kwh)/cap<socmin or soc[agv]<=policy.mandatory_trigger_soc:
                        if retries[agv]>=max_retries: continue
                        states[agv]="WAITING_FOR_PAD"; waiting_since[agv]=float(now); try_start_waiters(now); progress=True; continue
                    pending.pop(0); start_task(agv,task,now); progress=True; break
            if policy.allow_opportunity_charging:
                idle=[i for i,s in enumerate(states) if s=="IDLE"]; free=[j for j,x in enumerate(pad_free) if x]
                if idle and free:
                    obs=Observation(float(now),{i:float(soc[i]) for i in range(n)},{i:float(idle_since[i]) for i in range(n)},idle,free,[t for t in pending if t.arrival_s<=now],dict(obs_stats),wpt_quantiles=quantiles,expected_task_energy_kwh=expected_task_energy,battery_capacity_kwh=cap,soc_min=socmin,soc_critical=soc_critical,soc_max=socmax,arrival_rate_per_s=arrival_rate)
                    for decision in policy.select_opportunity_charging(obs):
                        if isinstance(decision,ChargeDecision): agv,pad,duration=decision.agv_id,decision.pad_id,decision.duration_s
                        else: agv,pad=decision; duration=None
                        if agv in idle and pad in free and pad_free[pad] and states[agv]=="IDLE":
                            start_charge(agv,pad,now,False,duration); free.remove(pad); idle.remove(agv)
        while events:
            now,_,kind,data=heapq.heappop(events)
            if now>T: break
            group=[(kind,data)]
            while events and events[0][0]==now:
                _,_,k,d=heapq.heappop(events); group.append((k,d))
            horizon_event=any(k=="HORIZON_END" for k,_ in group)
            for kind,data in group:
                if kind=="HORIZON_END": continue
                if kind=="TASK_ARRIVAL": pending.append(data)
                elif kind=="TASK_COMPLETE":
                    agv,aid=data; a=active.pop(aid); apply_action(a,now); task=a["task"]
                    completion.append((task,float(now))); waiting_delays.append(max(0.,a["start"]-float(task.arrival_s))); tardies.append(max(0.,float(now)-float(task.deadline_s)))
                    states[agv]="IDLE"; idle_since[agv]=float(now); retries[agv]=0
                elif kind=="PAD_RELEASE":
                    agv,pad=data
                    if pad_owner[pad]==agv: pad_free[pad]=True; pad_owner[pad]=None
                elif kind=="CHARGE_SESSION_COMPLETE":
                    agv,pad,aid,success,mandatory=data; a=active.pop(aid); apply_action(a,now)
                    if pad_owner[pad]==agv: pad_free[pad]=True; pad_owner[pad]=None
                    if success: retries[agv]=0; states[agv]="IDLE"; idle_since[agv]=float(now)
                    else:
                        aborts+=1
                        if mandatory and retries[agv]<max_retries:
                            retries[agv]+=1; states[agv]="WAITING_FOR_PAD"; waiting_since[agv]=float(now)
                        else: states[agv]="IDLE"; idle_since[agv]=float(now)
            if horizon_event:
                for a in active.values(): apply_action(a,T)
                break
            dispatch(float(now))
        self.task_completion_times_s=sorted((int(t.task_id),float(end)) for t,end in completion)
        arrived=[t for t in tasks if t.arrival_s<T]; urgent=[t for t in arrived if t.is_urgent]
        urgent_done=sum(1 for t,end in completion if t.is_urgent and end<=t.deadline_s and end<=T)
        censored_delays=[(task_start_times.get(int(t.task_id),T)-float(t.arrival_s)) for t in arrived]
        solver_mean=float(getattr(policy,"solver_mean_ms",0.0))
        consumed=task_energy+detour_energy+aux_energy; terminal=float(soc.sum()*cap); balance=(terminal-initial)-(delivered-consumed)
        if abs(balance)>=1e-6: raise AssertionError(f"energy conservation failed: {balance} kWh")
        util=pad_busy/(num_pads*T) if num_pads else 0.
        if not 0.0<=util<=1.0+1e-12: raise AssertionError(f"pad utilization out of bounds: {util}")
        util=min(1.,max(0.,util))
        return SimulationResult(total_tasks=len(arrived),completed_tasks=len(completion),completion_rate=len(completion)/len(arrived) if arrived else 0.,throughput_per_hour=len(completion)/(T/3600),mean_waiting_delay_s=float(np.mean(waiting_delays)) if waiting_delays else 0.,mean_censored_waiting_delay_s=float(np.mean(censored_delays)) if censored_delays else 0.,p95_waiting_delay_s=float(np.percentile(waiting_delays,95)) if waiting_delays else 0.,mean_tardiness_s=float(np.mean(tardies)) if tardies else 0.,urgent_on_time_rate=urgent_done/len(urgent) if urgent else 0.,initial_battery_energy_kwh=initial,terminal_battery_energy_kwh=terminal,delivered_energy_kwh=delivered,wpt_input_kwh=input_energy,wpt_loss_kwh=input_energy-delivered,consumed_energy_kwh=consumed,min_soc=min_soc,mean_terminal_soc=float(soc.mean()),energy_balance_error_kwh=balance,pad_utilization=util,charging_abort_count=aborts,soc_min_violation_count=violations,low_soc_stop_count=low_stops,solver_mean_ms=solver_mean)
