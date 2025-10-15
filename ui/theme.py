"""
Modern UI Theme System for Traffic Simulation
Provides consistent colors, fonts, and styling throughout the application.
"""

import pygame
import os

class ModernTheme:
    """Modern dark theme with accent colors and consistent styling."""
    
    # Color Palette - Dark Mode Aesthetic
    COLORS = {
        # Background colors
        'bg_primary': (15, 15, 25),      # Deep dark blue
        'bg_secondary': (25, 25, 35),    # Slightly lighter dark
        'bg_tertiary': (35, 35, 45),     # Even lighter for cards
        'bg_road': (30, 30, 40),         # Road surface
        'bg_intersection': (40, 40, 50), # Intersection area
        
        # Text colors
        'text_primary': (255, 255, 255),   # Pure white
        'text_secondary': (200, 200, 210), # Light gray
        'text_muted': (150, 150, 160),     # Muted gray
        'text_accent': (100, 200, 255),    # Light blue accent
        
        # Accent colors
        'accent_primary': (100, 200, 255),   # Light blue
        'accent_secondary': (255, 200, 100), # Orange
        'accent_success': (100, 255, 150),   # Green
        'accent_warning': (255, 200, 50),    # Yellow
        'accent_error': (255, 100, 100),     # Red
        
        # Traffic light colors with glow effects
        'light_red': (255, 50, 50),
        'light_yellow': (255, 255, 50),
        'light_green': (50, 255, 50),
        'light_red_glow': (255, 100, 100),
        'light_yellow_glow': (255, 255, 100),
        'light_green_glow': (100, 255, 100),
        
        # Button colors
        'btn_primary': (60, 80, 120),
        'btn_primary_hover': (80, 100, 140),
        'btn_secondary': (80, 80, 100),
        'btn_secondary_hover': (100, 100, 120),
        'btn_danger': (120, 60, 60),
        'btn_danger_hover': (140, 80, 80),
        
        # Vehicle colors (enhanced)
        'vehicle_car': (100, 150, 255),
        'vehicle_bus': (255, 150, 50),
        'vehicle_bike': (150, 255, 150),
        'vehicle_ambulance': (255, 80, 80),
        
        # UI element colors
        'border_light': (100, 100, 120),
        'border_dark': (60, 60, 80),
        'shadow': (0, 0, 0, 100),
        'overlay': (0, 0, 0, 150),
    }
    
    # Font sizes
    FONT_SIZES = {
        'title': 48,
        'header': 32,
        'subheader': 24,
        'body': 18,
        'small': 14,
        'tiny': 12,
    }
    
    # Spacing and sizing
    SPACING = {
        'xs': 4,
        'sm': 8,
        'md': 16,
        'lg': 24,
        'xl': 32,
        'xxl': 48,
    }
    
    BORDER_RADIUS = {
        'sm': 4,
        'md': 8,
        'lg': 12,
        'xl': 16,
    }
    
    def __init__(self):
        """Initialize the theme system."""
        self.fonts = {}
        self._load_fonts()
    
    def _ensure_font_module(self):
        """Ensure pygame's font module is initialized before loading fonts.
        This allows importing the theme in test environments without needing
        a full pygame.init() or display initialization.
        """
        try:
            # Initialize only the font module if not already initialized
            if not pygame.font.get_init():
                pygame.font.init()
        except Exception:
            # As a last resort, attempt a minimal pygame init; avoid raising
            try:
                if not pygame.get_init():
                    pygame.init()
                if not pygame.font.get_init():
                    pygame.font.init()
            except Exception:
                # Leave initialization as-is; font creation will still raise,
                # but this prevents crashing on import in some environments.
                pass

    def _load_fonts(self):
        """Load fonts for the theme."""
        self._ensure_font_module()
        try:
            # Try to load system fonts
            self.fonts['title'] = pygame.font.Font(None, self.FONT_SIZES['title'])
            self.fonts['header'] = pygame.font.Font(None, self.FONT_SIZES['header'])
            self.fonts['subheader'] = pygame.font.Font(None, self.FONT_SIZES['subheader'])
            self.fonts['body'] = pygame.font.Font(None, self.FONT_SIZES['body'])
            self.fonts['small'] = pygame.font.Font(None, self.FONT_SIZES['small'])
            self.fonts['tiny'] = pygame.font.Font(None, self.FONT_SIZES['tiny'])
        except:
            # Fallback to default font
            for size_name, size in self.FONT_SIZES.items():
                self.fonts[size_name] = pygame.font.Font(None, size)
    
    def get_color(self, color_name):
        """Get a color by name."""
        return self.COLORS.get(color_name, (255, 255, 255))
    
    def get_font(self, font_name):
        """Get a font by name."""
        return self.fonts.get(font_name, self.fonts['body'])
    
    def get_spacing(self, spacing_name):
        """Get spacing by name."""
        return self.SPACING.get(spacing_name, 16)
    
    def get_border_radius(self, radius_name):
        """Get border radius by name."""
        return self.BORDER_RADIUS.get(radius_name, 8)

