from __future__ import annotations

import random
import time
from typing import List

import pygame

from .models import Vehicle, VehicleType
from .traffic import Direction, Intersection, Lane, LightState
from .schedulers import AdaptiveScheduler, PriorityScheduler, RoundRobinScheduler, Scheduler
from .assets import AssetManager


class Simulation:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.scheduler: Scheduler = RoundRobinScheduler()
        self.intersection = self._build_intersection()
        self.vehicles: List[Vehicle] = []
        self.next_vehicle_id = 1
        self.spawn_timer_ms = 0
        self.paused = False
        self.speed_scale = 1.0
        self.metrics = {"spawned": 0, "passed": 0, "acc_wait_ms": 0.0}
        self.assets = AssetManager(base_dir=os.path.dirname(os.path.dirname(__file__)))

    def _build_intersection(self) -> Intersection:
        width, height = self.screen.get_size()
        cx, cy = width // 2, height // 2
        lanes = [
            Lane(Direction.NORTH, (cx, 0), (0, 1)),
            Lane(Direction.EAST, (width, cy), (-1, 0)),
            Lane(Direction.SOUTH, (cx, height), (0, -1)),
            Lane(Direction.WEST, (0, cy), (1, 0)),
        ]
        return Intersection(lanes=lanes)

    def set_scheduler(self, scheduler: Scheduler) -> None:
        self.scheduler = scheduler

    def step(self, dt_ms: int) -> None:
        if self.paused:
            return
        dt_ms = int(dt_ms * self.speed_scale)
        # Spawn vehicles
        self.spawn_timer_ms += dt_ms
        if self.spawn_timer_ms >= 800:
            self.spawn_timer_ms = 0
            self._spawn_vehicle()

        # Update light state / scheduling
        self.intersection.step(dt_ms)
        if self.intersection.light_state == LightState.RED:
            lane = self.scheduler.select_lane(self.intersection)
            if lane is not None:
                self.intersection.set_green(lane.direction, self.scheduler.green_duration_ms(lane))

        # Move head-of-line vehicles if green
        for lane in self.intersection.lanes:
            if (
                self.intersection.light_state == LightState.GREEN
                and self.intersection.current_green_direction == lane.direction
                and len(lane) > 0
            ):
                lead = lane.queue[0]
                vx, vy = lane.unit_vector
                speed = lead.velocity_px_per_s
                lead.position = (lead.position[0] + vx * (dt_ms / 1000) * speed, lead.position[1] + vy * (dt_ms / 1000) * speed)
                # If passed center, dequeue
                if self._passed_center(lane, lead.position):
                    lane.dequeue()
                    self.metrics["passed"] += 1
            else:
                # accumulate waiting time for vehicles in red
                for v in lane.queue:
                    v.waited_ms += dt_ms

    def _passed_center(self, lane: Lane, pos: tuple[float, float]) -> bool:
        width, height = self.screen.get_size()
        cx, cy = width // 2, height // 2
        x, y = pos
        if lane.direction == Direction.NORTH:
            return y >= cy
        if lane.direction == Direction.SOUTH:
            return y <= cy
        if lane.direction == Direction.EAST:
            return x <= cx
        if lane.direction == Direction.WEST:
            return x >= cx
        return False

    def _spawn_vehicle(self) -> None:
        lane = random.choice(self.intersection.lanes)
        kind = random.choices([VehicleType.CAR, VehicleType.BIKE, VehicleType.BUS, VehicleType.AMBULANCE], weights=[6, 3, 2, 1])[0]
        color_map = {
            VehicleType.CAR: (70, 150, 255),
            VehicleType.BIKE: (255, 220, 0),
            VehicleType.BUS: (255, 120, 70),
            VehicleType.AMBULANCE: (255, 255, 255),
        }
        color = color_map[kind]
        speed_map = {
            VehicleType.CAR: 140.0,
            VehicleType.BIKE: 120.0,
            VehicleType.BUS: 110.0,
            VehicleType.AMBULANCE: 180.0,
        }
        speed = speed_map[kind]
        if kind == VehicleType.AMBULANCE:
            speed = 180.0
        x0, y0 = lane.origin
        vehicle = Vehicle(
            vehicle_id=self.next_vehicle_id,
            kind=kind,
            position=(float(x0), float(y0)),
            velocity_px_per_s=speed,
            color=color,
            priority=0 if kind == VehicleType.AMBULANCE else 1,
        )
        self.next_vehicle_id += 1
        lane.enqueue(vehicle)
        self.metrics["spawned"] += 1

    def draw(self) -> None:
        # Draw roads
        width, height = self.screen.get_size()
        cx, cy = width // 2, height // 2
        road_color = (50, 50, 55)
        line_color = (210, 210, 210)
        pygame.draw.rect(self.screen, road_color, pygame.Rect(cx - 80, 0, 160, height))
        pygame.draw.rect(self.screen, road_color, pygame.Rect(0, cy - 80, width, 160))
        pygame.draw.line(self.screen, line_color, (0, cy), (width, cy), 2)
        pygame.draw.line(self.screen, line_color, (cx, 0), (cx, height), 2)

        # Draw vehicles
        for lane in self.intersection.lanes:
            offset = 0
            for v in lane.queue:
                x, y = v.position
                sprite = self.assets.get_vehicle_sprite(v.kind, (28, 16))
                if sprite is not None:
                    angle = {Direction.NORTH: 90, Direction.EAST: 180, Direction.SOUTH: -90, Direction.WEST: 0}[lane.direction]
                    rotated = pygame.transform.rotate(sprite, angle)
                    rect = rotated.get_rect(center=(int(x), int(y)))
                    self.screen.blit(rotated, rect.topleft)
                else:
                    rect = pygame.Rect(int(x) - 10, int(y) - 6, 20, 12)
                    pygame.draw.rect(self.screen, v.color, rect)
                offset += 18

        # Draw lights
        light = self.intersection.light_state
        colors = {LightState.RED: (200, 60, 60), LightState.YELLOW: (220, 200, 40), LightState.GREEN: (60, 200, 90)}
        pygame.draw.circle(self.screen, colors[light], (cx + 120, cy - 120), 10)

        # HUD
        font = pygame.font.SysFont(None, 18)
        algo = type(self.scheduler).__name__.replace("Scheduler", "")
        avg_wait = 0.0
        total_waiters = sum(len(l.queue) for l in self.intersection.lanes)
        if total_waiters:
            avg_wait = sum(v.waited_ms for l in self.intersection.lanes for v in l.queue) / total_waiters / 1000.0
        throughput = self.metrics["passed"] / max(1, pygame.time.get_ticks() / 1000.0)
        hud_lines = [
            f"Algo: {algo}  Speed: {self.speed_scale:.1f}x  Paused: {self.paused}",
            f"Spawned: {self.metrics['spawned']}  Passed: {self.metrics['passed']}  TPS: {throughput:.2f}",
            f"Avg wait (queued): {avg_wait:.2f}s",
            "Keys: 1-RR  2-Priority  3-Adaptive  Space-Pause  +/- Speed  R-Reset",
        ]
        for i, text in enumerate(hud_lines):
            surf = font.render(text, True, (235, 235, 240))
            self.screen.blit(surf, (16, 16 + i * 20))

    def handle_key(self, key: int) -> None:
        if key == pygame.K_1:
            self.scheduler = RoundRobinScheduler()
        elif key == pygame.K_2:
            self.scheduler = PriorityScheduler()
        elif key == pygame.K_3:
            self.scheduler = AdaptiveScheduler()
        elif key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key in (pygame.K_PLUS, pygame.K_EQUALS):
            self.speed_scale = min(5.0, self.speed_scale + 0.25)
        elif key == pygame.K_MINUS:
            self.speed_scale = max(0.25, self.speed_scale - 0.25)
        elif key == pygame.K_r:
            self.__init__(self.screen)


