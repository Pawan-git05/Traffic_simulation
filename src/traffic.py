from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Deque, List, Optional, Tuple
from collections import deque

from .models import Vehicle, VehicleType


class LightState:
    RED = 0
    GREEN = 1
    YELLOW = 2


class Direction:
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


@dataclass
class Lane:
    direction: int
    origin: Tuple[int, int]
    unit_vector: Tuple[float, float]
    queue: Deque[Vehicle] = field(default_factory=deque)

    def enqueue(self, vehicle: Vehicle) -> None:
        # Position vehicles with fixed spacing from the origin along negative unit_vector
        gap = 26.0
        vx, vy = self.unit_vector
        idx = len(self.queue)
        x0, y0 = self.origin
        vehicle.position = (x0 - vx * gap * idx, y0 - vy * gap * idx)
        self.queue.append(vehicle)

    def dequeue(self) -> Optional[Vehicle]:
        return self.queue.popleft() if self.queue else None

    def __len__(self) -> int:  # vehicle count
        return len(self.queue)


@dataclass
class Intersection:
    lanes: List[Lane]
    mutex: threading.Lock = field(default_factory=threading.Lock)
    current_green_direction: Optional[int] = None
    light_state: int = LightState.RED
    green_ms: int = 4000
    yellow_ms: int = 800
    elapsed_ms_in_state: int = 0

    def step(self, dt_ms: int) -> None:
        self.elapsed_ms_in_state += dt_ms
        if self.light_state == LightState.GREEN and self.elapsed_ms_in_state >= self.green_ms:
            self.light_state = LightState.YELLOW
            self.elapsed_ms_in_state = 0
        elif self.light_state == LightState.YELLOW and self.elapsed_ms_in_state >= self.yellow_ms:
            self.light_state = LightState.RED
            self.current_green_direction = None
            self.elapsed_ms_in_state = 0

    def set_green(self, direction: int, green_ms: int) -> None:
        self.current_green_direction = direction
        self.green_ms = green_ms
        self.light_state = LightState.GREEN
        self.elapsed_ms_in_state = 0


