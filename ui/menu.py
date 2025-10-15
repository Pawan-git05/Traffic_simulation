"""
Modern main menu system for the traffic simulation.
Provides options for algorithm selection, problem scenarios, and vehicle customization.
"""

import pygame
import os
import math
from ui.theme import theme, graphics

class Menu:
    """Main menu system with algorithm and problem selection."""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Use modern theme colors
        self.bg_color = theme.get_color('bg_primary')
        self.title_color = theme.get_color('accent_primary')
        self.text_color = theme.get_color('text_primary')
        self.highlight_color = theme.get_color('accent_secondary')
        self.button_color = theme.get_color('btn_primary')
        self.button_hover_color = theme.get_color('btn_primary_hover')
        
        # Use modern theme fonts
        self.title_font = theme.get_font('title')
        self.header_font = theme.get_font('header')
        self.text_font = theme.get_font('body')
        self.small_font = theme.get_font('small')
        
        # Menu state
        self.current_menu = "main"  # main, algorithm, problem, vehicle, settings
        self.selected_algorithm = "FCFS"
        self.selected_problem = "none"
        self.selected_vehicle_style = "colored"
        self.show_menu = True
        
        # Menu options
        self.algorithms = [
            ("FCFS", "First Come First Served - Processes served in arrival order"),
            ("Round Robin", "Equal time slices for each process"),
            ("Priority", "Higher priority processes served first"),
            ("Dynamic", "Adaptive scheduling based on queue length and waiting time")
        ]
        
        self.problems = [
            ("none", "No specific problem - Normal operation"),
            ("deadlock", "Deadlock Scenario - All processes waiting for each other"),
            ("starvation", "Starvation Scenario - Some processes never get served"),
            ("priority_inversion", "Priority Inversion - Low priority blocks high priority"),
            ("thrashing", "Thrashing - Too many context switches")
        ]
        
        self.vehicle_styles = [
            ("colored", "Colored Rectangles - Simple and fast"),
            ("sprites", "Image Sprites - Realistic vehicle images"),
            ("detailed", "Detailed Shapes - 3D-like appearance")
        ]
        
        # Button definitions
        self.buttons = self._create_buttons()
        
        # Animation
        self.animation_timer = 0
        self.title_glow = 0
        self.button_animations = {}
        self.hover_effects = {}
    
    def _create_buttons(self):
        """Create button definitions for the menu."""
        buttons = {}
        
        # Main menu buttons
        buttons["main"] = [
            {"text": "Start Simulation", "action": "start", "rect": None},
            {"text": "Select Algorithm", "action": "algorithm_menu", "rect": None},
            {"text": "Problem Scenarios", "action": "problem_menu", "rect": None},
            {"text": "Vehicle Style", "action": "vehicle_menu", "rect": None},
            {"text": "Settings", "action": "settings_menu", "rect": None},
            {"text": "Exit", "action": "exit", "rect": None}
        ]
        
        # Algorithm selection buttons
        buttons["algorithm"] = [
            {"text": "Back to Main", "action": "main_menu", "rect": None},
            {"text": "FCFS", "action": "select_fcfs", "rect": None},
            {"text": "Round Robin", "action": "select_rr", "rect": None},
            {"text": "Priority", "action": "select_priority", "rect": None},
            {"text": "Dynamic", "action": "select_dynamic", "rect": None}
        ]
        
        # Problem selection buttons
        buttons["problem"] = [
            {"text": "Back to Main", "action": "main_menu", "rect": None},
            {"text": "Normal Operation", "action": "select_none", "rect": None},
            {"text": "Deadlock Demo", "action": "select_deadlock", "rect": None},
            {"text": "Starvation Demo", "action": "select_starvation", "rect": None},
            {"text": "Priority Inversion", "action": "select_priority_inversion", "rect": None},
            {"text": "Thrashing Demo", "action": "select_thrashing", "rect": None}
        ]
        
        # Vehicle style buttons
        buttons["vehicle"] = [
            {"text": "Back to Main", "action": "main_menu", "rect": None},
            {"text": "Colored Rectangles", "action": "select_colored", "rect": None},
            {"text": "Image Sprites", "action": "select_sprites", "rect": None},
            {"text": "Detailed Shapes", "action": "select_detailed", "rect": None}
        ]
        
        return buttons
    
    def _calculate_button_positions(self, menu_type):
        """Calculate button positions for the current menu."""
        buttons = self.buttons[menu_type]
        start_y = 200
        button_height = 50
        button_width = 300
        button_x = (self.screen_width - button_width) // 2
        spacing = 10
        
        for i, button in enumerate(buttons):
            y = start_y + i * (button_height + spacing)
            button["rect"] = pygame.Rect(button_x, y, button_width, button_height)
    
    def handle_event(self, event):
        """Handle menu events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.current_menu == "main":
                    return "exit"
                else:
                    self.current_menu = "main"
            elif event.key == pygame.K_RETURN:
                return self._handle_enter()
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                return self._handle_click(event.pos)
        
        return None
    
    def _handle_enter(self):
        """Handle Enter key press."""
        # For now, just start simulation
        return "start"
    
    def _handle_click(self, pos):
        """Handle mouse click."""
        if self.current_menu not in self.buttons:
            return None
        
        for button in self.buttons[self.current_menu]:
            if button["rect"] and button["rect"].collidepoint(pos):
                return self._execute_action(button["action"])
        
        return None
    
    def _execute_action(self, action):
        """Execute menu action."""
        if action == "start":
            self.show_menu = False
            return "start_simulation"
        
        elif action == "exit":
            return "exit"
        
        elif action == "main_menu":
            self.current_menu = "main"
        
        elif action == "algorithm_menu":
            self.current_menu = "algorithm"
        
        elif action == "problem_menu":
            self.current_menu = "problem"
        
        elif action == "vehicle_menu":
            self.current_menu = "vehicle"
        
        elif action == "settings_menu":
            self.current_menu = "settings"
        
        # Algorithm selection
        elif action == "select_fcfs":
            self.selected_algorithm = "FCFS"
            return "algorithm_selected"
        elif action == "select_rr":
            self.selected_algorithm = "Round Robin"
            return "algorithm_selected"
        elif action == "select_priority":
            self.selected_algorithm = "Priority"
            return "algorithm_selected"
        elif action == "select_dynamic":
            self.selected_algorithm = "Dynamic"
            return "algorithm_selected"
        
        # Problem selection
        elif action == "select_none":
            self.selected_problem = "none"
            return "problem_selected"
        elif action == "select_deadlock":
            self.selected_problem = "deadlock"
            return "problem_selected"
        elif action == "select_starvation":
            self.selected_problem = "starvation"
            return "problem_selected"
        elif action == "select_priority_inversion":
            self.selected_problem = "priority_inversion"
            return "problem_selected"
        elif action == "select_thrashing":
            self.selected_problem = "thrashing"
            return "problem_selected"
        
        # Vehicle style selection
        elif action == "select_colored":
            self.selected_vehicle_style = "colored"
            return "vehicle_style_selected"
        elif action == "select_sprites":
            self.selected_vehicle_style = "sprites"
            return "vehicle_style_selected"
        elif action == "select_detailed":
            self.selected_vehicle_style = "detailed"
            return "vehicle_style_selected"
        
        return None
    
    def update(self, dt):
        """Update menu animation."""
        self.animation_timer += dt
        self.title_glow = (self.title_glow + dt * 0.002) % (2 * 3.14159)
    
    def draw(self, screen):
        """Draw the modern menu."""
        # Draw gradient background
        background_rect = pygame.Rect(0, 0, self.screen_width, self.screen_height)
        graphics.draw_gradient_background(screen, background_rect, 
                                        self.bg_color, 
                                        theme.get_color('bg_secondary'))
        
        # Draw animated background effects
        self._draw_background_effects(screen)
        
        # Draw animated title
        self._draw_title(screen)
        
        # Draw current menu
        if self.current_menu == "main":
            self._draw_main_menu(screen)
        elif self.current_menu == "algorithm":
            self._draw_algorithm_menu(screen)
        elif self.current_menu == "problem":
            self._draw_problem_menu(screen)
        elif self.current_menu == "vehicle":
            self._draw_vehicle_menu(screen)
        
        # Draw instructions
        self._draw_instructions(screen)
    
    def _draw_background_effects(self, screen):
        """Draw animated background effects."""
        # Draw floating particles
        for i in range(20):
            x = (i * 150 + self.animation_timer * 0.1) % self.screen_width
            y = (i * 100 + self.animation_timer * 0.05) % self.screen_height
            alpha = int(50 + 30 * math.sin(self.animation_timer * 0.001 + i))
            particle_color = (*theme.get_color('accent_primary')[:3], alpha)
            pygame.draw.circle(screen, particle_color, (int(x), int(y)), 3)
    
    def _draw_title(self, screen):
        """Draw modern animated title with effects."""
        # Enhanced glowing effect
        glow_intensity = 0.8 + 0.2 * math.sin(self.title_glow)
        title_color = tuple(int(c * glow_intensity) for c in self.title_color)
        
        title_text = "Traffic Simulation"
        title_pos = (self.screen_width // 2, 80)
        
        # Draw title with shadow and glow
        graphics.draw_text_with_shadow(screen, title_text, self.title_font, 
                                     title_color, title_pos, 
                                     shadow_offset=(3, 3), 
                                     shadow_color=(0, 0, 0, 150))
        
        # Draw subtitle
        subtitle_text = "OS Scheduling Concepts Demo"
        subtitle_pos = (self.screen_width // 2, 120)
        graphics.draw_text_with_shadow(screen, subtitle_text, self.header_font, 
                                     self.text_color, subtitle_pos)
        
        # Draw decorative elements
        self._draw_decorative_elements(screen)
    
    def _draw_main_menu(self, screen):
        """Draw main menu."""
        self._calculate_button_positions("main")
        
        for button in self.buttons["main"]:
            self._draw_button(screen, button)
    
    def _draw_algorithm_menu(self, screen):
        """Draw algorithm selection menu."""
        self._calculate_button_positions("algorithm")
        
        # Draw header
        header_text = "Select Scheduling Algorithm"
        header_surface = self.header_font.render(header_text, True, self.title_color)
        header_rect = header_surface.get_rect(center=(self.screen_width // 2, 150))
        screen.blit(header_surface, header_rect)
        
        # Draw buttons
        for button in self.buttons["algorithm"]:
            self._draw_button(screen, button)
        
        # Draw algorithm descriptions
        self._draw_algorithm_descriptions(screen)
    
    def _draw_problem_menu(self, screen):
        """Draw problem scenario menu."""
        self._calculate_button_positions("problem")
        
        # Draw header
        header_text = "Select Problem Scenario"
        header_surface = self.header_font.render(header_text, True, self.title_color)
        header_rect = header_surface.get_rect(center=(self.screen_width // 2, 150))
        screen.blit(header_surface, header_rect)
        
        # Draw buttons
        for button in self.buttons["problem"]:
            self._draw_button(screen, button)
        
        # Draw problem descriptions
        self._draw_problem_descriptions(screen)
    
    def _draw_vehicle_menu(self, screen):
        """Draw vehicle style menu."""
        self._calculate_button_positions("vehicle")
        
        # Draw header
        header_text = "Select Vehicle Style"
        header_surface = self.header_font.render(header_text, True, self.title_color)
        header_rect = header_surface.get_rect(center=(self.screen_width // 2, 150))
        screen.blit(header_surface, header_rect)
        
        # Draw buttons
        for button in self.buttons["vehicle"]:
            self._draw_button(screen, button)
    
    def _draw_button(self, screen, button):
        """Draw a modern button with enhanced effects."""
        if not button["rect"]:
            return
        
        # Check if mouse is hovering
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = button["rect"].collidepoint(mouse_pos)
        
        # Update hover effects
        button_id = id(button)
        if is_hovered:
            self.hover_effects[button_id] = min(1.0, self.hover_effects.get(button_id, 0) + 0.1)
        else:
            self.hover_effects[button_id] = max(0.0, self.hover_effects.get(button_id, 0) - 0.1)
        
        hover_intensity = self.hover_effects.get(button_id, 0)
        
        # Draw modern button with graphics system
        button_color = self.button_color
        if is_hovered:
            button_color = self.button_hover_color
        
        # Draw button with rounded corners and shadow
        graphics.draw_rounded_rect(screen, button_color, button["rect"], radius=8)
        
        # Draw hover effect
        if hover_intensity > 0:
            highlight_color = tuple(int(c + 20 * hover_intensity) for c in button_color)
            highlight_rect = button["rect"].inflate(-4, -4)
            graphics.draw_rounded_rect(screen, highlight_color, highlight_rect, radius=6)
        
        # Draw border
        border_color = theme.get_color('border_light')
        graphics.draw_rounded_rect(screen, border_color, button["rect"], radius=8, border_width=2)
        
        # Draw text with shadow
        text_color = self.text_color
        if is_hovered:
            text_color = theme.get_color('text_accent')
        
        graphics.draw_text_with_shadow(screen, button["text"], self.text_font, 
                                     text_color, button["rect"].center,
                                     shadow_offset=(1, 1))
    
    def _draw_decorative_elements(self, screen):
        """Draw decorative elements around the title."""
        # Draw corner decorations
        corner_size = 30
        corner_color = theme.get_color('accent_primary')
        
        # Top-left corner
        pygame.draw.line(screen, corner_color, (50, 50), (50 + corner_size, 50), 3)
        pygame.draw.line(screen, corner_color, (50, 50), (50, 50 + corner_size), 3)
        
        # Top-right corner
        pygame.draw.line(screen, corner_color, (self.screen_width - 50, 50), 
                        (self.screen_width - 50 - corner_size, 50), 3)
        pygame.draw.line(screen, corner_color, (self.screen_width - 50, 50), 
                        (self.screen_width - 50, 50 + corner_size), 3)
    
    def _draw_algorithm_descriptions(self, screen):
        """Draw algorithm descriptions."""
        y_start = 400
        for i, (name, description) in enumerate(self.algorithms):
            if name == self.selected_algorithm:
                color = self.highlight_color
            else:
                color = self.text_color
            
            # Algorithm name
            name_surface = self.text_font.render(f"{name}:", True, color)
            screen.blit(name_surface, (50, y_start + i * 60))
            
            # Description
            desc_surface = self.small_font.render(description, True, self.text_color)
            screen.blit(desc_surface, (50, y_start + i * 60 + 25))
    
    def _draw_problem_descriptions(self, screen):
        """Draw problem scenario descriptions."""
        y_start = 400
        for i, (name, description) in enumerate(self.problems):
            if name == self.selected_problem:
                color = self.highlight_color
            else:
                color = self.text_color
            
            # Problem name
            name_surface = self.text_font.render(f"{name.replace('_', ' ').title()}:", True, color)
            screen.blit(name_surface, (50, y_start + i * 60))
            
            # Description
            desc_surface = self.small_font.render(description, True, self.text_color)
            screen.blit(desc_surface, (50, y_start + i * 60 + 25))
    
    def _draw_instructions(self, screen):
        """Draw control instructions."""
        instructions = [
            "Click buttons to navigate",
            "ESC - Back/Exit",
            "Enter - Start Simulation"
        ]
        
        y_pos = self.screen_height - 80
        for instruction in instructions:
            text_surface = self.small_font.render(instruction, True, self.text_color)
            screen.blit(text_surface, (10, y_pos))
            y_pos += 20
    
    def get_selected_algorithm(self):
        """Get the selected algorithm."""
        return self.selected_algorithm
    
    def get_selected_problem(self):
        """Get the selected problem scenario."""
        return self.selected_problem
    
    def get_selected_vehicle_style(self):
        """Get the selected vehicle style."""
        return self.selected_vehicle_style
    
    def is_menu_visible(self):
        """Check if menu should be visible."""
        return self.show_menu
    
    def hide_menu(self):
        """Hide the menu."""
        self.show_menu = False
    
    def show_menu_again(self):
        """Show the menu again."""
        self.show_menu = True
        self.current_menu = "main"
