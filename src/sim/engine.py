from __future__ import annotations
from pathlib import Path
import math
import yaml
import numpy as np
from src.models.wpt import WPTModel
from src.models.scenario import ScenarioGenerator
from src.policies.base import Observation
from src.sim.metrics import SimulationResult

class DESEngine:
    """Finite-horizon DES. Construct with a config mapping or YAML path."""
    def __init__(self, config="configs/base.yaml"):
        if isinstance(config, (str, Path)):
            with open(config, encoding="utf-8") as f: config = yaml.safe_load(f)
        self.config = config

    def run(self, policy, scenario=None, *, seed=None):
        c=self.config; sim=c.get("simulation",{}); fleet=c.get("fleet",{}); wh=c.get("warehouse",{}); work=c.get("workload",{}); wc=c.get("wpt",{})
        T=float(sim.get("horizon_s",86400.)); cap=float(fleet.get("battery_capacity_kwh",5.)); n=int(fleet.get("num_agvs",6)); pads=int(wc.get("num_pads",1)); pmin=float(wc.get("p_min_usable_kw",.1)); penalty=float(wc.get("redock_penalty_s",30.)); aux=float(fleet.get("aux_power_kw",.05)); drive=float(fleet.get("drive_energy_kwh_per_km",.2)); speed=float(fleet.get("speed_m_s",1.)); detour=float(wh.get("detour_one_way_m",5.)); socmin=float(fleet.get("soc_min",.15)); socmax=float(fleet.get("soc_max",.9))
        model=WPTModel(wc.get("data_path","data/wpt_table2.csv"),float(wc.get("nominal_power_kw",3.)),pmin)
        if scenario is None:
            gen=ScenarioGenerator(seed if seed is not None else sim.get("seed",9000),T,float(work.get("arrival_rate_per_hour",90.)),tuple(wh.get("picking_distances_m",[40,50,60,70,80])),float(work.get("urgent_ratio",.2)),n,float(fleet.get("init_soc_min",.5)),float(fleet.get("init_soc_max",.8)),speed_m_s=speed,picking_service_s=float(wh.get("picking_service_s",45)),staging_service_s=float(wh.get("staging_service_s",45)),drive_energy_kwh_per_km=drive,aux_power_kw=aux,deadline_kind=work.get("deadline_kind","service_time_plus_urgency_slack"),urgent_slack_s=float(work.get("urgent_slack_s",240)),normal_slack_s=float(work.get("normal_slack_s",480)),wpt_model=model,alignment_regime=wc.get("alignment_regime","moderate"),prediction_error_enabled=bool(wc.get("prediction_error_enabled",True)))
            scenario=gen.generate(max(10000,int(T*float(work.get("arrival_rate_per_hour",90))/3600*3)))
        tasks=sorted(scenario["tasks"],key=lambda x:(x.arrival_s,x.task_id)); socs=np.asarray(scenario["initial_socs"],float).copy(); n=len(socs); now=0.; available=[0.]*n; idle_since=[0.]*n; finished=[]; waits=[]; tardies=[]; task_energy=detour_energy=aux_energy=delivered=input_e=padbusy=0.; abort=viol=stops=0; idx=0; wi=0; realizations=scenario.get("wpt_realizations",{}); pending=[]
        init=float(socs.sum()*cap); min_soc=float(socs.min())
        mean_power=model.mean_power_kw(model.get_predicted_distribution(wc.get("alignment_regime","moderate"))); harmonic=model.harmonic_mean_power_kw(model.get_predicted_distribution(wc.get("alignment_regime","moderate")))
        def charge(agv,target,mandatory=False):
            nonlocal wi,abort,delivered,input_e,padbusy,detour_energy,aux_energy,now
            if pads<=0:return False
            dtime=2*detour/speed; de=drive*(2*detour/1000)+aux*dtime/3600
            clipped=min(dtime,max(0.,T-now)); detour_energy+=de*(clipped/dtime if dtime else 0); socs[agv]=max(0.,socs[agv]-de*(clipped/dtime if dtime else 0)/cap)
            if now+dtime>=T: padbusy+=0; return False
            now+=dtime; r=realizations.get(wi); wi+=1
            if r is None:
                power=mean_power; eta=.8; usable=power>=pmin
            else: power=float(r.real_power_kw); eta=float(r.real_eta); usable=bool(r.is_usable)
            if not usable or power<pmin:
                abort+=1; dur=penalty; clip=max(0.,min(dur,T-now)); padbusy+=clip; aux_energy+=aux*clip/3600; socs[agv]=max(0.,socs[agv]-aux*clip/3600/cap); now+=dur
                return False
            need=max(0.,(target-socs[agv])*cap); dur=need/(power*eta)*3600 if power*eta>0 else 0.; clip=max(0.,min(dur,T-now)); padbusy+=clip; e_in=power*clip/3600; e_del=e_in*eta; input_e+=e_in; delivered+=e_del; socs[agv]=min(socmax,socs[agv]+e_del/cap); aux_energy+=aux*clip/3600; socs[agv]=max(0.,socs[agv]-aux*clip/3600/cap); now+=dur
            # return detour, bounded and battery-powered
            clip=min(dtime,max(0.,T-now)); detour_energy+=de*(clip/dtime if dtime else 0); socs[agv]=max(0.,socs[agv]-de*(clip/dtime if dtime else 0)/cap); now+=dtime
            return True
        # Event loop uses common FCFS dispatch; actions advance to completion/arrival.
        while now<T:
            while idx<len(tasks) and tasks[idx].arrival_s<=now: pending.append(tasks[idx]); idx+=1
            idle=[i for i in range(n) if available[i]<=now]
            # dispatch oldest eligible task to earliest available vehicle
            dispatched=False
            if pending and idle:
                task=pending[0]; agv=min(idle,key=lambda i:(available[i],i))
                if socs[agv]-task.energy_kwh/cap<socmin or socs[agv]<=policy.mandatory_trigger_soc:
                    if charge(agv,policy.mandatory_target_soc,True): available[agv]=now; idle_since[agv]=now
                    else: available[agv]=max(available[agv],now)
                    dispatched=True
                else:
                    pending.pop(0); start=max(now,task.arrival_s); dur=task.min_service_s; frac=max(0.,min(dur,T-start)/dur) if dur else 0.; consumed=task.energy_kwh*frac; task_energy+=consumed; socs[agv]=max(0.,socs[agv]-consumed/cap); end=start+dur; available[agv]=end; waits.append(start-task.arrival_s)
                    if end<=T:
                        finished.append((task,end)); tardies.append(max(0.,end-task.deadline_s))
                    now=max(now,min(end,T)); dispatched=True
            if dispatched: min_soc=min(min_soc,float(socs.min())); continue
            # Apply policy opportunity charging only to idle vehicles and free pads.
            if policy.allow_opportunity_charging and idle:
                obs=Observation(now,{i:float(socs[i]) for i in range(n)},{i:idle_since[i] for i in range(n)},idle,list(range(pads)),[],{"mean_power_kw":mean_power,"harmonic_mean_power_kw":harmonic,"p_min_usable_kw":pmin})
                choices=policy.select_opportunity_charging(obs)
                if choices:
                    agv,_=choices[0]
                    if charge(agv,min(policy.mandatory_target_soc,socs[agv]+mean_power*.8*policy.quantum_s/(3600*cap))): available[agv]=now
                    else: available[agv]=now
                    min_soc=min(min_soc,float(socs.min())); continue
            next_arr=tasks[idx].arrival_s if idx<len(tasks) else T
            next_free=min((x for x in available if x>now),default=T)
            new=min(next_arr,next_free,T)
            if new<=now: break
            now=new
        arrived=[t for t in tasks if t.arrival_s<=T]; urgent=[t for t in arrived if t.is_urgent]; urgent_done=sum(1 for t,e in finished if t.is_urgent and e<=t.deadline_s and e<=T)
        consumed=task_energy+detour_energy+aux_energy; terminal=float(socs.sum()*cap); balance=(terminal-init)-(delivered-consumed)
        if abs(balance)>=1e-6: raise AssertionError(f"energy conservation failed: {balance} kWh")
        return SimulationResult(total_tasks=len(arrived),completed_tasks=len(finished),completion_rate=len(finished)/len(arrived) if arrived else 0.,throughput_per_hour=len(finished)/(T/3600),mean_waiting_delay_s=float(np.mean(waits)) if waits else 0.,p95_waiting_delay_s=float(np.percentile(waits,95)) if waits else 0.,mean_tardiness_s=float(np.mean(tardies)) if tardies else 0.,urgent_on_time_rate=urgent_done/len(urgent) if urgent else 0.,initial_battery_energy_kwh=init,terminal_battery_energy_kwh=terminal,delivered_energy_kwh=delivered,wpt_input_kwh=input_e,wpt_loss_kwh=input_e-delivered,consumed_energy_kwh=consumed,min_soc=min_soc,mean_terminal_soc=float(socs.mean()),energy_balance_error_kwh=balance,pad_utilization=min(1.,max(0.,padbusy/(pads*T))) if pads else 0.,charging_abort_count=abort,soc_min_violation_count=viol,low_soc_stop_count=stops)
