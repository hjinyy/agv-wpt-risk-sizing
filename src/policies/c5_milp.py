from __future__ import annotations
import time
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from src.policies.base import BaseChargingPolicy, ChargeDecision, Observation
from src.policies.heuristics import C3LowSOCPolicy

class C5MILPPolicy(BaseChargingPolicy):
    """Fair 10-slot rolling-horizon MILP using only public Observation fields."""
    name="C5-MILP"
    allow_opportunity_charging=True
    mandatory_trigger_soc=0.20
    mandatory_target_soc=0.90

    def __init__(self,num_pads=1,dt_s=60.0,horizon_slots=10,power_mode="mean"):
        self.num_pads=int(num_pads); self.dt_s=float(dt_s); self.horizon_slots=int(horizon_slots)
        self.power_mode=power_mode; self.solver_times_ms=[]; self.fallback_count=0; self._decision_cache={}; self.last_solver_message=""
        self._fallback=C3LowSOCPolicy()

    def _fallback_decisions(self,obs):
        self.fallback_count+=1
        return self._fallback.select_opportunity_charging(obs)

    def select_opportunity_charging(self,obs:Observation)->list[tuple[int,int] | ChargeDecision]:
        started=time.perf_counter()
        idle=sorted(i for i in obs.idle_agv_ids if obs.agv_socs[i]<obs.soc_max)
        pads=sorted(obs.free_pad_ids)
        if not idle or not pads: return []
        signature=(tuple(idle),tuple(round(float(obs.agv_socs[i]),10) for i in idle),tuple(pads),round(float(obs.expected_task_energy_kwh),12),round(float(obs.arrival_rate_per_s),12),round(float(obs.wpt_stats.get("mean_power_kw",0.0)),12),round(float(obs.soc_max),10),round(float(obs.soc_min),10))
        if signature in self._decision_cache: return list(self._decision_cache[signature])
        H=self.horizon_slots; dt=self.dt_s; cap=float(obs.battery_capacity_kwh)
        if H<=0 or dt<=0 or cap<=0:
            return self._fallback_decisions(obs)
        N=len(idle); mean=float(obs.wpt_stats.get("mean_power_kw",0.0))
        p_ref=mean if self.power_mode=="mean" else mean
        drain=(float(obs.arrival_rate_per_s)*dt/max(1,len(obs.agv_socs)))*float(obs.expected_task_energy_kwh)
        n_x=N*H; n_var=2*n_x
        def xi(i,k): return i*H+k
        def si(i,k): return n_x+i*H+k
        objective=np.zeros(n_var); lower=np.zeros(n_var); upper=np.ones(n_var); integrality=np.zeros(n_var,dtype=int)
        upper[n_x:]=np.inf; integrality[:n_x]=1
        for i,agv in enumerate(idle):
            soc=float(obs.agv_socs[agv])
            for k in range(H):
                objective[xi(i,k)]=0.01-0.10*(H-k)*(1.0-soc)
                objective[si(i,k)]=1000.0
        rows=[]; lbs=[]; ubs=[]
        # Pad capacity per slot: currently free pads for the first decision, installed pads thereafter.
        for k in range(H):
            row=np.zeros(n_var)
            for i in range(N): row[xi(i,k)]=1.
            rows.append(row); lbs.append(-np.inf); ubs.append(len(pads) if k==0 else self.num_pads)
        charge_soc=p_ref*dt/3600.0/cap
        reserve=0.35
        for i,agv in enumerate(idle):
            soc0=float(obs.agv_socs[agv])
            for k in range(H):
                # SOC reserve with nonnegative slack.
                row=np.zeros(n_var)
                for j in range(k+1): row[xi(i,j)]=-charge_soc
                row[si(i,k)]=-1.
                rhs=soc0-reserve-(k+1)*drain/cap
                rows.append(row); lbs.append(-np.inf); ubs.append(rhs)
                # SOC maximum.
                row=np.zeros(n_var)
                for j in range(k+1): row[xi(i,j)]=charge_soc
                rhs=float(obs.soc_max)-soc0+(k+1)*drain/cap
                rows.append(row); lbs.append(-np.inf); ubs.append(rhs)
        try:
            result=milp(objective,integrality=integrality,bounds=Bounds(lower,upper),constraints=LinearConstraint(np.asarray(rows),np.asarray(lbs),np.asarray(ubs)),options={"time_limit":0.10,"mip_rel_gap":0.01})
            self.solver_times_ms.append((time.perf_counter()-started)*1000.)
            if not result.success or result.x is None or not np.all(np.isfinite(result.x)):
                self.last_solver_message=str(result.message)
                decisions=self._fallback_decisions(obs); self._decision_cache[signature]=tuple(decisions); return decisions
            selected=[idle[i] for i in range(N) if result.x[xi(i,0)]>=0.5]
            decisions=[]
            for agv,pad in zip(selected,pads): decisions.append(ChargeDecision(agv,pad,min(300.,max(60.,dt))))
            self._decision_cache[signature]=tuple(decisions)
            return decisions
        except Exception as exc:
            self.solver_times_ms.append((time.perf_counter()-started)*1000.)
            self.last_solver_message=repr(exc)
            decisions=self._fallback_decisions(obs); self._decision_cache[signature]=tuple(decisions); return decisions

    @property
    def solver_mean_ms(self):
        return float(np.mean(self.solver_times_ms)) if self.solver_times_ms else 0.0
