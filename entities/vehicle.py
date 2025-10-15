"""
Vehicle class representing processes in the OS scheduling analogy.
Each vehicle has a type, priority, and movement behavior.
"""

import pygame
import math
from enum import Enum

class VehicleType(Enum):
    """Types of vehicles with different priorities and characteristics."""
    CAR = "car"
    BUS = "bus"
    BIKE = "bike"
    AMBULANCE = "ambulance"

class Vehicle(pygame.sprite.Sprite):
    """Represents a vehicle (process) in the traffic simulation."""
    
    # Vehicle properties by type
    VEHICLE_PROPERTIES = {
        VehicleType.CAR: {
            'speed': 2.0,
            'priority': 2,
            'size': (20, 10),
            'color': (0, 100, 200)
        },
        VehicleType.BUS: {
            'speed': 1.5,
            'priority': 3,
            'size': (25, 12),
            'color': (200, 100, 0)
        },
        VehicleType.BIKE: {
            'speed': 1.0,
            'priority': 1,
            'size': (15, 8),
            'color': (100, 200, 100)
        },
        VehicleType.AMBULANCE: {
            'speed': 3.0,
            'priority': 4,
            'size': (22, 11),
            'color': (200, 0, 0)
        }
    }
    
    def __init__(self, name, vehicle_type, direction, position, sprite_manager=None):
        super().__init__()
        
        self.name = name
        self.vehicle_type = vehicle_type
        self.direction = direction
        self.passed = False
        self.sprite_manager = sprite_manager
        
        # Get properties for this vehicle type
        props = self.VEHICLE_PROPERTIES[vehicle_type]
        self.speed = props['speed']
        self.priority = props['priority']
        self.size = props['size']
        self.color = props['color']
        
        # Position and movement
        self.x, self.y = position
        self.target_x, self.target_y = position
        self.waiting_time = 0
        self.total_waiting_time = 0
        
        # Create sprite surface
        self._create_sprite()
        
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        # Movement state
        self.is_moving = False
        self.is_waiting = False
        self.intersection_entered = False
        self.intersection_exited = False
        
        # Calculate movement direction
        self._calculate_movement_vector()
    
    def _create_sprite(self):
        """Create the vehicle sprite."""
        if self.sprite_manager:
            # Use sprite manager
            self.image = self.sprite_manager.get_sprite(self.vehicle_type, self.direction)
        else:
            # Fallback to simple colored rectangle
            self.image = pygame.Surface(self.size)
            self.image.fill(self.color)
            
            # Add vehicle type text
            font = pygame.font.Font(None, 12)
            text = font.render(self.vehicle_type.value[0].upper(), True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.size[0]//2, self.size[1]//2))
            self.image.blit(text, text_rect)
    
    def update_sprite(self):
        """Update the vehicle sprite (call when direction changes)."""
        self._create_sprite()
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def _calculate_movement_vector(self):
        """Calculate the movement vector based on direction."""
        if self.direction.value == "north":
            self.dx, self.dy = 0, -1
        elif self.direction.value == "south":
            self.dx, self.dy = 0, 1
        elif self.direction.value == "east":
            self.dx, self.dy = 1, 0
        elif self.direction.value == "west":
            self.dx, self.dy = -1, 0
    
    def update(self, dt, traffic_light, lanes):
        """Update vehicle position and state."""
        # Check if vehicle should be moving
        can_move = self._can_move(traffic_light, lanes)
        
        if can_move and not self.is_moving:
            self.is_moving = True
            self.is_waiting = False
        elif not can_move and self.is_moving:
            self.is_moving = False
            self.is_waiting = True
        
        # Update waiting time
        if self.is_waiting:
            self.waiting_time += dt
            self.total_waiting_time += dt
        
        # Move vehicle if allowed
        if self.is_moving:
            self._move(dt)
        
        # Check if vehicle has passed through intersection
        self._check_intersection_status()
    
    def _can_move(self, traffic_light, lanes):
        """Check if vehicle can move based on traffic light and lane status."""
        # Check if traffic light allows movement for this direction
        if not traffic_light.can_move(self.direction):
            return False
        
        # Check if there's space in front (simple collision detection)
        return self._has_space_ahead(lanes)
    
    def _has_space_ahead(self, lanes):
        """Check if there's space ahead of the vehicle."""
        # Simple collision detection - check if any vehicle is too close ahead
        check_distance = 30
        
        for other_vehicle in lanes[self.direction].vehicles:
            if other_vehicle == self:
                continue
            
            # Calculate distance
            dx = other_vehicle.x - self.x
            dy = other_vehicle.y - self.y
            distance = math.sqrt(dx*dx + dy*dy)
            
            # Check if other vehicle is ahead and too close
            if distance < check_distance:
                # Check if it's actually ahead in the movement direction
                dot_product = dx * self.dx + dy * self.dy
                if dot_product > 0:  # Same direction
                    return False
        
        return True
    
    def _move(self, dt):
        """Move the vehicle forward."""
        # Calculate movement based on speed and direction
        # dt is in milliseconds, convert to seconds and scale appropriately
        move_distance = self.speed * (dt / 1000.0) * 60  # Scale for 60 FPS
        
        self.x += self.dx * move_distance
        self.y += self.dy * move_distance
        
        # Update sprite position
        self.rect.center = (self.x, self.y)
    
    def _check_intersection_status(self):
        """Check if vehicle has entered or exited the intersection."""
        center_x = 600  # Half of screen width
        center_y = 400  # Half of screen height
        intersection_size = 60
        
        # Check if vehicle is in intersection area
        in_intersection = (
            abs(self.x - center_x) < intersection_size and 
            abs(self.y - center_y) < intersection_size
        )
        
        if in_intersection and not self.intersection_entered:
            self.intersection_entered = True
        elif not in_intersection and self.intersection_entered and not self.intersection_exited:
            self.intersection_exited = True
            self.passed = True
    
    def has_passed(self):
        """Check if vehicle has completely passed through the intersection."""
        return self.passed
    
    def get_priority(self):
        """Get vehicle priority for scheduling."""
        return self.priority
    
    def get_waiting_time(self):
        """Get current waiting time."""
        return self.waiting_time
    
    def get_total_waiting_time(self):
        """Get total waiting time."""
        return self.total_waiting_time
    
    def reset_waiting_time(self):
        """Reset waiting time (called when vehicle starts moving)."""
        self.waiting_time = 0
