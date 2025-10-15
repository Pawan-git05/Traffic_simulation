"""
Modern Visualization Components for Traffic Simulation
Provides real-time graphs, progress bars, and data visualizations.
"""

import pygame
import math
from collections import deque
from ui.theme import theme, graphics

class RealTimeGraph:
    """Real-time line graph for displaying data over time."""
    
    def __init__(self, x, y, width, height, max_points=100):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.max_points = max_points
        
        # Data storage
        self.data_points = deque(maxlen=max_points)
        self.time_points = deque(maxlen=max_points)
        
        # Visual properties
        self.line_color = theme.get_color('accent_primary')
        self.bg_color = theme.get_color('bg_tertiary')
        self.grid_color = theme.get_color('border_dark')
        self.text_color = theme.get_color('text_secondary')
        
        # Animation
        self.animation_timer = 0
    
    def add_data_point(self, value, time=None):
        """Add a new data point to the graph."""
        if time is None:
            time = self.animation_timer
        
        self.data_points.append(value)
        self.time_points.append(time)
    
    def update(self, dt):
        """Update graph animation."""
        self.animation_timer += dt
    
    def draw(self, screen):
        """Draw the real-time graph."""
        if len(self.data_points) < 2:
            return
        
        # Create graph surface
        graph_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw background
        graphics.draw_rounded_rect(graph_surface, self.bg_color, 
                                 pygame.Rect(0, 0, self.width, self.height), 
                                 radius=4)
        
        # Draw grid lines
        self._draw_grid(graph_surface)
        
        # Draw data line
        self._draw_data_line(graph_surface)
        
        # Draw labels
        self._draw_labels(graph_surface)
        
        # Blit to main screen
        screen.blit(graph_surface, (self.x, self.y))
    
    def _draw_grid(self, surface):
        """Draw grid lines for the graph."""
        # Horizontal grid lines
        for i in range(5):
            y = int(self.height * i / 4)
            pygame.draw.line(surface, self.grid_color, (0, y), (self.width, y), 1)
        
        # Vertical grid lines
        for i in range(5):
            x = int(self.width * i / 4)
            pygame.draw.line(surface, self.grid_color, (x, 0), (x, self.height), 1)
    
    def _draw_data_line(self, surface):
        """Draw the data line."""
        if len(self.data_points) < 2:
            return
        
        # Find min and max values
        min_val = min(self.data_points)
        max_val = max(self.data_points)
        val_range = max_val - min_val if max_val != min_val else 1
        
        # Convert data points to screen coordinates
        points = []
        for i, (value, time) in enumerate(zip(self.data_points, self.time_points)):
            x = int(self.width * i / (len(self.data_points) - 1))
            y = int(self.height - (value - min_val) / val_range * self.height)
            points.append((x, y))
        
        # Draw line
        if len(points) > 1:
            pygame.draw.lines(surface, self.line_color, False, points, 2)
        
        # Draw data points
        for point in points:
            pygame.draw.circle(surface, self.line_color, point, 3)
            pygame.draw.circle(surface, theme.get_color('bg_primary'), point, 2)
    
    def _draw_labels(self, surface):
        """Draw axis labels."""
        font = theme.get_font('tiny')
        
        # Y-axis labels
        if self.data_points:
            min_val = min(self.data_points)
            max_val = max(self.data_points)
            
            for i in range(3):
                value = min_val + (max_val - min_val) * i / 2
                text = f"{value:.1f}"
                text_surface = font.render(text, True, self.text_color)
                y = int(self.height * (2 - i) / 2)
                surface.blit(text_surface, (5, y - text_surface.get_height() // 2))

class CircularProgressBar:
    """Modern circular progress bar for displaying percentages."""
    
    def __init__(self, x, y, radius, thickness=8):
        self.x = x
        self.y = y
        self.radius = radius
        self.thickness = thickness
        self.progress = 0.0  # 0.0 to 1.0
        
        # Colors
        self.bg_color = theme.get_color('bg_tertiary')
        self.progress_color = theme.get_color('accent_primary')
        self.text_color = theme.get_color('text_primary')
        
        # Animation
        self.animation_timer = 0
        self.target_progress = 0.0
    
    def set_progress(self, progress):
        """Set the target progress (0.0 to 1.0)."""
        self.target_progress = max(0.0, min(1.0, progress))
    
    def update(self, dt):
        """Update progress animation."""
        self.animation_timer += dt
        
        # Smooth progress animation
        diff = self.target_progress - self.progress
        self.progress += diff * dt * 0.01  # Smooth transition
    
    def draw(self, screen):
        """Draw the circular progress bar."""
        # Create surface for the progress bar
        size = (self.radius + self.thickness) * 2
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        center = (self.radius + self.thickness, self.radius + self.thickness)
        
        # Draw background circle
        pygame.draw.circle(surface, self.bg_color, center, self.radius + self.thickness)
        pygame.draw.circle(surface, theme.get_color('border_light'), center, 
                          self.radius + self.thickness, 2)
        
        # Draw progress arc
        if self.progress > 0:
            start_angle = -90  # Start from top
            end_angle = start_angle + 360 * self.progress
            
            # Draw progress arc
            self._draw_arc(surface, center, self.radius, self.thickness, 
                          start_angle, end_angle, self.progress_color)
        
        # Draw center text
        font = theme.get_font('body')
        text = f"{int(self.progress * 100)}%"
        text_surface = font.render(text, True, self.text_color)
        text_rect = text_surface.get_rect(center=center)
        surface.blit(text_surface, text_rect)
        
        # Blit to main screen
        screen.blit(surface, (self.x - self.radius - self.thickness, 
                             self.y - self.radius - self.thickness))
    
    def _draw_arc(self, surface, center, radius, thickness, start_angle, end_angle, color):
        """Draw an arc with thickness."""
        # Convert angles to radians
        start_rad = math.radians(start_angle)
        end_rad = math.radians(end_angle)
        
        # Draw arc segments
        segments = int(abs(end_angle - start_angle) / 5) + 1
        for i in range(segments):
            angle = start_rad + (end_rad - start_rad) * i / segments
            x1 = center[0] + radius * math.cos(angle)
            y1 = center[1] + radius * math.sin(angle)
            x2 = center[0] + (radius + thickness) * math.cos(angle)
            y2 = center[1] + (radius + thickness) * math.sin(angle)
            
            pygame.draw.line(surface, color, (x1, y1), (x2, y2), thickness)

class StatisticsPanel:
    """Modern statistics panel with multiple visualizations."""
    
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # Create visualizations
        self.queue_graph = RealTimeGraph(x + 10, y + 10, width - 20, 100)
        self.throughput_graph = RealTimeGraph(x + 10, y + 120, width - 20, 100)
        self.congestion_progress = CircularProgressBar(x + width - 80, y + 10, 30)
        
        # Data
        self.queue_data = deque(maxlen=100)
        self.throughput_data = deque(maxlen=100)
        self.last_vehicles_passed = 0
        self.last_time = 0
    
    def update(self, dt, queue_lengths, vehicles_passed, congestion_level):
        """Update statistics with new data."""
        current_time = pygame.time.get_ticks()
        
        # Update queue data
        total_queue = sum(queue_lengths.values())
        self.queue_graph.add_data_point(total_queue, current_time)
        
        # Update throughput data
        if self.last_time > 0:
            time_diff = (current_time - self.last_time) / 1000.0  # Convert to seconds
            if time_diff > 0:
                throughput = (vehicles_passed - self.last_vehicles_passed) / time_diff
                self.throughput_graph.add_data_point(throughput, current_time)
        
        # Update congestion progress
        congestion_values = {"Low": 0.3, "Medium": 0.6, "High": 0.9}
        self.congestion_progress.set_progress(congestion_values.get(congestion_level, 0.3))
        
        # Update visualizations
        self.queue_graph.update(dt)
        self.throughput_graph.update(dt)
        self.congestion_progress.update(dt)
        
        # Store for next update
        self.last_vehicles_passed = vehicles_passed
        self.last_time = current_time
    
    def draw(self, screen):
        """Draw the statistics panel."""
        # Draw panel background
        panel_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        graphics.draw_rounded_rect(screen, theme.get_color('bg_tertiary'), panel_rect, radius=8)
        graphics.draw_rounded_rect(screen, theme.get_color('border_light'), panel_rect, radius=8, border_width=1)
        
        # Draw title
        font = theme.get_font('subheader')
        title_text = "Real-time Statistics"
        title_surface = font.render(title_text, True, theme.get_color('text_primary'))
        screen.blit(title_surface, (self.x + 10, self.y + 5))
        
        # Draw visualizations
        self.queue_graph.draw(screen)
        self.throughput_graph.draw(screen)
        self.congestion_progress.draw(screen)
        
        # Draw labels
        self._draw_labels(screen)
    
    def _draw_labels(self, screen):
        """Draw labels for the visualizations."""
        font = theme.get_font('tiny')
        
        # Queue length label
        queue_label = "Queue Length"
        queue_surface = font.render(queue_label, True, theme.get_color('text_secondary'))
        screen.blit(queue_surface, (self.x + 10, self.y + 115))
        
        # Throughput label
        throughput_label = "Throughput (veh/s)"
        throughput_surface = font.render(throughput_label, True, theme.get_color('text_secondary'))
        screen.blit(throughput_surface, (self.x + 10, self.y + 225))
        
        # Congestion label
        congestion_label = "Congestion"
        congestion_surface = font.render(congestion_label, True, theme.get_color('text_secondary'))
        screen.blit(congestion_surface, (self.x + self.width - 80, self.y + 5))
