import pygame
import sys
from config import Config
from game_state import GameStateManager
from audio_manager import AudioManager
from monster_truck import MonsterTruckWorld

class BlazeMonsterTruckGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.config = Config()
        self.screen = pygame.display.set_mode((self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT))
        pygame.display.set_caption("Blaze Monster Truck Adventure")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.audio_manager = AudioManager(self.config)
        
        self.state_manager = GameStateManager()
        self.state_manager.add_state('monster_truck', MonsterTruckWorld(self.screen, self.config, self.state_manager, self.audio_manager))
        
        # Start directly in monster truck mode
        self.state_manager.set_state('monster_truck')
    
    def run(self):
        while self.running:
            try:
                dt = self.clock.tick(self.config.FPS) / 1000.0
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            # ESC to quit the game
                            self.running = False
                    
                    self.state_manager.handle_event(event)
                
                self.state_manager.update(dt)
                self.state_manager.draw()
                
                pygame.display.flip()
            
            except Exception as e:
                print(f"Error in game loop: {e}")
                break
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    try:
        game = BlazeMonsterTruckGame()
        game.run()
    except Exception as e:
        print(f"Failed to start Blaze Monster Truck Game: {e}")
        pygame.quit()
        sys.exit(1)