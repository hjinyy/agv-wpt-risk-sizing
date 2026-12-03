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


def task_travel_terms(distance_m, speed_m_s, drive_energy_kwh_per_km, *,
                      loaded_speed_m_s=None, unloaded_speed_m_s=None, drive_power_kw=None):
    """Return round-trip horizontal travel time and traction energy.

    Legacy configurations retain a single-speed, kWh/km model. Profiled vehicles
    may model an empty outbound leg and loaded return leg with a nominal draw.
    """
    if (loaded_speed_m_s is None) != (unloaded_speed_m_s is None):
        raise ValueError("loaded and unloaded speeds must be provided together")
    if loaded_speed_m_s is None:
        if speed_m_s <= 0:
            raise ValueError("speed_m_s must be positive")
        travel_s = 2.0 * distance_m / speed_m_s
    else:
        if loaded_speed_m_s <= 0 or unloaded_speed_m_s <= 0:
            raise ValueError("loaded and unloaded speeds must be positive")
        travel_s = distance_m / unloaded_speed_m_s + distance_m / loaded_speed_m_s
    if drive_power_kw is None:
        energy_kwh = drive_energy_kwh_per_km * (2.0 * distance_m / 1000.0)
    else:
        if drive_power_kw < 0:
            raise ValueError("drive_power_kw must be nonnegative")
        energy_kwh = drive_power_kw * travel_s / 3600.0
    return travel_s, energy_kwh


def create_task(task_id, arrival_s, distance_m, is_urgent, speed_m_s, picking_service_s, staging_service_s, drive_energy_kwh_per_km, aux_power_kw, deadline_kind, urgent_slack_s, normal_slack_s, *, loaded_speed_m_s=None, unloaded_speed_m_s=None, drive_power_kw=None):
    if deadline_kind != "service_time_plus_urgency_slack": raise ValueError(f"Unknown deadline_kind: {deadline_kind}")
    travel_s, drive_energy = task_travel_terms(
        distance_m, speed_m_s, drive_energy_kwh_per_km,
        loaded_speed_m_s=loaded_speed_m_s, unloaded_speed_m_s=unloaded_speed_m_s,
        drive_power_kw=drive_power_kw)
    service = travel_s + picking_service_s + staging_service_s
    energy = drive_energy + aux_power_kw*(service/3600.0)
    deadline = arrival_s + service + (urgent_slack_s if is_urgent else normal_slack_s)
    if not deadline > arrival_s + service: raise ValueError("deadline must exceed arrival plus minimum service time")
    return Task(task_id, arrival_s, distance_m, is_urgent, service, energy, deadline)
