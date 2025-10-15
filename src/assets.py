from __future__ import annotations

import os
from typing import Dict, Optional, Tuple

import pygame

from .models import VehicleType


class AssetManager:
    def __init__(self, base_dir: str) -> None:
        self.base_dir = base_dir
        self.cache: Dict[Tuple[VehicleType, Tuple[int, int]], pygame.Surface] = {}

    def get_vehicle_sprite(self, kind: VehicleType, size: Tuple[int, int]) -> Optional[pygame.Surface]:
        key = (kind, size)
        if key in self.cache:
            return self.cache[key]

        filename = {
            VehicleType.CAR: "car.png",
            VehicleType.BIKE: "bike.png",
            VehicleType.BUS: "bus.png",
            VehicleType.AMBULANCE: "ambulance.png",
        }[kind]
        path = os.path.join(self.base_dir, "assets", "vehicles", filename)
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.smoothscale(img, size)
                self.cache[key] = img
                return img
            except Exception:
                return None
        return None


