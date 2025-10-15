from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Tuple


class VehicleType(Enum):
    CAR = auto()
    BIKE = auto()
    BUS = auto()
    AMBULANCE = auto()


@dataclass
class Vehicle:
    vehicle_id: int
    kind: VehicleType
    position: Tuple[float, float]
    velocity_px_per_s: float
    color: Tuple[int, int, int]
    priority: int
    waited_ms: float = 0.0

    def update(self, dt: float) -> None:
        # Simple linear motion on x or y depending on lane setup; actual direction set by lane
        pass


