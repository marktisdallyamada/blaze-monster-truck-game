import pygame

class AudioManager:
    def __init__(self, config):
        self.config = config
        self.sounds = {}
        self.music_playing = False
        
        # Set volumes
        pygame.mixer.music.set_volume(config.MUSIC_VOLUME)
        
        # Create simple placeholder sounds
        self.create_sound_effects()
    
    def create_sound_effects(self):
        # Create simple placeholder sounds without complex audio generation
        # For a production version, you would load actual sound files
        
        # Create a simple sine wave sound
        sample_rate = 22050
        duration = 0.1
        frames = int(duration * sample_rate)
        
        # Create simple sound arrays
        try:
            import array
            
            # Click sound - short beep
            arr = array.array('h')
            for i in range(frames):
                # Simple sine wave
                value = int(1000 * (i % 100 < 50))  # Square wave approximation
                arr.append(value)
                arr.append(value)  # Stereo
            
            self.sounds['click'] = pygame.sndarray.make_sound(arr)
            self.sounds['happy'] = pygame.sndarray.make_sound(arr)  # Reuse for now
            self.sounds['success'] = pygame.sndarray.make_sound(arr)  # Reuse for now
            self.sounds['jump'] = pygame.sndarray.make_sound(arr)  # Reuse for now
            
        except:
            # Fallback: create empty sounds that won't crash
            self.sounds['click'] = None
            self.sounds['happy'] = None
            self.sounds['success'] = None
            self.sounds['jump'] = None
    
    def play_sound(self, sound_name):
        if sound_name in self.sounds and self.sounds[sound_name] is not None:
            sound = self.sounds[sound_name]
            sound.set_volume(self.config.SFX_VOLUME)
            sound.play()
    
    def play_music(self, music_file=None):
        # For now, we'll skip background music to keep it simple
        # In a full implementation, you would load and play music files
        pass
    
    def stop_music(self):
        pygame.mixer.music.stop()
        self.music_playing = False
    
    def set_master_volume(self, volume):
        self.config.MASTER_VOLUME = max(0, min(1, volume))
        pygame.mixer.music.set_volume(self.config.MUSIC_VOLUME * self.config.MASTER_VOLUME)
    
    def set_sfx_volume(self, volume):
        self.config.SFX_VOLUME = max(0, min(1, volume))