class ModernGraphics:
    """Modern graphics utilities for enhanced visual effects."""
    
    def __init__(self, theme):
        self.theme = theme
    
    def draw_rounded_rect(self, surface, color, rect, radius=8, border_width=0, border_color=None):
        """Draw a rounded rectangle with optional border."""
        if radius <= 0:
            pygame.draw.rect(surface, color, rect)
            if border_width > 0 and border_color:
                pygame.draw.rect(surface, border_color, rect, border_width)
            return
        
        # Create a surface for the rounded rectangle
        temp_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        
        # Draw the main rectangle
        pygame.draw.rect(temp_surface, color, temp_surface.get_rect())
        
        # Draw rounded corners by drawing circles at the corners
        corner_radius = min(radius, rect.width // 2, rect.height // 2)
        
        # Top-left corner
        pygame.draw.circle(temp_surface, (0, 0, 0, 0), (corner_radius, corner_radius), corner_radius)
        # Top-right corner
        pygame.draw.circle(temp_surface, (0, 0, 0, 0), (rect.width - corner_radius, corner_radius), corner_radius)
        # Bottom-left corner
        pygame.draw.circle(temp_surface, (0, 0, 0, 0), (corner_radius, rect.height - corner_radius), corner_radius)
        # Bottom-right corner
        pygame.draw.circle(temp_surface, (0, 0, 0, 0), (rect.width - corner_radius, rect.height - corner_radius), corner_radius)
        
        # Blit the rounded rectangle to the main surface
        surface.blit(temp_surface, rect.topleft)
        
        # Draw border if specified
        if border_width > 0 and border_color:
            self.draw_rounded_rect_border(surface, border_color, rect, radius, border_width)
    
    def draw_rounded_rect_border(self, surface, color, rect, radius, width):
        """Draw a rounded rectangle border."""
        # This is a simplified version - for a full implementation,
        # you'd need to draw arcs for the corners
        pygame.draw.rect(surface, color, rect, width)
    
    def draw_glow_effect(self, surface, color, center, radius, intensity=0.5):
        """Draw a glow effect around a point."""
        # Create a temporary surface for the glow
        glow_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        
        # Draw multiple circles with decreasing alpha for glow effect
        for i in range(int(radius * intensity)):
            alpha = int(255 * (1 - i / (radius * intensity)))
            glow_color = (*color[:3], alpha)
            pygame.draw.circle(glow_surface, glow_color, (radius, radius), radius - i)
        
        # Blit the glow effect
        glow_rect = glow_surface.get_rect(center=center)
        surface.blit(glow_surface, glow_rect)
    
    def draw_gradient_background(self, surface, rect, color1, color2, vertical=True):
        """Draw a gradient background."""
        if vertical:
            for y in range(rect.height):
                ratio = y / rect.height
                r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                pygame.draw.line(surface, (r, g, b), 
                               (rect.x, rect.y + y), 
                               (rect.x + rect.width, rect.y + y))
        else:
            for x in range(rect.width):
                ratio = x / rect.width
                r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                pygame.draw.line(surface, (r, g, b), 
                               (rect.x + x, rect.y), 
                               (rect.x + x, rect.y + rect.height))
    
    def draw_shadow(self, surface, rect, offset=(2, 2), blur=4, color=(0, 0, 0, 100)):
        """Draw a shadow effect behind a rectangle."""
        shadow_rect = rect.move(offset)
        shadow_surface = pygame.Surface((rect.width + blur * 2, rect.height + blur * 2), pygame.SRCALPHA)
        
        # Draw multiple rectangles with decreasing alpha for blur effect
        for i in range(blur):
            alpha = int(color[3] * (1 - i / blur))
            shadow_color = (*color[:3], alpha)
            shadow_rect_blur = pygame.Rect(i, i, rect.width, rect.height)
            pygame.draw.rect(shadow_surface, shadow_color, shadow_rect_blur)
        
        surface.blit(shadow_surface, (shadow_rect.x - blur, shadow_rect.y - blur))
    
    def draw_text_with_shadow(self, surface, text, font, color, pos, shadow_offset=(1, 1), shadow_color=(0, 0, 0, 150)):
        """Draw text with a shadow effect."""
        # Draw shadow
        shadow_pos = (pos[0] + shadow_offset[0], pos[1] + shadow_offset[1])
        shadow_surface = font.render(text, True, shadow_color[:3])
        surface.blit(shadow_surface, shadow_pos)
        
        # Draw main text
        text_surface = font.render(text, True, color)
        surface.blit(text_surface, pos)
    
    def draw_progress_bar(self, surface, rect, progress, bg_color, fill_color, border_color=None, border_width=2):
        """Draw a modern progress bar."""
        # Draw background
        self.draw_rounded_rect(surface, bg_color, rect, radius=4)
        
        # Draw fill
        if progress > 0:
            fill_rect = pygame.Rect(rect.x, rect.y, int(rect.width * progress), rect.height)
            self.draw_rounded_rect(surface, fill_color, fill_rect, radius=4)
        
        # Draw border
        if border_color and border_width > 0:
            self.draw_rounded_rect(surface, border_color, rect, radius=4, border_width=border_width)
    
    def draw_button(self, surface, rect, text, font, bg_color, text_color, hover=False, disabled=False):
        """Draw a modern button with hover effects."""
        # Determine colors based on state
        if disabled:
            button_color = self.theme.get_color('btn_secondary')
            text_color = self.theme.get_color('text_muted')
        elif hover:
            button_color = self.theme.get_color('btn_primary_hover')
        else:
            button_color = bg_color
        
        # Draw button background with rounded corners
        self.draw_rounded_rect(surface, button_color, rect, radius=8)
        
        # Draw border
        border_color = self.theme.get_color('border_light')
        self.draw_rounded_rect(surface, border_color, rect, radius=8, border_width=1)
        
        # Draw text
        text_surface = font.render(text, True, text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        surface.blit(text_surface, text_rect)
        
        # Draw subtle highlight if hovered
        if hover and not disabled:
            highlight_rect = pygame.Rect(rect.x + 2, rect.y + 2, rect.width - 4, 2)
            highlight_color = (255, 255, 255, 50)
            pygame.draw.rect(surface, highlight_color, highlight_rect)

# Global theme instance
theme = ModernTheme()
graphics = ModernGraphics(theme)
