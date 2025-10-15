"""
Enhanced Background System for Traffic Simulation
Creates modern road textures, lane markings, and atmospheric effects.
"""

import pygame
import math
import random

class ModernBackground:
    """Creates modern, visually appealing backgrounds for the traffic simulation."""
    
    def __init__(self, width, height, theme):
        self.width = width
        self.height = height
        self.theme = theme
        self.dashboard_width = 300
        
        # Calculate intersection center
        self.available_width = width - self.dashboard_width
        self.center_x = self.available_width // 2
        self.center_y = height // 2
        
        # Road dimensions
        self.road_width = 60
        self.intersection_size = 60
        
        # Animation properties
        self.animation_timer = 0
        self.cloud_positions = []
        self._generate_clouds()
        
        # Create background surfaces
        self.background_surface = None
        self.road_surface = None
        self.intersection_surface = None
        self._create_background()
    
    def _generate_clouds(self):
        """Generate random cloud positions for atmospheric effect."""
        self.cloud_positions = []
        for _ in range(8):
            cloud = {
                'x': random.randint(0, self.available_width),
                'y': random.randint(0, self.height // 3),
                'size': random.randint(20, 40),
                'speed': random.uniform(0.1, 0.3),
                'opacity': random.randint(30, 80)
            }
            self.cloud_positions.append(cloud)
    
    def _create_background(self):
        """Create the main background with gradient sky."""
        self.background_surface = pygame.Surface((self.available_width, self.height))
        
        # Create gradient sky background
        self._draw_sky_gradient()
        
        # Create road surface
        self.road_surface = pygame.Surface((self.available_width, self.height), pygame.SRCALPHA)
        self._draw_roads()
        
        # Create intersection surface
        self.intersection_surface = pygame.Surface((self.available_width, self.height), pygame.SRCALPHA)
        self._draw_intersection()
    
    def _draw_sky_gradient(self):
        """Draw a gradient sky background."""
        # Sky gradient from dark blue at top to lighter at bottom
        sky_top = self.theme.get_color('bg_primary')
        sky_bottom = (sky_top[0] + 20, sky_top[1] + 20, sky_top[2] + 30)
        
        for y in range(self.height):
            ratio = y / self.height
            r = int(sky_top[0] + (sky_bottom[0] - sky_top[0]) * ratio)
            g = int(sky_top[1] + (sky_bottom[1] - sky_top[1]) * ratio)
            b = int(sky_top[2] + (sky_bottom[2] - sky_top[2]) * ratio)
            pygame.draw.line(self.background_surface, (r, g, b), 
                           (0, y), (self.available_width, y))
    
    def _draw_roads(self):
        """Draw modern road surfaces with lane markings."""
        road_color = self.theme.get_color('bg_road')
        
        # Draw horizontal road
        h_road_rect = pygame.Rect(0, self.center_y - self.road_width//2, 
                                self.available_width, self.road_width)
        pygame.draw.rect(self.road_surface, road_color, h_road_rect)
        
        # Draw vertical road
        v_road_rect = pygame.Rect(self.center_x - self.road_width//2, 0, 
                                self.road_width, self.height)
        pygame.draw.rect(self.road_surface, road_color, v_road_rect)
        
        # Draw lane markings
        self._draw_lane_markings()
        
        # Draw road edges
        self._draw_road_edges()
    
    def _draw_lane_markings(self):
        """Draw modern lane markings with dashed lines."""
        marking_color = (255, 255, 255, 200)
        dash_length = 20
        dash_gap = 15
        
        # Horizontal lane markings
        for y in [self.center_y - 2, self.center_y + 2]:
            x = 0
            while x < self.available_width:
                # Draw dash
                pygame.draw.rect(self.road_surface, marking_color, 
                               (x, y, dash_length, 4))
                x += dash_length + dash_gap
        
        # Vertical lane markings
        for x in [self.center_x - 2, self.center_x + 2]:
            y = 0
            while y < self.height:
                # Draw dash
                pygame.draw.rect(self.road_surface, marking_color, 
                               (x, y, 4, dash_length))
                y += dash_length + dash_gap
    
    def _draw_road_edges(self):
        """Draw road edges with subtle shadows."""
        edge_color = (20, 20, 30)
        shadow_color = (0, 0, 0, 50)
        
        # Horizontal road edges
        pygame.draw.rect(self.road_surface, edge_color, 
                        (0, self.center_y - self.road_width//2 - 2, 
                         self.available_width, 2))
        pygame.draw.rect(self.road_surface, edge_color, 
                        (0, self.center_y + self.road_width//2, 
                         self.available_width, 2))
        
        # Vertical road edges
        pygame.draw.rect(self.road_surface, edge_color, 
                        (self.center_x - self.road_width//2 - 2, 0, 
                         2, self.height))
        pygame.draw.rect(self.road_surface, edge_color, 
                        (self.center_x + self.road_width//2, 0, 
                         2, self.height))
    
    def _draw_intersection(self):
        """Draw the intersection area with special markings."""
        intersection_color = self.theme.get_color('bg_intersection')
        
        # Main intersection area
        intersection_rect = pygame.Rect(
            self.center_x - self.intersection_size//2,
            self.center_y - self.intersection_size//2,
            self.intersection_size,
            self.intersection_size
        )
        pygame.draw.rect(self.intersection_surface, intersection_color, intersection_rect)
        
        # Draw intersection border
        border_color = self.theme.get_color('border_light')
        pygame.draw.rect(self.intersection_surface, border_color, intersection_rect, 3)
        
        # Draw crosswalk markings
        self._draw_crosswalks()
        
        # Draw center circle
        center_radius = 15
        pygame.draw.circle(self.intersection_surface, (100, 100, 120), 
                          (self.center_x, self.center_y), center_radius)
        pygame.draw.circle(self.intersection_surface, border_color, 
                          (self.center_x, self.center_y), center_radius, 2)
    
    def _draw_crosswalks(self):
        """Draw crosswalk markings at the intersection."""
        crosswalk_color = (255, 255, 255, 180)
        stripe_width = 3
        stripe_gap = 8
        
        # North crosswalk
        for i in range(0, self.road_width, stripe_width + stripe_gap):
            pygame.draw.rect(self.intersection_surface, crosswalk_color,
                           (self.center_x - 20 + i, self.center_y - self.road_width//2 - 10,
                            stripe_width, 8))
        
        # South crosswalk
        for i in range(0, self.road_width, stripe_width + stripe_gap):
            pygame.draw.rect(self.intersection_surface, crosswalk_color,
                           (self.center_x - 20 + i, self.center_y + self.road_width//2 + 2,
                            stripe_width, 8))
        
        # East crosswalk
        for i in range(0, self.road_width, stripe_width + stripe_gap):
            pygame.draw.rect(self.intersection_surface, crosswalk_color,
                           (self.center_x + self.road_width//2 + 2, self.center_y - 20 + i,
                            8, stripe_width))
        
        # West crosswalk
        for i in range(0, self.road_width, stripe_width + stripe_gap):
            pygame.draw.rect(self.intersection_surface, crosswalk_color,
                           (self.center_x - self.road_width//2 - 10, self.center_y - 20 + i,
                            8, stripe_width))
    
    def update(self, dt):
        """Update background animations."""
        self.animation_timer += dt
        
        # Animate clouds
        for cloud in self.cloud_positions:
            cloud['x'] += cloud['speed']
            if cloud['x'] > self.available_width + cloud['size']:
                cloud['x'] = -cloud['size']
    
    def draw(self, screen):
        """Draw the complete background."""
        # Draw sky background
        screen.blit(self.background_surface, (0, 0))
        
        # Draw animated clouds
        self._draw_clouds(screen)
        
        # Draw roads
        screen.blit(self.road_surface, (0, 0))
        
        # Draw intersection
        screen.blit(self.intersection_surface, (0, 0))
        
        # Draw atmospheric effects
        self._draw_atmospheric_effects(screen)
    
    def _draw_clouds(self, screen):
        """Draw animated clouds."""
        for cloud in self.cloud_positions:
            cloud_color = (200, 200, 220, cloud['opacity'])
            pygame.draw.circle(screen, cloud_color, 
                             (int(cloud['x']), int(cloud['y'])), cloud['size'])
            pygame.draw.circle(screen, cloud_color, 
                             (int(cloud['x'] + cloud['size']//2), int(cloud['y'])), 
                             cloud['size']//2)
            pygame.draw.circle(screen, cloud_color, 
                             (int(cloud['x'] - cloud['size']//2), int(cloud['y'])), 
                             cloud['size']//2)
    
    def _draw_atmospheric_effects(self, screen):
        """Draw subtle atmospheric effects."""
        # Draw subtle grid pattern for depth
        grid_color = (50, 50, 60, 30)
        grid_size = 50
        
        for x in range(0, self.available_width, grid_size):
            pygame.draw.line(screen, grid_color, (x, 0), (x, self.height))
        for y in range(0, self.height, grid_size):
            pygame.draw.line(screen, grid_color, (0, y), (self.available_width, y))
    
    def get_intersection_center(self):
        """Get the center point of the intersection."""
        return (self.center_x, self.center_y)
    
    def get_road_bounds(self):
        """Get the bounds of the road area."""
        return {
            'left': 0,
            'right': self.available_width,
            'top': 0,
            'bottom': self.height,
            'center_x': self.center_x,
            'center_y': self.center_y,
            'road_width': self.road_width,
            'intersection_size': self.intersection_size
        }
