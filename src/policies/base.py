from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.entities import Task

@dataclass(frozen=True)
class Observation:
    now_s: float
    agv_socs: dict[int, float]
    agv_idle_since_s: dict[int, float]
    idle_agv_ids: list[int]
    free_pad_ids: list[int]
    pending_tasks: list["Task"]
    wpt_stats: dict[str, float]

class BaseChargingPolicy(ABC):
    name: str = "base"
    allow_opportunity_charging: bool = False
    mandatory_trigger_soc: float = 0.30
    mandatory_target_soc: float = 0.70
    quantum_s: float = 60.0

    @abstractmethod
    def select_opportunity_charging(self, obs: Observation) -> list[tuple[int, int]]:
        """Return AGV/pad assignments for an opportunity charging quantum."""
