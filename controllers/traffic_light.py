"""
Enhanced Traffic Light Controller with modern visual effects.
Represents the CPU scheduler's control over process execution states.
"""

import pygame
import time
import math
from entities.lane import Direction
from ui.theme import theme, graphics

class TrafficLightController:
    """Controls traffic lights and manages intersection states with modern visuals."""
    
    def __init__(self, scheduler):
        self.scheduler = scheduler
        
        # Light states
        self.light_states = {
            Direction.NORTH: 'red',
            Direction.SOUTH: 'red',
            Direction.EAST: 'red',
            Direction.WEST: 'red'
        }
        
        # Enhanced light colors with glow
        self.colors = {
            'red': theme.get_color('light_red'),
            'yellow': theme.get_color('light_yellow'),
            'green': theme.get_color('light_green')
        }
        
        self.glow_colors = {
            'red': theme.get_color('light_red_glow'),
            'yellow': theme.get_color('light_yellow_glow'),
            'green': theme.get_color('light_green_glow')
        }
        
        # Timing
        self.yellow_duration = 1000  # milliseconds
        self.last_state_change = time.time() * 1000
        
        # Enhanced visual properties
        self.light_size = 25
        self.glow_size = 40
        self.light_positions = self._calculate_light_positions()
        
        # Animation properties
        self.animation_timer = 0
        self.blink_timer = 0
        self.glow_intensity = 1.0
    
    def _calculate_light_positions(self):
        """Calculate positions for traffic lights around the intersection."""
        # Use the same centering logic as the main simulation
        screen_width = 1200
        screen_height = 800
        dashboard_width = 300
        available_width = screen_width - dashboard_width
        center_x = available_width // 2
        center_y = screen_height // 2
        offset = 80
        
        return {
            Direction.NORTH: (center_x - 10, center_y - offset),
            Direction.SOUTH: (center_x - 10, center_y + offset - 20),
            Direction.EAST: (center_x + offset - 20, center_y - 10),
            Direction.WEST: (center_x - offset, center_y - 10)
        }
    
    def update(self, dt):
        """Update traffic light states and animations."""
        current_time = time.time() * 1000
        
        # Update animation timers
        self.animation_timer += dt
        self.blink_timer += dt
        
        # Get current green direction from scheduler
        current_green = self.scheduler.current_green_direction
        
        if current_green:
            # Set all lights to red except the current green direction
            for direction in Direction:
                if direction.value == current_green:
                    self.light_states[direction] = 'green'
                else:
                    self.light_states[direction] = 'red'
        else:
            # All red when no direction is selected
            for direction in Direction:
                self.light_states[direction] = 'red'
        
        # Update glow intensity with pulsing effect
        self.glow_intensity = 0.8 + 0.2 * math.sin(self.animation_timer * 0.003)
    
    def can_move(self, direction):
        """Check if vehicles in a direction can move."""
        return self.light_states[direction] == 'green'
    
    def get_light_state(self, direction):
        """Get the current light state for a direction."""
        return self.light_states[direction]
    
    def draw(self, screen):
        """Draw traffic lights on the screen with modern effects."""
        for direction, position in self.light_positions.items():
            self._draw_single_light(screen, direction, position)
    
    def _draw_single_light(self, screen, direction, position):
        """Draw a single traffic light with glow effects."""
        x, y = position
        state = self.light_states[direction]
        color = self.colors[state]
        glow_color = self.glow_colors[state]
        
        # Draw glow effect for active lights
        if state == 'green':
            # Enhanced glow for green lights
            glow_radius = int(self.glow_size * self.glow_intensity)
            graphics.draw_glow_effect(screen, glow_color, (x, y), glow_radius, 0.6)
        
        # Draw light housing with modern styling
        housing_radius = self.light_size + 8
        housing_color = theme.get_color('bg_tertiary')
        pygame.draw.circle(screen, housing_color, (x, y), housing_radius)
        
        # Draw housing border
        border_color = theme.get_color('border_light')
        pygame.draw.circle(screen, border_color, (x, y), housing_radius, 2)
        
        # Draw inner shadow
        shadow_color = (0, 0, 0, 100)
        pygame.draw.circle(screen, shadow_color, (x - 2, y - 2), self.light_size + 2)
        
        # Draw active light with enhanced color
        light_color = color
        if state == 'green':
            # Add pulsing effect for green lights
            pulse = 0.9 + 0.1 * math.sin(self.animation_timer * 0.005)
            light_color = tuple(int(c * pulse) for c in color)
        
        pygame.draw.circle(screen, light_color, (x, y), self.light_size)
        
        # Draw light border with gradient effect
        pygame.draw.circle(screen, (255, 255, 255), (x, y), self.light_size, 3)
        pygame.draw.circle(screen, (200, 200, 200), (x, y), self.light_size, 1)
        
        # Draw direction label with modern styling
        font = theme.get_font('small')
        direction_text = direction.value[0].upper()
        
        # Create text with shadow
        text_color = theme.get_color('text_primary')
        graphics.draw_text_with_shadow(screen, direction_text, font, text_color, 
                                     (x - font.size(direction_text)[0]//2, y - font.size(direction_text)[1]//2))
        
        # Draw status indicator
        self._draw_status_indicator(screen, x, y, state)
    
    def _draw_status_indicator(self, screen, x, y, state):
        """Draw a small status indicator below the light."""
        indicator_y = y + self.light_size + 15
        indicator_size = 6
        
        if state == 'green':
            indicator_color = theme.get_color('accent_success')
        elif state == 'yellow':
            indicator_color = theme.get_color('accent_warning')
        else:
            indicator_color = theme.get_color('accent_error')
        
        # Draw pulsing indicator
        pulse_size = int(indicator_size * (0.8 + 0.2 * math.sin(self.animation_timer * 0.008)))
        pygame.draw.circle(screen, indicator_color, (x, indicator_y), pulse_size)
    
    def get_all_states(self):
        """Get all traffic light states."""
        return self.light_states.copy()
    
    def force_all_red(self):
        """Force all lights to red (emergency stop)."""
        for direction in Direction:
            self.light_states[direction] = 'red'
    
    def get_active_directions(self):
        """Get directions with green lights."""
        return [direction for direction, state in self.light_states.items() 
                if state == 'green']
