class GameStateManager:
    def __init__(self):
        self.states = {}
        self.current_state = None
        self.current_state_name = None
    
    def add_state(self, name, state):
        self.states[name] = state
    
    def set_state(self, name):
        if name in self.states:
            if self.current_state:
                self.current_state.exit()
            self.current_state = self.states[name]
            self.current_state_name = name
            self.current_state.enter()
    
    def handle_event(self, event):
        if self.current_state:
            self.current_state.handle_event(event)
    
    def update(self, dt):
        if self.current_state:
            self.current_state.update(dt)
    
    def draw(self):
        if self.current_state:
            self.current_state.draw()

class GameState:
    def __init__(self, screen, config, state_manager):
        self.screen = screen
        self.config = config
        self.state_manager = state_manager
    
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def draw(self):
        pass