from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .traffic import Intersection, Lane, Direction


class Scheduler:
    def select_lane(self, intersection: Intersection) -> Optional[Lane]:
        raise NotImplementedError

    def green_duration_ms(self, lane: Lane) -> int:
        return 4000


@dataclass
class RoundRobinScheduler(Scheduler):
    last_direction: int = Direction.WEST  # so first call starts at NORTH

    def select_lane(self, intersection: Intersection) -> Optional[Lane]:
        if not intersection.lanes:
            return None
        start = (self.last_direction + 1) % 4
        for i in range(4):
            dir_idx = (start + i) % 4
            lane = next((l for l in intersection.lanes if l.direction == dir_idx), None)
            if lane and len(lane) > 0:
                self.last_direction = dir_idx
                return lane
        # nothing queued, just rotate
        self.last_direction = start
        return next((l for l in intersection.lanes if l.direction == self.last_direction), None)


@dataclass
class PriorityScheduler(Scheduler):
    # Prefer lanes with emergency vehicles first (AMBULANCE at head), else max queue length
    def select_lane(self, intersection: Intersection) -> Optional[Lane]:
        best: Optional[Lane] = None
        best_score = -1
        for lane in intersection.lanes:
            if len(lane) == 0:
                continue
            head = lane.queue[0]
            emergency = 1 if getattr(head, "kind", None) and head.kind.name == "AMBULANCE" else 0
            score = emergency * 1000 + len(lane)
            if score > best_score:
                best_score = score
                best = lane
        return best

    def green_duration_ms(self, lane: Lane) -> int:
        # Short burst if emergency to minimize blocking
        head = lane.queue[0] if len(lane) else None
        if head and head.kind.name == "AMBULANCE":
            return 1500
        # Longer for busier lanes
        return min(7000, 2500 + len(lane) * 300)


@dataclass
class AdaptiveScheduler(Scheduler):
    # Dynamic: adjust based on lane density using proportional control
    def select_lane(self, intersection: Intersection) -> Optional[Lane]:
        if not intersection.lanes:
            return None
        return max(intersection.lanes, key=lambda l: len(l))

    def green_duration_ms(self, lane: Lane) -> int:
        return min(8000, 2000 + len(lane) * 400)


