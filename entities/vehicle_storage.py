"""
Vehicle storage system to prevent overlapping and manage vehicle positioning.
Ensures vehicles don't collide with each other and are properly spaced.
"""

import pygame
from entities.lane import Direction

class VehicleStorage:
    """Manages vehicle positioning to prevent overlapping."""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Vehicle spacing
        self.min_spacing = 25  # Minimum distance between vehicles
        self.lane_spacing = 15  # Spacing within lanes
        
        # Storage for vehicle positions
        self.occupied_positions = set()
        self.vehicle_positions = {}  # vehicle_id -> (x, y)
        
        # Lane-specific storage
        self.lane_queues = {
            Direction.NORTH: [],
            Direction.SOUTH: [],
            Direction.EAST: [],
            Direction.WEST: []
        }
    
    def can_place_vehicle(self, direction, position, vehicle_id=None):
        """Check if a vehicle can be placed at the given position."""
        x, y = position
        
        # Check bounds
        if x < 0 or x > self.screen_width or y < 0 or y > self.screen_height:
            return False
        
        # Check for collisions with other vehicles
        for other_id, (other_x, other_y) in self.vehicle_positions.items():
            if other_id == vehicle_id:
                continue
            
            distance = ((x - other_x) ** 2 + (y - other_y) ** 2) ** 0.5
            if distance < self.min_spacing:
                return False
        
        return True
    
    def place_vehicle(self, vehicle, position):
        """Place a vehicle at the given position."""
        x, y = position
        vehicle_id = id(vehicle)
        
        if self.can_place_vehicle(vehicle.direction, position, vehicle_id):
            self.vehicle_positions[vehicle_id] = (x, y)
            self.occupied_positions.add((x, y))
            self.lane_queues[vehicle.direction].append(vehicle)
            return True
        
        return False
    
    def remove_vehicle(self, vehicle):
        """Remove a vehicle from storage."""
        vehicle_id = id(vehicle)
        
        if vehicle_id in self.vehicle_positions:
            x, y = self.vehicle_positions[vehicle_id]
            self.occupied_positions.discard((x, y))
            del self.vehicle_positions[vehicle_id]
            
            # Remove from lane queue
            if vehicle in self.lane_queues[vehicle.direction]:
                self.lane_queues[vehicle.direction].remove(vehicle)
            
            return True
        
        return False
    
    def update_vehicle_position(self, vehicle, new_position):
        """Update a vehicle's position."""
        vehicle_id = id(vehicle)
        x, y = new_position
        
        if vehicle_id in self.vehicle_positions:
            # Remove old position
            old_x, old_y = self.vehicle_positions[vehicle_id]
            self.occupied_positions.discard((old_x, old_y))
            
            # Check if new position is available
            if self.can_place_vehicle(vehicle.direction, new_position, vehicle_id):
                self.vehicle_positions[vehicle_id] = (x, y)
                self.occupied_positions.add((x, y))
                return True
            else:
                # Restore old position if new one is not available
                self.vehicle_positions[vehicle_id] = (old_x, old_y)
                self.occupied_positions.add((old_x, old_y))
                return False
        
        return False
    
    def get_next_position_in_lane(self, direction, current_position):
        """Get the next available position in a lane."""
        x, y = current_position
        
        # Calculate movement based on direction
        if direction == Direction.NORTH:
            next_y = y - self.lane_spacing
            next_position = (x, next_y)
        elif direction == Direction.SOUTH:
            next_y = y + self.lane_spacing
            next_position = (x, next_y)
        elif direction == Direction.EAST:
            next_x = x + self.lane_spacing
            next_position = (next_x, y)
        elif direction == Direction.WEST:
            next_x = x - self.lane_spacing
            next_position = (next_x, y)
        else:
            return current_position
        
        # Check if position is available
        if self.can_place_vehicle(direction, next_position):
            return next_position
        
        # If not available, try to find a nearby position
        return self._find_nearby_position(direction, current_position)
    
    def _find_nearby_position(self, direction, position):
        """Find a nearby available position."""
        x, y = position
        search_radius = 5
        
        for offset in range(1, search_radius + 1):
            # Try different offsets
            offsets = [
                (0, offset), (0, -offset),
                (offset, 0), (-offset, 0),
                (offset, offset), (-offset, -offset),
                (offset, -offset), (-offset, offset)
            ]
            
            for dx, dy in offsets:
                test_position = (x + dx, y + dy)
                if self.can_place_vehicle(direction, test_position):
                    return test_position
        
        # If no position found, return original
        return position
    
    def get_lane_queue_length(self, direction):
        """Get the number of vehicles in a lane queue."""
        return len(self.lane_queues[direction])
    
    def get_vehicles_in_lane(self, direction):
        """Get all vehicles in a specific lane."""
        return self.lane_queues[direction].copy()
    
    def clear_lane(self, direction):
        """Clear all vehicles from a lane."""
        for vehicle in self.lane_queues[direction]:
            self.remove_vehicle(vehicle)
    
    def get_intersection_vehicles(self):
        """Get vehicles currently in the intersection area."""
        intersection_vehicles = []
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        intersection_radius = 50
        
        for vehicle_id, (x, y) in self.vehicle_positions.items():
            distance = ((x - center_x) ** 2 + (y - center_y) ** 2) ** 0.5
            if distance <= intersection_radius:
                # Find the vehicle object
                for direction in Direction:
                    for vehicle in self.lane_queues[direction]:
                        if id(vehicle) == vehicle_id:
                            intersection_vehicles.append(vehicle)
                            break
        
        return intersection_vehicles
    
    def draw_debug_info(self, screen):
        """Draw debug information about vehicle positions."""
        font = pygame.font.Font(None, 16)
        
        for direction, vehicles in self.lane_queues.items():
            text = f"{direction.value}: {len(vehicles)} vehicles"
            text_surface = font.render(text, True, (255, 255, 255))
            screen.blit(text_surface, (10, 10 + direction.value.count('') * 20))
