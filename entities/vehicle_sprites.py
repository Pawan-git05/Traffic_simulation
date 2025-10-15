"""
Enhanced Vehicle sprite system with modern visual styles and animations.
Supports colored rectangles, image sprites, detailed shapes, and particle effects.
"""

import pygame
import os
import math
import random
from entities.vehicle import VehicleType
from ui.theme import theme, graphics

class VehicleSpriteManager:
    """Manages vehicle sprites and visual styles."""
    
    def __init__(self, style="colored"):
        self.style = style
        self.sprites = {}
        self.sprite_cache = {}
        
        # Load sprites based on style
        self._load_sprites()
    
    def _load_sprites(self):
        """Load vehicle sprites based on current style."""
        if self.style == "sprites":
            self._load_image_sprites()
        else:
            self._create_generated_sprites()
    
    def _load_image_sprites(self):
        """Load vehicle sprites from image files."""
        sprite_dir = "assets/vehicles"
        
        # Check if sprite directory exists
        if not os.path.exists(sprite_dir):
            print(f"Sprite directory {sprite_dir} not found. Using generated sprites.")
            self.style = "colored"
            self._create_generated_sprites()
            return
        
        # Load sprites for each vehicle type
        for vehicle_type in VehicleType:
            sprite_path = os.path.join(sprite_dir, f"{vehicle_type.value}.png")
            
            if os.path.exists(sprite_path):
                try:
                    sprite = pygame.image.load(sprite_path)
                    # Scale to appropriate size
                    sprite = pygame.transform.scale(sprite, (30, 20))
                    self.sprites[vehicle_type] = sprite
                except pygame.error as e:
                    print(f"Error loading sprite {sprite_path}: {e}")
                    self._create_fallback_sprite(vehicle_type)
            else:
                self._create_fallback_sprite(vehicle_type)
    
    def _create_fallback_sprite(self, vehicle_type):
        """Create a fallback sprite if image loading fails."""
        size = (30, 20)
        sprite = pygame.Surface(size)
        sprite.fill(self._get_vehicle_color(vehicle_type))
        pygame.draw.rect(sprite, (255, 255, 255), sprite.get_rect(), 2)
        self.sprites[vehicle_type] = sprite
    
    def _create_generated_sprites(self):
        """Create vehicle sprites programmatically."""
        for vehicle_type in VehicleType:
            if self.style == "colored":
                self.sprites[vehicle_type] = self._create_colored_sprite(vehicle_type)
            elif self.style == "detailed":
                self.sprites[vehicle_type] = self._create_detailed_sprite(vehicle_type)
            else:
                self.sprites[vehicle_type] = self._create_colored_sprite(vehicle_type)
    
    def _create_colored_sprite(self, vehicle_type):
        """Create a simple colored rectangle sprite."""
        size = self._get_vehicle_size(vehicle_type)
        sprite = pygame.Surface(size)
        color = self._get_vehicle_color(vehicle_type)
        sprite.fill(color)
        
        # Add border
        pygame.draw.rect(sprite, (255, 255, 255), sprite.get_rect(), 2)
        
        # Add vehicle type letter
        font = pygame.font.Font(None, 16)
        letter = vehicle_type.value[0].upper()
        text = font.render(letter, True, (255, 255, 255))
        text_rect = text.get_rect(center=(size[0]//2, size[1]//2))
        sprite.blit(text, text_rect)
        
        return sprite
    
    def _create_detailed_sprite(self, vehicle_type):
        """Create a detailed 3D-like sprite with modern styling."""
        size = self._get_vehicle_size(vehicle_type)
        sprite = pygame.Surface(size, pygame.SRCALPHA)
        
        # Base color with theme integration
        base_color = self._get_vehicle_color(vehicle_type)
        
        # Create modern 3D effect
        self._draw_modern_vehicle(sprite, size, base_color, vehicle_type)
        
        return sprite
    
    def _draw_modern_vehicle(self, surface, size, base_color, vehicle_type):
        """Draw a modern 3D-like vehicle with enhanced styling."""
        width, height = size
        
        # Create gradient background
        self._draw_vehicle_gradient(surface, size, base_color)
        
        # Main body with rounded corners
        body_rect = pygame.Rect(3, height//4, width-6, height//2)
        graphics.draw_rounded_rect(surface, base_color, body_rect, radius=4)
        
        # Enhanced highlight with gradient
        highlight_color = tuple(min(255, c + 60) for c in base_color)
        highlight_rect = pygame.Rect(3, height//4, width-6, height//6)
        graphics.draw_rounded_rect(surface, highlight_color, highlight_rect, radius=4)
        
        # Modern wheels with depth
        self._draw_modern_wheels(surface, size)
        
        # Vehicle type specific details
        self._draw_vehicle_details(surface, size, vehicle_type)
        
        # Modern border with shadow
        border_color = theme.get_color('border_light')
        graphics.draw_rounded_rect(surface, border_color, surface.get_rect(), radius=6, border_width=2)
    
    def _draw_vehicle_gradient(self, surface, size, base_color):
        """Draw a subtle gradient background for the vehicle."""
        width, height = size
        gradient_color = tuple(max(0, c - 20) for c in base_color)
        
        for y in range(height):
            ratio = y / height
            r = int(gradient_color[0] + (base_color[0] - gradient_color[0]) * ratio)
            g = int(gradient_color[1] + (base_color[1] - gradient_color[1]) * ratio)
            b = int(gradient_color[2] + (base_color[2] - gradient_color[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
    
    def _draw_modern_wheels(self, surface, size):
        """Draw modern wheels with depth and detail."""
        width, height = size
        wheel_color = theme.get_color('bg_primary')
        wheel_highlight = theme.get_color('text_secondary')
        wheel_radius = height//8
        
        # Wheel positions
        wheel_positions = [
            (width//4, height//4),
            (width//4, 3*height//4),
            (3*width//4, height//4),
            (3*width//4, 3*height//4)
        ]
        
        for x, y in wheel_positions:
            # Wheel shadow
            pygame.draw.circle(surface, (0, 0, 0, 50), (x + 1, y + 1), wheel_radius)
            # Main wheel
            pygame.draw.circle(surface, wheel_color, (x, y), wheel_radius)
            # Wheel rim
            pygame.draw.circle(surface, wheel_highlight, (x, y), wheel_radius, 2)
            # Inner wheel detail
            pygame.draw.circle(surface, (60, 60, 70), (x, y), wheel_radius//2)
    
    def _draw_vehicle_details(self, surface, size, vehicle_type):
        """Draw vehicle-specific details with modern styling."""
        width, height = size
        
        if vehicle_type == VehicleType.AMBULANCE:
            # Modern red cross with glow effect
            cross_color = theme.get_color('accent_error')
            cross_center_x, cross_center_y = width//2, height//2
            
            # Cross vertical
            cross_rect = pygame.Rect(cross_center_x-2, cross_center_y-8, 4, 16)
            pygame.draw.rect(surface, cross_color, cross_rect)
            # Cross horizontal
            cross_rect = pygame.Rect(cross_center_x-8, cross_center_y-2, 16, 4)
            pygame.draw.rect(surface, cross_color, cross_rect)
            
            # Add subtle glow
            glow_color = (*cross_color[:3], 100)
            pygame.draw.circle(surface, glow_color, (cross_center_x, cross_center_y), 12)
        
        elif vehicle_type == VehicleType.BUS:
            # Modern windows with reflection
            window_color = theme.get_color('accent_primary')
            for i in range(3):
                window_rect = pygame.Rect(width//6 + i*width//6, height//6, width//8, height//3)
                graphics.draw_rounded_rect(surface, window_color, window_rect, radius=2)
                # Window reflection
                reflection_rect = pygame.Rect(window_rect.x + 1, window_rect.y + 1, window_rect.width//2, 2)
                pygame.draw.rect(surface, (255, 255, 255, 100), reflection_rect)
        
        elif vehicle_type == VehicleType.CAR:
            # Modern windshield with tint
            windshield_color = (150, 200, 255, 150)
            windshield_rect = pygame.Rect(width//3, height//6, width//3, height//4)
            graphics.draw_rounded_rect(surface, windshield_color, windshield_rect, radius=3)
            
            # Headlights
            headlight_color = theme.get_color('accent_warning')
            pygame.draw.circle(surface, headlight_color, (width//6, height//3), 3)
            pygame.draw.circle(surface, headlight_color, (5*width//6, height//3), 3)
        
        elif vehicle_type == VehicleType.BIKE:
            # Bike frame
            frame_color = theme.get_color('text_secondary')
            # Main frame
            pygame.draw.rect(surface, frame_color, (width//2-1, height//4, 2, height//2))
            # Handlebar
            pygame.draw.rect(surface, frame_color, (width//4, height//4, width//2, 2))
            # Seat
            pygame.draw.ellipse(surface, frame_color, (width//2-3, height//2-2, 6, 4))
    
    def _get_vehicle_size(self, vehicle_type):
        """Get the appropriate size for a vehicle type."""
        sizes = {
            VehicleType.CAR: (25, 15),
            VehicleType.BUS: (35, 18),
            VehicleType.BIKE: (20, 12),
            VehicleType.AMBULANCE: (30, 16)
        }
        return sizes.get(vehicle_type, (25, 15))
    
    def _get_vehicle_color(self, vehicle_type):
        """Get the base color for a vehicle type using theme colors."""
        colors = {
            VehicleType.CAR: theme.get_color('vehicle_car'),
            VehicleType.BUS: theme.get_color('vehicle_bus'),
            VehicleType.BIKE: theme.get_color('vehicle_bike'),
            VehicleType.AMBULANCE: theme.get_color('vehicle_ambulance')
        }
        return colors.get(vehicle_type, theme.get_color('text_secondary'))
    
    def get_sprite(self, vehicle_type, direction):
        """Get a sprite for a vehicle type and direction."""
        # Create cache key
        cache_key = (vehicle_type, direction, self.style)
        
        if cache_key in self.sprite_cache:
            return self.sprite_cache[cache_key]
        
        # Get base sprite
        base_sprite = self.sprites.get(vehicle_type, self.sprites[VehicleType.CAR])
        
        # Rotate based on direction
        rotated_sprite = self._rotate_sprite(base_sprite, direction)
        
        # Cache the result
        self.sprite_cache[cache_key] = rotated_sprite
        
        return rotated_sprite
    
    def _rotate_sprite(self, sprite, direction):
        """Rotate sprite based on movement direction."""
        if direction.value == "north":
            return pygame.transform.rotate(sprite, 90)
        elif direction.value == "south":
            return pygame.transform.rotate(sprite, -90)
        elif direction.value == "east":
            return sprite  # No rotation needed
        elif direction.value == "west":
            return pygame.transform.rotate(sprite, 180)
        else:
            return sprite
    
    def set_style(self, style):
        """Change the sprite style."""
        if style != self.style:
            self.style = style
            self.sprite_cache.clear()
            self._load_sprites()
    
    def get_style(self):
        """Get the current sprite style."""
        return self.style
    
    def clear_cache(self):
        """Clear the sprite cache."""
        self.sprite_cache.clear()
