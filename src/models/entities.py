from dataclasses import dataclass

@dataclass
class Task:
    task_id: int
    arrival_s: float
    distance_m: float
    is_urgent: bool
    min_service_s: float
    energy_kwh: float
    deadline_s: float

@dataclass
class AGV:
    agv_id: int
    soc: float

@dataclass
class ChargingPad:
    pad_id: int


def create_task(task_id, arrival_s, distance_m, is_urgent, speed_m_s, picking_service_s, staging_service_s, drive_energy_kwh_per_km, aux_power_kw, deadline_kind, urgent_slack_s, normal_slack_s):
    if deadline_kind != "service_time_plus_urgency_slack": raise ValueError(f"Unknown deadline_kind: {deadline_kind}")
    if speed_m_s <= 0: raise ValueError("speed_m_s must be positive")
    service = 2.0*distance_m/speed_m_s + picking_service_s + staging_service_s
    energy = drive_energy_kwh_per_km*(2.0*distance_m/1000.0) + aux_power_kw*(service/3600.0)
    deadline = arrival_s + service + (urgent_slack_s if is_urgent else normal_slack_s)
    if not deadline > arrival_s + service: raise ValueError("deadline must exceed arrival plus minimum service time")
    return Task(task_id, arrival_s, distance_m, is_urgent, service, energy, deadline)
