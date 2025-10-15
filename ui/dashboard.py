"""
Modern Dashboard UI for displaying simulation statistics and controls.
Shows real-time metrics and algorithm performance with enhanced visuals.
"""

import pygame
import time
import math
from ui.theme import theme, graphics
from ui.visualizations import StatisticsPanel

class Dashboard:
    """UI Dashboard for displaying simulation statistics."""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Dashboard dimensions
        self.dashboard_width = 300
        self.dashboard_height = screen_height
        self.dashboard_x = screen_width - self.dashboard_width
        
        # Use modern theme colors
        self.bg_color = theme.get_color('bg_secondary')
        self.text_color = theme.get_color('text_primary')
        self.accent_color = theme.get_color('accent_primary')
        self.warning_color = theme.get_color('accent_warning')
        self.error_color = theme.get_color('accent_error')
        self.button_color = theme.get_color('btn_primary')
        self.button_hover_color = theme.get_color('btn_primary_hover')
        
        # Use modern theme fonts
        self.title_font = theme.get_font('title')
        self.header_font = theme.get_font('header')
        self.text_font = theme.get_font('body')
        self.small_font = theme.get_font('small')
        
        # Data
        self.current_algorithm = "FCFS"
        self.queue_lengths = {}
        self.vehicles_passed = 0
        self.congestion_level = "Low"
        self.start_time = time.time()
        
        # Animation
        self.blink_timer = 0
        self.blink_interval = 1000  # milliseconds
        self.animation_timer = 0
        self.hover_effects = {}
        
        # Window state
        self.is_fullscreen = False
        self.is_minimized = False
        
        # Button states for highlighting
        self.button_states = {
            'minimize': False,
            'fullscreen': False,
            'back': False
        }
        
        # Problem scenario information
        self.current_problem = "none"
        self.algorithm_explanations = {
            "FCFS": "First-Come-First-Served: Vehicles are processed in the order they arrive at the intersection, like a simple queue.",
            "Round Robin": "Round Robin: Each direction gets equal time slices to pass vehicles, ensuring fair treatment.",
            "Priority": "Priority: Emergency vehicles and high-priority traffic get preference over regular vehicles.",
            "Dynamic": "Dynamic: Algorithm adapts based on queue length and waiting time to optimize traffic flow."
        }
        
        # Statistics panel
        self.stats_panel = StatisticsPanel(
            self.dashboard_x + 10, 
            self.dashboard_height - 250, 
            self.dashboard_width - 20, 
            240
        )
    
    def update(self, algorithm, queue_lengths, vehicles_passed, congestion_level, problem_scenario="none"):
        """Update dashboard data."""
        self.current_algorithm = algorithm
        self.queue_lengths = queue_lengths
        self.vehicles_passed = vehicles_passed
        self.congestion_level = congestion_level
        self.current_problem = problem_scenario
        
        # Update statistics panel
        self.stats_panel.update(16, queue_lengths, vehicles_passed, congestion_level)  # 16ms = ~60fps
    
    def draw(self, screen):
        """Draw the modern dashboard on screen."""
        # Draw dashboard background with modern styling
        dashboard_rect = pygame.Rect(
            self.dashboard_x, 0, 
            self.dashboard_width, self.dashboard_height
        )
        
        # Draw gradient background
        graphics.draw_gradient_background(screen, dashboard_rect, 
                                        self.bg_color, 
                                        theme.get_color('bg_tertiary'))
        
        # Draw modern border
        border_color = theme.get_color('border_light')
        graphics.draw_rounded_rect(screen, border_color, dashboard_rect, 
                                 radius=0, border_width=2)
        
        # Draw subtle shadow
        graphics.draw_shadow(screen, dashboard_rect, offset=(2, 2), blur=4)
        
        # Draw sections
        y_offset = 20
        y_offset = self._draw_title(screen, y_offset)
        y_offset = self._draw_window_controls(screen, y_offset)
        y_offset = self._draw_back_button(screen, y_offset)
        y_offset = self._draw_algorithm_info(screen, y_offset)
        y_offset = self._draw_problem_scenario_info(screen, y_offset)
        y_offset = self._draw_algorithm_explanation(screen, y_offset)
        y_offset = self._draw_queue_info(screen, y_offset)
        y_offset = self._draw_statistics(screen, y_offset)
        y_offset = self._draw_congestion_indicator(screen, y_offset)
        y_offset = self._draw_controls(screen, y_offset)
        y_offset = self._draw_performance_metrics(screen, y_offset)
        
        # Draw statistics panel
        self.stats_panel.draw(screen)
    
    def _draw_title(self, screen, y_offset):
        """Draw modern dashboard title with effects."""
        title_text = "Traffic Simulation"
        subtitle_text = "OS Scheduling Demo"
        
        # Draw title with shadow and glow effect
        title_pos = (self.dashboard_x + 15, y_offset)
        graphics.draw_text_with_shadow(screen, title_text, self.title_font, 
                                     self.accent_color, title_pos)
        
        # Draw subtitle
        subtitle_pos = (self.dashboard_x + 15, y_offset + 35)
        graphics.draw_text_with_shadow(screen, subtitle_text, self.text_font, 
                                     self.text_color, subtitle_pos)
        
        # Draw decorative line
        line_y = y_offset + 60
        line_color = theme.get_color('accent_primary')
        pygame.draw.line(screen, line_color, 
                        (self.dashboard_x + 15, line_y), 
                        (self.dashboard_x + self.dashboard_width - 15, line_y), 2)
        
        return y_offset + 70
    
    def _draw_algorithm_info(self, screen, y_offset):
        """Draw current algorithm information."""
        # Header
        header_text = "Current Algorithm"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Algorithm name with blinking effect
        algorithm_color = self.accent_color
        if self.current_algorithm == "Priority":
            # Blink for priority algorithm
            self.blink_timer += 16  # Assuming 60 FPS
            if (self.blink_timer // self.blink_interval) % 2:
                algorithm_color = self.warning_color
        
        algorithm_surface = self.text_font.render(
            self.current_algorithm, True, algorithm_color
        )
        screen.blit(algorithm_surface, (self.dashboard_x + 10, y_offset))
        
        return y_offset + 40
    
    def _draw_queue_info(self, screen, y_offset):
        """Draw queue length information."""
        # Header
        header_text = "Queue Lengths"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Queue lengths for each direction
        directions = ['North', 'South', 'East', 'West']
        for direction in directions:
            queue_length = self.queue_lengths.get(direction.lower(), 0)
            
            # Color based on queue length
            if queue_length == 0:
                color = (100, 100, 100)
            elif queue_length < 3:
                color = (0, 255, 0)
            elif queue_length < 6:
                color = self.warning_color
            else:
                color = self.error_color
            
            queue_text = f"{direction}: {queue_length}"
            queue_surface = self.text_font.render(queue_text, True, color)
            screen.blit(queue_surface, (self.dashboard_x + 10, y_offset))
            y_offset += 20
        
        return y_offset + 10
    
    def _draw_statistics(self, screen, y_offset):
        """Draw simulation statistics."""
        # Header
        header_text = "Statistics"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Vehicles passed
        vehicles_text = f"Vehicles Passed: {self.vehicles_passed}"
        vehicles_surface = self.text_font.render(vehicles_text, True, self.text_color)
        screen.blit(vehicles_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 20
        
        # Running time
        running_time = int(time.time() - self.start_time)
        time_text = f"Running Time: {running_time}s"
        time_surface = self.text_font.render(time_text, True, self.text_color)
        screen.blit(time_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 20
        
        # FPS (approximate)
        fps_text = "FPS: ~60"
        fps_surface = self.text_font.render(fps_text, True, self.text_color)
        screen.blit(fps_surface, (self.dashboard_x + 10, y_offset))
        
        return y_offset + 40
    
    def _draw_congestion_indicator(self, screen, y_offset):
        """Draw congestion level indicator."""
        # Header
        header_text = "Congestion Level"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Congestion level text
        congestion_color = self.text_color
        if self.congestion_level == "Medium":
            congestion_color = self.warning_color
        elif self.congestion_level == "High":
            congestion_color = self.error_color
        
        congestion_surface = self.text_font.render(
            self.congestion_level, True, congestion_color
        )
        screen.blit(congestion_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 20
        
        # Congestion bar
        bar_width = 200
        bar_height = 20
        bar_x = self.dashboard_x + 10
        bar_y = y_offset
        
        # Background bar
        pygame.draw.rect(screen, (50, 50, 50), 
                        (bar_x, bar_y, bar_width, bar_height))
        
        # Fill bar based on congestion level
        fill_width = 0
        if self.congestion_level == "Low":
            fill_width = bar_width // 3
            fill_color = (0, 255, 0)
        elif self.congestion_level == "Medium":
            fill_width = (bar_width * 2) // 3
            fill_color = self.warning_color
        else:
            fill_width = bar_width
            fill_color = self.error_color
        
        pygame.draw.rect(screen, fill_color, 
                        (bar_x, bar_y, fill_width, bar_height))
        
        # Bar border
        pygame.draw.rect(screen, (255, 255, 255), 
                        (bar_x, bar_y, bar_width, bar_height), 2)
        
        return y_offset + 40
    
    def _draw_controls(self, screen, y_offset):
        """Draw control instructions."""
        # Header
        header_text = "Controls"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Control instructions
        controls = [
            "1 - FCFS Algorithm",
            "2 - Round Robin",
            "3 - Priority",
            "4 - Dynamic",
            "SPACE - Pause/Resume",
            "ESC - Quit"
        ]
        
        for control in controls:
            control_surface = self.small_font.render(control, True, self.text_color)
            screen.blit(control_surface, (self.dashboard_x + 10, y_offset))
            y_offset += 18
        
        return y_offset + 10
    
    def _draw_performance_metrics(self, screen, y_offset):
        """Draw performance metrics."""
        # Header
        header_text = "Performance"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Calculate throughput
        running_time = max(time.time() - self.start_time, 1)
        throughput = self.vehicles_passed / running_time
        
        throughput_text = f"Throughput: {throughput:.1f} veh/s"
        throughput_surface = self.text_font.render(throughput_text, True, self.text_color)
        screen.blit(throughput_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 20
        
        # Total queue length
        total_queue = sum(self.queue_lengths.values())
        queue_text = f"Total Queue: {total_queue}"
        queue_surface = self.text_font.render(queue_text, True, self.text_color)
        screen.blit(queue_surface, (self.dashboard_x + 10, y_offset))
        
        return y_offset + 30
    
    def _draw_window_controls(self, screen, y_offset):
        """Draw window control buttons."""
        # Header
        header_text = "Window Controls"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Control buttons
        button_width = 80
        button_height = 30
        button_spacing = 10
        
        # Minimize button
        minimize_rect = pygame.Rect(self.dashboard_x + 10, y_offset, button_width, button_height)
        button_color = self.button_hover_color if self.button_states['minimize'] else self.button_color
        pygame.draw.rect(screen, button_color, minimize_rect)
        pygame.draw.rect(screen, self.text_color, minimize_rect, 2)
        minimize_text = self.small_font.render("Minimize", True, self.text_color)
        minimize_text_rect = minimize_text.get_rect(center=minimize_rect.center)
        screen.blit(minimize_text, minimize_text_rect)
        
        # Fullscreen button
        fullscreen_rect = pygame.Rect(self.dashboard_x + 10 + button_width + button_spacing, y_offset, button_width, button_height)
        button_color = self.button_hover_color if self.button_states['fullscreen'] else self.button_color
        pygame.draw.rect(screen, button_color, fullscreen_rect)
        pygame.draw.rect(screen, self.text_color, fullscreen_rect, 2)
        fullscreen_text = self.small_font.render("Fullscreen", True, self.text_color)
        fullscreen_text_rect = fullscreen_text.get_rect(center=fullscreen_rect.center)
        screen.blit(fullscreen_text, fullscreen_text_rect)
        
        return y_offset + 40
    
    def _draw_back_button(self, screen, y_offset):
        """Draw back to menu button."""
        # Back button
        back_rect = pygame.Rect(self.dashboard_x + 10, y_offset, self.dashboard_width - 20, 40)
        button_color = self.warning_color if self.button_states['back'] else self.accent_color
        pygame.draw.rect(screen, button_color, back_rect)
        pygame.draw.rect(screen, self.text_color, back_rect, 2)
        
        back_text = self.text_font.render("← Back to Main Menu", True, self.text_color)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        screen.blit(back_text, back_text_rect)
        
        return y_offset + 50
    
    def _draw_problem_scenario_info(self, screen, y_offset):
        """Draw current problem scenario information."""
        # Header
        header_text = "Problem Scenario"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Problem scenario name
        problem_names = {
            "none": "Normal Operation",
            "deadlock": "Deadlock Scenario",
            "starvation": "Starvation Scenario", 
            "priority_inversion": "Priority Inversion",
            "thrashing": "Thrashing Scenario"
        }
        
        problem_name = problem_names.get(self.current_problem, "Unknown")
        problem_color = self.warning_color if self.current_problem != "none" else self.text_color
        problem_surface = self.text_font.render(problem_name, True, problem_color)
        screen.blit(problem_surface, (self.dashboard_x + 10, y_offset))
        
        return y_offset + 30
    
    def _draw_algorithm_explanation(self, screen, y_offset):
        """Draw algorithm explanation."""
        # Header
        header_text = "Algorithm Explanation"
        header_surface = self.header_font.render(header_text, True, self.text_color)
        screen.blit(header_surface, (self.dashboard_x + 10, y_offset))
        y_offset += 25
        
        # Algorithm explanation
        explanation = self.algorithm_explanations.get(self.current_algorithm, "Unknown algorithm")
        
        # Split long text into multiple lines
        words = explanation.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            test_surface = self.small_font.render(test_line, True, self.text_color)
            if test_surface.get_width() > self.dashboard_width - 20:
                if current_line:
                    lines.append(current_line)
                    current_line = word
                else:
                    lines.append(word)
            else:
                current_line = test_line
        
        if current_line:
            lines.append(current_line)
        
        # Draw lines
        for line in lines[:3]:  # Limit to 3 lines
            line_surface = self.small_font.render(line, True, self.text_color)
            screen.blit(line_surface, (self.dashboard_x + 10, y_offset))
            y_offset += 15
        
        return y_offset + 10
    
    def handle_click(self, pos):
        """Handle mouse clicks on dashboard buttons."""
        x, y = pos
        
        # Check back button
        back_rect = pygame.Rect(self.dashboard_x + 10, 200, self.dashboard_width - 20, 40)
        if back_rect.collidepoint(x, y):
            self.button_states['back'] = not self.button_states['back']
            return "back_to_menu"
        
        # Check minimize button
        minimize_rect = pygame.Rect(self.dashboard_x + 10, 120, 80, 30)
        if minimize_rect.collidepoint(x, y):
            self.button_states['minimize'] = not self.button_states['minimize']
            return "minimize"
        
        # Check fullscreen button
        fullscreen_rect = pygame.Rect(self.dashboard_x + 100, 120, 80, 30)
        if fullscreen_rect.collidepoint(x, y):
            self.button_states['fullscreen'] = not self.button_states['fullscreen']
            return "fullscreen"
        
        return None
    
    def reset_button_states(self):
        """Reset all button states."""
        for button in self.button_states:
            self.button_states[button] = False
