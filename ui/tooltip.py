"""
Tooltip System for Traffic Simulation
Provides contextual help and information on hover.
"""

import pygame
from ui.theme import theme, graphics

class Tooltip:
    """Modern tooltip system with animations and styling."""
    
    def __init__(self):
        self.tooltips = {}
        self.active_tooltip = None
        self.hover_timer = 0
        self.hover_delay = 500  # milliseconds
        self.animation_timer = 0
        self.fade_alpha = 0
    
    def add_tooltip(self, element_id, text, position=None):
        """Add a tooltip for an element."""
        self.tooltips[element_id] = {
            'text': text,
            'position': position,
            'hover_start': None
        }
    
    def update(self, dt, mouse_pos):
        """Update tooltip system."""
        self.animation_timer += dt
        
        # Check for hover
        hovered_element = None
        for element_id, tooltip in self.tooltips.items():
            if tooltip['position'] and tooltip['position'].collidepoint(mouse_pos):
                hovered_element = element_id
                break
        
        if hovered_element and hovered_element != self.active_tooltip:
            # Start hover timer
            if self.tooltips[hovered_element]['hover_start'] is None:
                self.tooltips[hovered_element]['hover_start'] = self.hover_timer
            elif self.hover_timer - self.tooltips[hovered_element]['hover_start'] > self.hover_delay:
                self.active_tooltip = hovered_element
                self.fade_alpha = 0
        elif not hovered_element:
            self.active_tooltip = None
            self.fade_alpha = 0
        
        self.hover_timer += dt
        
        # Update fade animation
        if self.active_tooltip:
            self.fade_alpha = min(255, self.fade_alpha + dt * 0.5)
        else:
            self.fade_alpha = max(0, self.fade_alpha - dt * 0.5)
    
    def draw(self, screen):
        """Draw active tooltip."""
        if not self.active_tooltip or self.fade_alpha <= 0:
            return
        
        tooltip = self.tooltips[self.active_tooltip]
        text = tooltip['text']
        
        # Create tooltip surface
        font = theme.get_font('small')
        text_surface = font.render(text, True, theme.get_color('text_primary'))
        
        # Calculate tooltip dimensions
        padding = 12
        tooltip_width = text_surface.get_width() + padding * 2
        tooltip_height = text_surface.get_height() + padding * 2
        
        # Create tooltip surface with alpha
        tooltip_surface = pygame.Surface((tooltip_width, tooltip_height), pygame.SRCALPHA)
        
        # Draw tooltip background
        bg_color = (*theme.get_color('bg_tertiary'), int(self.fade_alpha))
        graphics.draw_rounded_rect(tooltip_surface, bg_color, 
                                 pygame.Rect(0, 0, tooltip_width, tooltip_height), 
                                 radius=6)
        
        # Draw border
        border_color = (*theme.get_color('border_light'), int(self.fade_alpha))
        graphics.draw_rounded_rect(tooltip_surface, border_color, 
                                 pygame.Rect(0, 0, tooltip_width, tooltip_height), 
                                 radius=6, border_width=1)
        
        # Draw text
        text_color = (*theme.get_color('text_primary'), int(self.fade_alpha))
        text_surface_alpha = font.render(text, True, text_color)
        text_rect = text_surface_alpha.get_rect(center=(tooltip_width//2, tooltip_height//2))
        tooltip_surface.blit(text_surface_alpha, text_rect)
        
        # Position tooltip near mouse
        mouse_pos = pygame.mouse.get_pos()
        tooltip_x = mouse_pos[0] + 15
        tooltip_y = mouse_pos[1] - tooltip_height - 15
        
        # Keep tooltip on screen
        if tooltip_x + tooltip_width > screen.get_width():
            tooltip_x = mouse_pos[0] - tooltip_width - 15
        if tooltip_y < 0:
            tooltip_y = mouse_pos[1] + 15
        
        # Draw tooltip
        screen.blit(tooltip_surface, (tooltip_x, tooltip_y))
        
        # Draw arrow pointing to mouse
        arrow_points = [
            (mouse_pos[0], mouse_pos[1]),
            (tooltip_x + 10, tooltip_y + tooltip_height),
            (tooltip_x + 20, tooltip_y + tooltip_height)
        ]
        arrow_color = (*theme.get_color('bg_tertiary'), int(self.fade_alpha))
        pygame.draw.polygon(screen, arrow_color, arrow_points)

class InteractiveElement:
    """Base class for interactive UI elements with tooltips."""
    
    def __init__(self, element_id, rect, tooltip_text=""):
        self.element_id = element_id
        self.rect = rect
        self.tooltip_text = tooltip_text
        self.hovered = False
        self.clicked = False
    
    def handle_mouse_hover(self, mouse_pos):
        """Handle mouse hover events."""
        self.hovered = self.rect.collidepoint(mouse_pos)
        return self.hovered
    
    def handle_mouse_click(self, mouse_pos, button):
        """Handle mouse click events."""
        if self.rect.collidepoint(mouse_pos) and button == 1:
            self.clicked = True
            return True
        return False
    
    def reset_click(self):
        """Reset click state."""
        self.clicked = False

# Global tooltip system
tooltip_system = Tooltip()
