"""
Audio System for Traffic Simulation
Provides sound effects and ambient audio for enhanced user experience.
"""

import pygame
import os
import random

class AudioManager:
    """Manages audio effects and ambient sounds."""
    
    def __init__(self):
        self.sounds = {}
        self.music_playing = False
        self.sound_enabled = True
        self.volume = 0.5
        
        # Initialize pygame mixer
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.audio_available = True
        except pygame.error:
            self.audio_available = False
            print("Audio not available")
    
    def load_sound(self, sound_name, file_path):
        """Load a sound effect."""
        if not self.audio_available:
            return
        
        try:
            # If no file was provided, set a placeholder and return
            if not file_path:
                self.sounds[sound_name] = None
                return
            
            if os.path.exists(file_path):
                self.sounds[sound_name] = pygame.mixer.Sound(file_path)
            else:
                # If file is missing, set a placeholder sound entry
                self.sounds[sound_name] = None
        except pygame.error as e:
            print(f"Error loading sound {sound_name}: {e}")
            self.sounds[sound_name] = None
    
    def _create_tone_sound(self, frequency=440, duration=0.1):
        """Create a simple tone sound."""
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = []
        
        for i in range(frames):
            time = float(i) / sample_rate
            wave = 4096 * pygame.math.Vector2(1, 0).rotate(time * frequency * 2 * 3.14159).x
            arr.append([int(wave), int(wave)])
        
        sound = pygame.sndarray.make_sound(pygame.array.array('i', arr))
        return sound
    
    def play_sound(self, sound_name, volume=None):
        """Play a sound effect."""
        if not self.audio_available or not self.sound_enabled:
            return
        
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            # Skip if this is a placeholder (None) or synthesis failed
            if sound is None:
                return
            if volume is not None:
                sound.set_volume(volume)
            else:
                sound.set_volume(self.volume)
            sound.play()
    
    def play_ambient_sound(self, sound_name, loops=-1):
        """Play ambient background sound."""
        if not self.audio_available or not self.sound_enabled:
            return
        
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            sound.set_volume(self.volume * 0.3)  # Lower volume for ambient
            sound.play(loops)
    
    def stop_all_sounds(self):
        """Stop all playing sounds."""
        if self.audio_available:
            pygame.mixer.stop()
    
    def set_volume(self, volume):
        """Set master volume (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.volume)
    
    def toggle_sound(self):
        """Toggle sound on/off."""
        self.sound_enabled = not self.sound_enabled
        if not self.sound_enabled:
            self.stop_all_sounds()
        return self.sound_enabled

class TrafficAudioManager(AudioManager):
    """Specialized audio manager for traffic simulation."""
    
    def __init__(self):
        super().__init__()
        self._load_traffic_sounds()
    
    def _load_traffic_sounds(self):
        """Load traffic-specific sound effects."""
        # Register sound keys; if audio isn't available, placeholders remain None
        self.load_sound("light_change", None)
        self.load_sound("vehicle_pass", None)
        self.load_sound("congestion_alert", None)
        self.load_sound("button_click", None)
        self.load_sound("menu_hover", None)
        self.load_sound("ambient_traffic", None)
        
        # If audio is available, optionally synthesize simple tones
        if self.audio_available:
            try:
                self.sounds["light_change"] = self._create_tone_sound(800, 0.2)
                self.sounds["vehicle_pass"] = self._create_tone_sound(300, 0.1)
                self.sounds["congestion_alert"] = self._create_tone_sound(200, 0.5)
                self.sounds["button_click"] = self._create_tone_sound(1000, 0.05)
                self.sounds["menu_hover"] = self._create_tone_sound(1200, 0.03)
                self.sounds["ambient_traffic"] = self._create_ambient_traffic_sound()
            except Exception:
                # If synthesis fails (e.g., missing numpy), keep placeholders
                pass
    
    def _create_ambient_traffic_sound(self):
        """Create ambient traffic noise."""
        sample_rate = 22050
        duration = 2.0  # 2 seconds loop
        frames = int(duration * sample_rate)
        arr = []
        
        for i in range(frames):
            time = float(i) / sample_rate
            # Mix multiple frequencies for traffic noise
            noise = 0
            for freq in [100, 150, 200, 300, 400]:
                wave = 0.1 * pygame.math.Vector2(1, 0).rotate(time * freq * 2 * 3.14159).x
                noise += wave
            
            # Add some randomness
            noise += random.uniform(-0.1, 0.1)
            wave = int(noise * 1000)
            arr.append([wave, wave])
        
        return pygame.sndarray.make_sound(pygame.array.array('i', arr))
    
    def play_light_change(self):
        """Play sound for traffic light change."""
        self.play_sound("light_change", 0.3)
    
    def play_vehicle_pass(self):
        """Play sound for vehicle passing through."""
        self.play_sound("vehicle_pass", 0.2)
    
    def play_congestion_alert(self):
        """Play sound for congestion alert."""
        self.play_sound("congestion_alert", 0.4)
    
    def play_button_click(self):
        """Play sound for button click."""
        self.play_sound("button_click", 0.5)
    
    def play_menu_hover(self):
        """Play sound for menu hover."""
        self.play_sound("menu_hover", 0.3)
    
    def start_ambient_traffic(self):
        """Start ambient traffic sound."""
        if not self.music_playing:
            self.play_ambient_sound("ambient_traffic", -1)
            self.music_playing = True
    
    def stop_ambient_traffic(self):
        """Stop ambient traffic sound."""
        self.stop_all_sounds()
        self.music_playing = False

# Global audio manager
audio_manager = TrafficAudioManager()
