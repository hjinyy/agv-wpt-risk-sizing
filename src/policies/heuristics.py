from .base import BaseChargingPolicy, Observation

class C1ThresholdPolicy(BaseChargingPolicy):
    name = "C1"
    allow_opportunity_charging = False
    mandatory_trigger_soc = 0.30
    mandatory_target_soc = 0.70
    def select_opportunity_charging(self, obs: Observation) -> list[tuple[int, int]]:
        return []

class C2IdleFCFSPolicy(BaseChargingPolicy):
    name = "C2"
    allow_opportunity_charging = True
    mandatory_trigger_soc = 0.20
    mandatory_target_soc = 0.90
    def select_opportunity_charging(self, obs: Observation) -> list[tuple[int, int]]:
        if not obs.free_pad_ids: return []
        ids = sorted((i for i in obs.idle_agv_ids if obs.agv_socs[i] < self.mandatory_target_soc),
                     key=lambda i: (obs.agv_socs[i] > 0.20, obs.agv_idle_since_s.get(i, obs.now_s), i))
        return [(i, pad) for i, pad in zip(ids, sorted(obs.free_pad_ids))]

class C3LowSOCPolicy(BaseChargingPolicy):
    name = "C3"
    allow_opportunity_charging = True
    mandatory_trigger_soc = 0.20
    mandatory_target_soc = 0.90
    def select_opportunity_charging(self, obs: Observation) -> list[tuple[int, int]]:
        if not obs.free_pad_ids: return []
        ids = sorted((i for i in obs.idle_agv_ids if obs.agv_socs[i] < self.mandatory_target_soc),
                     key=lambda i: (obs.agv_socs[i] > 0.20, obs.agv_socs[i], i))
        return [(i, pad) for i, pad in zip(ids, sorted(obs.free_pad_ids))]
