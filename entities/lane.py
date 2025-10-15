"""
Lane class representing a process queue in the OS scheduling analogy.
Each lane manages a queue of vehicles waiting to pass through the intersection.
"""

import pygame
from enum import Enum

class Direction(Enum):
    """Cardinal directions for lanes."""
    NORTH = "north"
    SOUTH = "south"
    EAST = "east"
    WEST = "west"

class Lane:
    """Represents a lane (process queue) in the traffic simulation."""
    
    def __init__(self, direction, x, y, width, height):
        self.direction = direction
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # Vehicle queue
        self.vehicles = []
        self.max_queue_length = 10
        
        # Visual representation
        self.rect = pygame.Rect(x, y, width, height)
        
        # Queue statistics
        self.total_vehicles_processed = 0
        self.average_waiting_time = 0
        self.total_waiting_time = 0
    
    def add_vehicle(self, vehicle):
        """Add a vehicle to the lane queue."""
        if len(self.vehicles) < self.max_queue_length:
            self.vehicles.append(vehicle)
            return True
        return False
    
    def remove_vehicle(self, vehicle):
        """Remove a vehicle from the lane queue."""
        if vehicle in self.vehicles:
            self.vehicles.remove(vehicle)
            self.total_vehicles_processed += 1
            return True
        return False
    
    def get_queue_length(self):
        """Get current queue length."""
        return len(self.vehicles)
    
    def get_spawn_position(self):
        """Get the spawn position for new vehicles in this lane."""
        if self.direction == Direction.NORTH:
            return (self.x + self.width // 2, self.y + self.height - 20)
        elif self.direction == Direction.SOUTH:
            return (self.x + self.width // 2, self.y + 20)
        elif self.direction == Direction.EAST:
            return (self.x + 20, self.y + self.height // 2)
        elif self.direction == Direction.WEST:
            return (self.x + self.width - 20, self.y + self.height // 2)
    
    def get_next_vehicle(self):
        """Get the next vehicle in the queue (FIFO)."""
        if self.vehicles:
            return self.vehicles[0]
        return None
    
    def get_vehicle_by_priority(self):
        """Get the highest priority vehicle in the queue."""
        if not self.vehicles:
            return None
        
        return max(self.vehicles, key=lambda v: v.get_priority())
    
    def update_statistics(self):
        """Update lane statistics."""
        if self.vehicles:
            total_wait = sum(vehicle.get_waiting_time() for vehicle in self.vehicles)
            self.average_waiting_time = total_wait / len(self.vehicles)
        else:
            self.average_waiting_time = 0
    
    def draw(self, screen):
        """Draw the lane and its vehicles."""
        # Draw lane background
        pygame.draw.rect(screen, (40, 40, 40), self.rect)
        
        # Draw lane border
        pygame.draw.rect(screen, (100, 100, 100), self.rect, 2)
        
        # Draw direction indicator with better positioning
        font = pygame.font.Font(None, 20)
        direction_text = self.direction.value.upper()
        text_surface = font.render(direction_text, True, (255, 255, 255))
        
        # Position text based on direction with better spacing
        if self.direction == Direction.NORTH:
            text_rect = text_surface.get_rect(center=(self.x + self.width//2, self.y + 20))
        elif self.direction == Direction.SOUTH:
            text_rect = text_surface.get_rect(center=(self.x + self.width//2, self.y + self.height - 20))
        elif self.direction == Direction.EAST:
            text_rect = text_surface.get_rect(center=(self.x + self.width - 20, self.y + self.height//2))
        elif self.direction == Direction.WEST:
            text_rect = text_surface.get_rect(center=(self.x + 20, self.y + self.height//2))
        
        # Draw background for text to make it more visible
        text_bg_rect = text_rect.inflate(8, 4)
        pygame.draw.rect(screen, (0, 0, 0, 180), text_bg_rect)
        pygame.draw.rect(screen, (255, 255, 255), text_bg_rect, 1)
        
        screen.blit(text_surface, text_rect)
        
        # Draw queue length indicator with better positioning
        queue_font = pygame.font.Font(None, 16)
        queue_text = f"Q: {len(self.vehicles)}"
        queue_surface = queue_font.render(queue_text, True, (255, 255, 0))
        
        if self.direction == Direction.NORTH:
            queue_rect = queue_surface.get_rect(center=(self.x + self.width//2, self.y + 45))
        elif self.direction == Direction.SOUTH:
            queue_rect = queue_surface.get_rect(center=(self.x + self.width//2, self.y + self.height - 45))
        elif self.direction == Direction.EAST:
            queue_rect = queue_surface.get_rect(center=(self.x + self.width - 45, self.y + self.height//2))
        elif self.direction == Direction.WEST:
            queue_rect = queue_surface.get_rect(center=(self.x + 45, self.y + self.height//2))
        
        # Draw background for queue text
        queue_bg_rect = queue_rect.inflate(6, 2)
        pygame.draw.rect(screen, (0, 0, 0, 180), queue_bg_rect)
        pygame.draw.rect(screen, (255, 255, 0), queue_bg_rect, 1)
        
        screen.blit(queue_surface, queue_rect)
    
    def get_congestion_level(self):
        """Get congestion level based on queue length."""
        queue_ratio = len(self.vehicles) / self.max_queue_length
        
        if queue_ratio < 0.3:
            return "Low"
        elif queue_ratio < 0.7:
            return "Medium"
        else:
            return "High"
