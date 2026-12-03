from dataclasses import dataclass
import numpy as np
from .entities import create_task
from .wpt import WPTModel

@dataclass(frozen=True)
class WPTRealization:
    pred_offset_mm: float
    real_offset_mm: float
    real_power_kw: float
    real_eta: float
    is_usable: bool

class ScenarioGenerator:
    def __init__(self, seed, horizon_s=86400.0, arrival_rate_per_hour=90.0, picking_distances_m=(40,50,60,70,80), urgent_ratio=.2, num_agvs=6, init_soc_min=.5, init_soc_max=.8, *, speed_m_s=1.0, picking_service_s=45., staging_service_s=45., drive_energy_kwh_per_km=.2, aux_power_kw=.05, loaded_speed_m_s=None, unloaded_speed_m_s=None, drive_power_kw=None, deadline_kind="service_time_plus_urgency_slack", urgent_slack_s=240., normal_slack_s=480., wpt_model=None, alignment_regime="moderate", prediction_error_enabled=True):
        if not 0 <= urgent_ratio <= 1: raise ValueError("urgent_ratio must be in [0, 1]")
        self.rng=np.random.default_rng(seed); self.horizon_s=horizon_s; self.arrival_rate_per_hour=arrival_rate_per_hour
        self.distances=np.asarray(picking_distances_m); self.urgent_ratio=urgent_ratio; self.num_agvs=num_agvs; self.soc_bounds=(init_soc_min,init_soc_max)
        self.task_params=(speed_m_s,picking_service_s,staging_service_s,drive_energy_kwh_per_km,aux_power_kw,deadline_kind,urgent_slack_s,normal_slack_s)
        self.loaded_speed_m_s=loaded_speed_m_s; self.unloaded_speed_m_s=unloaded_speed_m_s; self.drive_power_kw=drive_power_kw
        self.wpt_model=wpt_model; self.alignment_regime=alignment_regime; self.prediction_error_enabled=prediction_error_enabled

    def generate(self, num_charging_opportunities=0, *, constant_override=None):
        n=self.rng.poisson(self.arrival_rate_per_hour/3600.0*self.horizon_s)
        arrivals=np.sort(self.rng.uniform(0,self.horizon_s,n)); urgent=self.rng.random(n)<self.urgent_ratio
        distances=self.rng.choice(self.distances,n); tasks=[]
        for i,(t,d,u) in enumerate(zip(arrivals,distances,urgent)):
            sp,ps,ss,de,aux,kind,us,ns=self.task_params
            tasks.append(create_task(i,float(t),float(d),bool(u),sp,ps,ss,de,aux,kind,us,ns,
                                     loaded_speed_m_s=self.loaded_speed_m_s,
                                     unloaded_speed_m_s=self.unloaded_speed_m_s,
                                     drive_power_kw=self.drive_power_kw))
        socs=self.rng.uniform(*self.soc_bounds,self.num_agvs)
        model=self.wpt_model or WPTModel()
        pred=model.get_predicted_distribution(self.alignment_regime)
        real=model.get_realized_distribution(self.alignment_regime,self.prediction_error_enabled)
        realizations={}
        if num_charging_opportunities:
            for idx in range(num_charging_opportunities):
                if constant_override is not None:
                    power, eta = (float(constant_override["power_kw"]), float(constant_override["eta"])) if isinstance(constant_override, dict) else map(float, constant_override)
                    realizations[idx]=WPTRealization(0.0,0.0,power,eta,model.is_usable(power))
                    continue
                pi=self.rng.choice(len(pred),p=pred)
                if self.prediction_error_enabled:
                    ri=int(np.clip(pi+self.rng.choice(model.prediction_error_steps,p=model.prediction_error_probabilities),0,len(pred)-1))
                else:
                    ri=int(pi)
                realizations[idx]=WPTRealization(model.offsets_mm[pi],model.offsets_mm[ri],model.power_kw[ri],model.eta[ri],model.is_usable(model.power_kw[ri]))
        stats={"mean_power_kw":model.mean_power_kw(real),
               "harmonic_mean_power_kw":model.harmonic_mean_power_kw(real),
               "p_min_usable_kw":model.p_min_usable_kw}
        quantiles={eps:model.power_quantile_kw(real,eps) for eps in (.05,.10,.20,.50)}
        if constant_override is not None:
            cp=float(constant_override["power_kw"] if isinstance(constant_override,dict) else constant_override[0])
            stats["mean_power_kw"]=cp; stats["harmonic_mean_power_kw"]=cp
            quantiles={eps:cp for eps in quantiles}
        return {"tasks":tasks,"initial_socs":socs,"wpt_realizations":realizations,"wpt_stats":stats,"wpt_quantiles":quantiles}
