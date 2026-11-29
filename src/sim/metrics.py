from dataclasses import dataclass

@dataclass
class SimulationResult:
    total_tasks: int = 0
    completed_tasks: int = 0
    completion_rate: float = 0.0
    throughput_per_hour: float = 0.0
    mean_waiting_delay_s: float = 0.0
    mean_censored_waiting_delay_s: float = 0.0
    p95_waiting_delay_s: float = 0.0
    mean_tardiness_s: float = 0.0
    urgent_on_time_rate: float = 0.0
    initial_battery_energy_kwh: float = 0.0
    terminal_battery_energy_kwh: float = 0.0
    delivered_energy_kwh: float = 0.0
    wpt_input_kwh: float = 0.0
    wpt_loss_kwh: float = 0.0
    consumed_energy_kwh: float = 0.0
    min_soc: float = 1.0
    mean_terminal_soc: float = 0.0
    energy_balance_error_kwh: float = 0.0
    pad_utilization: float = 0.0
    charging_abort_count: int = 0
    soc_min_violation_count: int = 0
    low_soc_stop_count: int = 0
    solver_mean_ms: float = 0.0
