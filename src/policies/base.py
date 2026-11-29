from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.entities import Task

@dataclass(frozen=True)
class ChargeDecision:
    agv_id: int
    pad_id: int
    duration_s: float

@dataclass(frozen=True)
class Observation:
    now_s: float
    agv_socs: dict[int, float]
    agv_idle_since_s: dict[int, float]
    idle_agv_ids: list[int]
    free_pad_ids: list[int]
    pending_tasks: list["Task"]
    wpt_stats: dict[str, float]
    wpt_quantiles: dict[float, float] = field(default_factory=dict)
    expected_task_energy_kwh: float = 0.0
    battery_capacity_kwh: float = 0.0
    soc_min: float = 0.15
    soc_critical: float = 0.20
    soc_max: float = 0.90
    arrival_rate_per_s: float = 0.0

class BaseChargingPolicy(ABC):
    name: str = "base"
    allow_opportunity_charging: bool = False
    mandatory_trigger_soc: float = 0.30
    mandatory_target_soc: float = 0.70
    quantum_s: float = 60.0

    @abstractmethod
    def select_opportunity_charging(self, obs: Observation) -> list[tuple[int, int] | ChargeDecision]:
        """Return AGV/pad pairs or charging decisions for an opportunity quantum."""
