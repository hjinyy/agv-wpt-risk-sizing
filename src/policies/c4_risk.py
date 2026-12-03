from __future__ import annotations
from src.policies.base import BaseChargingPolicy, ChargeDecision, Observation

class C4RiskPolicy(BaseChargingPolicy):
    """Chance-constrained deficit policy; epsilon=None is the mean-power ablation."""
    allow_opportunity_charging = True
    mandatory_trigger_soc = 0.20
    mandatory_target_soc = 0.90
    name = "C4-Risk"

    def __init__(self, epsilon: float | None = None, opportunity_min_duration_s: float = 60.0,
                 opportunity_max_duration_s: float = 300.0):
        if epsilon is not None and not 0.0 < float(epsilon) <= 0.5:
            raise ValueError("epsilon must be in (0, 0.5], or None for C4-Mean")
        self.epsilon = None if epsilon is None else float(epsilon)
        self.opportunity_min_duration_s = float(opportunity_min_duration_s)
        self.opportunity_max_duration_s = float(opportunity_max_duration_s)
        if self.opportunity_min_duration_s <= 0 or self.opportunity_max_duration_s < self.opportunity_min_duration_s:
            raise ValueError("opportunity charge duration bounds must satisfy 0 < min <= max")
        self.name = "C4-Mean" if self.epsilon is None else f"C4-Risk-{self.epsilon:.2f}"
        self.last_required_times_s: dict[int, float] = {}

    def reference_power_kw(self, obs: Observation) -> float:
        if self.epsilon is None:
            power=float(obs.wpt_stats["mean_power_kw"])
        else:
            # A median quantile can exceed the mean in a left-skewed power distribution.
            # Capping at the mean preserves the requested conservative risk sweep ordering.
            power=min(float(obs.wpt_quantiles.get(self.epsilon, obs.wpt_stats["mean_power_kw"])),float(obs.wpt_stats["mean_power_kw"]))
        return max(float(obs.wpt_stats.get("p_min_usable_kw",0.0)),power)

    def energy_requirement_kwh(self, obs: Observation, agv_id: int) -> float:
        cap=float(obs.battery_capacity_kwh)
        if cap<=0: return 0.0
        task_buffer=2.0*float(obs.expected_task_energy_kwh)
        if obs.pending_tasks:
            task_buffer=max(task_buffer,float(obs.pending_tasks[0].energy_kwh))
        return max(0.0,(float(obs.soc_critical)*cap+task_buffer-float(obs.agv_socs[agv_id])*cap))

    def required_duration_s(self, obs: Observation, agv_id: int) -> float:
        return self.energy_requirement_kwh(obs,agv_id)/self.reference_power_kw(obs)*3600.0

    def select_opportunity_charging(self, obs: Observation) -> list[tuple[int, int] | ChargeDecision]:
        eligible=[i for i in obs.idle_agv_ids if obs.agv_socs[i]<obs.soc_max]
        urgent_backlog=any(t.is_urgent for t in obs.pending_tasks)
        scored=[]; self.last_required_times_s={}
        for agv in eligible:
            req=self.energy_requirement_kwh(obs,agv); duration=self.required_duration_s(obs,agv)
            self.last_required_times_s[agv]=duration
            soc=float(obs.agv_socs[agv])
            if req<=0 and urgent_backlog and soc>0.70: continue
            priority=(0 if soc<=obs.soc_critical else 1,-min(1.0,duration/600.0),soc,agv)
            charge_s=min(self.opportunity_max_duration_s,max(self.opportunity_min_duration_s,duration)) if req>0 else self.opportunity_min_duration_s
            scored.append((priority,agv,charge_s))
        scored.sort(key=lambda x:x[0])
        return [ChargeDecision(agv,pad,duration) for (_,agv,duration),pad in zip(scored,sorted(obs.free_pad_ids))]

class C4MeanPolicy(C4RiskPolicy):
    def __init__(self, opportunity_min_duration_s: float = 60.0, opportunity_max_duration_s: float = 300.0):
        super().__init__(epsilon=None, opportunity_min_duration_s=opportunity_min_duration_s,
                         opportunity_max_duration_s=opportunity_max_duration_s)
