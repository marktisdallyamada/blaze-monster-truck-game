import pygame
import random
import math
from game_state import GameState

class MonsterTruck:
    def __init__(self, x, y, config):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 50
        self.config = config
        self.speed = config.TRUCK_SPEED
        self.jump_power = 0
        self.is_jumping = False
        self.ground_y = y
        self.gravity = 800
        self.max_jump_power = 300
        self.jump_count = 0
        self.max_jumps = 20
        self.show_spring = False
        self.spring_animation_time = 0
        self.aj_animation = "normal"  # "normal", "holding_on", "flip"
        self.aj_animation_time = 0
        self.lets_blaze_timer = 0
        self.show_lets_blaze = False
        self.boosters_active = False
        self.booster_particles = []
        self.animation_time = 0
        self.original_x = x
        self.target_x = x
        self.moving_to_center = False
        self.in_loop = False
        self.loop_angle = 0
        self.loop_center_x = 0
        self.loop_center_y = 0
        self.loop_radius = 50
        self.on_ramp = False
        self.current_ramp = None
        self.ramp_progress = 0  # 0 to 1 as truck goes up ramp
        self.ramp_angle = 0
        self.horizontal_velocity = 0
        self.vertical_velocity = 0
        self.rotation_angle = 0
        
    def jump(self):
        if self.jump_count < self.max_jumps:
            self.jump_power = self.max_jump_power
            self.is_jumping = True
            self.jump_count += 1
            
            # Show spring effect for double jumps and beyond
            if self.jump_count > 1:
                self.show_spring = True
                self.spring_animation_time = 0
            
            # AJ animations based on jump count
            if self.jump_count == 1:
                self.aj_animation = "normal"
            elif self.jump_count <= 5:
                self.aj_animation = "holding_on"
            else:
                self.aj_animation = "flip"
            
            self.aj_animation_time = 0
            
            # Activate boosters and "Let's Blaze" for high jumps
            if self.jump_count >= 10:
                self.boosters_active = True
                self.show_lets_blaze = True
                self.lets_blaze_timer = 0
                self.moving_to_center = True
                # Move to center of screen for dramatic effect
                self.target_x = self.config.SCREEN_WIDTH // 2 - self.width // 2
                self.add_booster_particles()
    
    def start_ramp_ride(self, ramp):
        """Start riding up a ramp"""
        self.on_ramp = True
        self.current_ramp = ramp
        self.ramp_progress = 0
        self.aj_animation = "holding_on"
        self.aj_animation_time = 0
        
        # Calculate actual ramp angle from ramp geometry
        # Ramp goes from (x, y+height) to (x+width, y)
        # Rise = -height (negative because y decreases going up the ramp)
        # Run = width
        self.ramp_angle = math.atan2(-ramp.height, ramp.width)
    
    def ramp_launch(self, ramp_size):
        """Launch from the end of a ramp with realistic physics"""
        # Calculate launch speed based on ramp size
        if ramp_size == "small":
            launch_speed = 200
        elif ramp_size == "medium":
            launch_speed = 250
        elif ramp_size == "large":
            launch_speed = 300
        else:  # big
            launch_speed = 400
        
        # Calculate initial velocity components based on ramp angle
        # For a ramp going up from left to right, we want positive horizontal and negative vertical (upward)
        self.horizontal_velocity = launch_speed * math.cos(self.ramp_angle)
        self.vertical_velocity = -launch_speed * math.sin(self.ramp_angle)  # Negative for upward motion
        
        self.is_jumping = True
        self.jump_power = abs(self.vertical_velocity)  # For compatibility
        self.jump_count = 1
        self.on_ramp = False
        self.current_ramp = None
        self.ramp_progress = 0
        
        # Show spring effect for ramp launches
        self.show_spring = True
        self.spring_animation_time = 0
    
    def start_loop(self, loop_center_x, loop_center_y):
        """Start the loopy loop sequence"""
        self.in_loop = True
        self.loop_center_x = loop_center_x
        self.loop_center_y = loop_center_y
        self.loop_angle = math.pi  # Start at bottom of loop
        self.is_jumping = False
        self.jump_power = 0
        self.aj_animation = "flip"  # AJ gets excited during loops
    
    def add_booster_particles(self):
        # Limit particle count to prevent memory issues
        if len(self.booster_particles) >= 20:
            return
            
        # Add green and blue flame particles from back boosters
        for i in range(min(3, 20 - len(self.booster_particles))):
            color = (0, 255, 0) if i % 2 == 0 else (0, 100, 255)  # Green and blue
            # Use math functions instead of random for stability
            offset_y = math.sin(self.animation_time * 10 + i) * 8
            vel_x = -125 + math.cos(self.animation_time + i) * 25
            vel_y = math.sin(self.animation_time * 2 + i) * 50
            life_val = max(0.1, 0.75 + math.sin(self.animation_time + i) * 0.25)
            size_val = max(1, 11 + int(math.cos(self.animation_time + i) * 3))
            
            particle = {
                'x': float(self.x - 10),
                'y': float(self.y + self.height // 2 + offset_y),
                'vx': float(vel_x),
                'vy': float(vel_y),
                'life': float(life_val),
                'max_life': float(life_val),
                'color': color,
                'size': int(size_val)
            }
            self.booster_particles.append(particle)
    
    def update(self, dt):
        if self.on_ramp:
            # Riding up a ramp
            ramp_speed = 60  # Speed going up ramp
            self.ramp_progress += ramp_speed * dt / self.current_ramp.width
            
            if self.ramp_progress >= 1.0:
                # Reached end of ramp, launch!
                self.ramp_launch(self.current_ramp.size)
            else:
                # Follow ramp surface
                # Calculate position on ramp
                ramp_x_progress = self.ramp_progress
                self.x = self.current_ramp.x + ramp_x_progress * self.current_ramp.width
                
                # Calculate height on ramp (linear slope)
                ramp_bottom = self.current_ramp.y + self.current_ramp.height
                ramp_top = self.current_ramp.y
                self.y = ramp_bottom - ramp_x_progress * (ramp_bottom - ramp_top) - self.height
                
                # Gradually tilt truck to match ramp angle
                target_rotation = math.degrees(self.ramp_angle)
                self.rotation_angle = self.ramp_progress * target_rotation
                
        elif self.in_loop:
            # Handle loopy loop physics - more circular motion
            self.loop_angle += 5 * dt  # Faster, smoother loop rotation
            
            # Calculate position on loop (perfect circle)
            self.x = self.loop_center_x + self.loop_radius * math.cos(self.loop_angle)
            self.y = self.loop_center_y + self.loop_radius * math.sin(self.loop_angle)
            
            # Complete the loop (full 360 degrees)
            if self.loop_angle >= math.pi * 2:  # Exactly one full loop
                self.in_loop = False
                self.y = self.ground_y
                self.is_jumping = True
                self.jump_power = 300  # Bigger boost when exiting loop
                self.jump_count = 4  # Give more air jumps
                self.aj_animation = "holding_on"
                
        elif self.is_jumping:
            # Use realistic physics if we have horizontal velocity (from ramp)
            if self.horizontal_velocity != 0:
                # Apply horizontal velocity
                self.x += self.horizontal_velocity * dt
                
                # Apply vertical velocity and gravity
                self.y += self.vertical_velocity * dt
                self.vertical_velocity += self.gravity * dt  # Gravity acts downward
                
                # Gradually reduce rotation as we fly through air
                self.rotation_angle *= 0.98
                
                # Check for landing
                if self.y >= self.ground_y:
                    self.y = self.ground_y
                    self.is_jumping = False
                    self.horizontal_velocity = 0
                    self.vertical_velocity = 0
                    self.jump_count = 0
                    self.rotation_angle = 0  # Reset rotation on landing
                    self.boosters_active = False
                    self.aj_animation = "normal"
            else:
                # Original simple jumping physics for manual jumps
                self.y -= self.jump_power * dt
                self.jump_power -= self.gravity * dt
                
                if self.y >= self.ground_y:
                    self.y = self.ground_y
                    self.is_jumping = False
                    self.jump_power = 0
                    self.jump_count = 0
                    self.rotation_angle = 0  # Reset rotation on landing
                    self.boosters_active = False
                    self.aj_animation = "normal"
                    # Return to original position when landing
                    if self.moving_to_center:
                        self.target_x = self.original_x
                        self.moving_to_center = False
        
        # Update spring animation
        if self.show_spring:
            self.spring_animation_time += dt
            if self.spring_animation_time > 0.3:  # Show spring for 0.3 seconds
                self.show_spring = False
        
        # Update AJ animation
        self.aj_animation_time += dt
        self.animation_time += dt
        
        # Update "Let's Blaze" timer
        if self.show_lets_blaze:
            self.lets_blaze_timer += dt
            if self.lets_blaze_timer > 2.0:  # Show for 2 seconds
                self.show_lets_blaze = False
                # Start returning to original position
                if self.moving_to_center:
                    self.target_x = self.original_x
                    self.moving_to_center = False
        
        # Smooth movement towards target position
        if abs(self.x - self.target_x) > 2:
            move_speed = 300  # pixels per second
            direction = 1 if self.target_x > self.x else -1
            self.x += direction * move_speed * dt
            # Clamp to prevent overshooting
            if direction > 0:
                self.x = min(self.x, self.target_x)
            else:
                self.x = max(self.x, self.target_x)
        
        # Update booster particles with safety checks
        particles_to_remove = []
        for i, particle in enumerate(self.booster_particles):
            if particle and 'life' in particle:
                particle['x'] += particle['vx'] * dt
                particle['y'] += particle['vy'] * dt
                particle['life'] -= dt
                if particle['life'] <= 0:
                    particles_to_remove.append(i)
        
        # Remove particles safely (in reverse order to maintain indices)
        for i in reversed(particles_to_remove):
            if i < len(self.booster_particles):
                self.booster_particles.pop(i)
        
        # Add more booster particles if boosters are active (with limit check)
        if self.boosters_active and len(self.booster_particles) < 15:
            try:
                self.add_booster_particles()
            except:
                pass  # Prevent crashes from particle generation
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        # If truck is rotated, draw on a rotated surface
        if abs(self.rotation_angle) > 1:  # Only rotate if angle is significant
            self._draw_rotated_truck(screen)
        else:
            self._draw_normal_truck(screen)
    
    def _draw_rotated_truck(self, screen):
        # Create a surface for the truck
        truck_surface = pygame.Surface((self.width + 40, self.height + 40), pygame.SRCALPHA)
        
        # Draw truck on the surface (offset to center)
        temp_x, temp_y = self.x, self.y
        self.x, self.y = 20, 20  # Center on surface
        self._draw_truck_components(truck_surface)
        self.x, self.y = temp_x, temp_y  # Restore original position
        
        # Rotate the surface
        rotated_surface = pygame.transform.rotate(truck_surface, -self.rotation_angle)
        
        # Get the rect and center it on the truck's position
        rotated_rect = rotated_surface.get_rect()
        rotated_rect.center = (self.x + self.width // 2, self.y + self.height // 2)
        
        # Draw particles first
        self._draw_particles(screen)
        
        # Blit the rotated truck
        screen.blit(rotated_surface, rotated_rect)
        
        # Draw AJ character (always upright)
        self.draw_aj_character(screen)
    
    def _draw_normal_truck(self, screen):
        # Draw particles first
        self._draw_particles(screen)
        
        # Draw truck components normally
        self._draw_truck_components(screen)
        
        # Draw AJ character
        self.draw_aj_character(screen)
    
    def _draw_particles(self, screen):
        # Draw booster particles first (behind truck)
        for particle in self.booster_particles:
            if particle['life'] > 0 and particle['max_life'] > 0:
                size = max(1, int(particle['size'] * (particle['life'] / particle['max_life'])))
                x = max(0, min(screen.get_width(), int(particle['x'])))
                y = max(0, min(screen.get_height(), int(particle['y'])))
                if size > 0 and x >= 0 and y >= 0:
                    pygame.draw.circle(screen, particle['color'], (x, y), size)
    
    def _draw_truck_components(self, screen):
        
        # Draw spring effect if active
        if self.show_spring:
            spring_center_x = self.x + self.width // 2
            spring_center_y = self.y + self.height + 10
            
            # Animate spring compression/extension
            spring_scale = 0.8 + 0.4 * math.sin(self.spring_animation_time * 20)
            spring_height = int(20 * spring_scale)
            
            # Draw spring coils
            for i in range(4):
                coil_y = spring_center_y + i * (spring_height // 4)
                coil_width = 15 if i % 2 == 0 else 25
                pygame.draw.ellipse(screen, (100, 100, 100), 
                                  (spring_center_x - coil_width//2, coil_y - 3, coil_width, 6))
                pygame.draw.ellipse(screen, (0, 0, 0), 
                                  (spring_center_x - coil_width//2, coil_y - 3, coil_width, 6), 2)
        
        # Draw flame trail behind truck when jumping multiple times
        if self.jump_count > 3:
            for i in range(3):
                flame_x = self.x - 20 - i * 15
                flame_y = int(self.y + self.height // 2 + math.sin(self.animation_time + i) * 10)
                flame_size = max(1, 8 - i * 2)
                flame_colors = [(255, 100, 0), (255, 150, 0), (255, 200, 0)]
                pygame.draw.circle(screen, flame_colors[i % 3], (flame_x, flame_y), flame_size)
        
        # Draw truck body (Blaze red with flame pattern)
        truck_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, (220, 30, 30), truck_rect, border_radius=12)
        pygame.draw.rect(screen, (0, 0, 0), truck_rect, 4, border_radius=12)
        
        # Draw flame pattern on sides (brighter orange like Blaze)
        flame_points_left = [
            (self.x + 5, self.y + 10),
            (self.x + 15, self.y + 5),
            (self.x + 25, self.y + 15),
            (self.x + 35, self.y + 8),
            (self.x + 45, self.y + 18),
            (self.x + 45, self.y + 30),
            (self.x + 5, self.y + 30)
        ]
        pygame.draw.polygon(screen, (255, 165, 0), flame_points_left)
        pygame.draw.polygon(screen, (255, 140, 0), flame_points_left, 2)
        
        # Draw windshield
        windshield_rect = pygame.Rect(self.x + 10, self.y + 8, 25, 15)
        pygame.draw.rect(screen, (150, 200, 255), windshield_rect, border_radius=5)
        pygame.draw.rect(screen, (0, 0, 0), windshield_rect, 2, border_radius=5)
        
        # Draw Blaze's face - eyes and smile
        # Draw big cheerful blue eyes like Blaze
        eye1_center = (self.x + 12, self.y + 16)  # Moved up for happier look
        eye2_center = (self.x + 28, self.y + 16)
        
        # Much larger white eye background for very expressive eyes
        pygame.draw.circle(screen, (255, 255, 255), eye1_center, 9)
        pygame.draw.circle(screen, (255, 255, 255), eye2_center, 9)
        pygame.draw.circle(screen, (0, 0, 0), eye1_center, 9, 2)  # Thicker black outline
        pygame.draw.circle(screen, (0, 0, 0), eye2_center, 9, 2)
        
        # Bright blue pupils (like Blaze's cheerful blue eyes)
        pygame.draw.circle(screen, (0, 150, 255), eye1_center, 5)  # Bigger blue area
        pygame.draw.circle(screen, (0, 150, 255), eye2_center, 5)
        
        # Small black pupils for a very friendly look
        pygame.draw.circle(screen, (0, 0, 0), eye1_center, 2)
        pygame.draw.circle(screen, (0, 0, 0), eye2_center, 2)
        
        # Big bright eye highlights for very sparkly happy eyes
        pygame.draw.circle(screen, (255, 255, 255), (eye1_center[0] - 2, eye1_center[1] - 3), 3)
        pygame.draw.circle(screen, (255, 255, 255), (eye2_center[0] - 2, eye2_center[1] - 3), 3)
        pygame.draw.circle(screen, (255, 255, 255), (eye1_center[0] + 2, eye1_center[1] + 2), 1.5)  # Secondary highlight
        pygame.draw.circle(screen, (255, 255, 255), (eye2_center[0] + 2, eye2_center[1] + 2), 1.5)
        
        # Draw happy filled smile mouth like Blaze
        smile_center = (self.x + 20, self.y + 28)
        # Create a filled crescent smile shape
        smile_points = [
            (smile_center[0] - 10, smile_center[1]),  # Left corner
            (smile_center[0] - 7, smile_center[1] + 4),   # Left curve down
            (smile_center[0] - 3, smile_center[1] + 6),   # Left inner
            (smile_center[0], smile_center[1] + 7),       # Bottom center
            (smile_center[0] + 3, smile_center[1] + 6),   # Right inner
            (smile_center[0] + 7, smile_center[1] + 4),   # Right curve down
            (smile_center[0] + 10, smile_center[1]),     # Right corner
            (smile_center[0] + 8, smile_center[1] - 1),   # Right curve up
            (smile_center[0] + 4, smile_center[1] + 1),   # Right upper inner
            (smile_center[0], smile_center[1] + 2),       # Upper center
            (smile_center[0] - 4, smile_center[1] + 1),   # Left upper inner
            (smile_center[0] - 8, smile_center[1] - 1)    # Left curve up
        ]
        pygame.draw.polygon(screen, (0, 0, 0), smile_points)  # Black filled smile
        # Add a small inner highlight for depth
        inner_smile_points = [
            (smile_center[0] - 6, smile_center[1] + 1),
            (smile_center[0] - 2, smile_center[1] + 3),
            (smile_center[0] + 2, smile_center[1] + 3),
            (smile_center[0] + 6, smile_center[1] + 1)
        ]
        pygame.draw.polygon(screen, (50, 50, 50), inner_smile_points)  # Dark gray inner mouth
        
        # Draw grille below the face
        grille_rect = pygame.Rect(self.x + 15, self.y + 35, 10, 8)
        pygame.draw.rect(screen, (100, 100, 100), grille_rect)
        for i in range(2):
            pygame.draw.line(screen, (0, 0, 0), 
                           (self.x + 16, self.y + 36 + i * 3), 
                           (self.x + 24, self.y + 36 + i * 3), 1)
        
        # Draw monster truck wheels (larger and more detailed)
        wheel_radius = 18
        left_wheel_x = self.x + 15
        right_wheel_x = self.x + self.width - 15
        wheel_y = self.y + self.height + 8
        
        # Wheel rims
        pygame.draw.circle(screen, (40, 40, 40), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (left_wheel_x, wheel_y), wheel_radius - 5)
        pygame.draw.circle(screen, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 4)
        
        pygame.draw.circle(screen, (40, 40, 40), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (right_wheel_x, wheel_y), wheel_radius - 5)
        pygame.draw.circle(screen, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 4)
        
        # Draw wheel spokes
        for angle in [0, 60, 120, 180, 240, 300]:
            spoke_end_x = left_wheel_x + int((wheel_radius - 8) * math.cos(math.radians(angle)))
            spoke_end_y = wheel_y + int((wheel_radius - 8) * math.sin(math.radians(angle)))
            pygame.draw.line(screen, (200, 200, 200), (left_wheel_x, wheel_y), (spoke_end_x, spoke_end_y), 3)
            
            spoke_end_x = right_wheel_x + int((wheel_radius - 8) * math.cos(math.radians(angle)))
            spoke_end_y = wheel_y + int((wheel_radius - 8) * math.sin(math.radians(angle)))
            pygame.draw.line(screen, (200, 200, 200), (right_wheel_x, wheel_y), (spoke_end_x, spoke_end_y), 3)
        
        
        # Draw jump counter if in air
        if self.is_jumping and self.jump_count > 1:
            jump_text = f"Jump x{self.jump_count}"
            font = pygame.font.Font(None, 36)
            text_surface = font.render(jump_text, True, (255, 255, 255))
            screen.blit(text_surface, (self.x - 10, self.y - 40))
        
        # Draw "Let's Blaze!" text when boosters are active
        if self.show_lets_blaze:
            # Flashing effect
            flash_alpha = int(128 + 127 * math.sin(self.lets_blaze_timer * 15))
            font_large = pygame.font.Font(None, 72)
            
            # Create text with outline effect
            for offset in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
                outline_text = font_large.render("Let's Blaze!", True, (0, 0, 0))
                screen.blit(outline_text, (self.x - 60 + offset[0], self.y - 80 + offset[1]))
            
            blaze_text = font_large.render("Let's Blaze!", True, (255, 100, 0))
            screen.blit(blaze_text, (self.x - 60, self.y - 80))
    
    def draw_aj_character(self, screen):
        # AJ's position in the driver's seat
        aj_x = self.x + 25
        aj_y = self.y + 15
        
        if self.aj_animation == "normal":
            # AJ sitting normally
            # Head
            pygame.draw.circle(screen, (139, 90, 43), (aj_x, aj_y), 8)
            pygame.draw.circle(screen, (0, 0, 0), (aj_x, aj_y), 8, 2)
            
            # Hair
            pygame.draw.circle(screen, (34, 25, 19), (aj_x, aj_y - 5), 6)
            
            # Eyes
            pygame.draw.circle(screen, (0, 0, 0), (aj_x - 3, aj_y - 2), 1)
            pygame.draw.circle(screen, (0, 0, 0), (aj_x + 3, aj_y - 2), 1)
            
            # Smile
            pygame.draw.arc(screen, (0, 0, 0), (aj_x - 3, aj_y, 6, 4), 0, math.pi, 1)
            
            # Body (white suit)
            pygame.draw.rect(screen, (255, 255, 255), (aj_x - 6, aj_y + 8, 12, 15))
            pygame.draw.rect(screen, (0, 0, 0), (aj_x - 6, aj_y + 8, 12, 15), 1)
            
        elif self.aj_animation == "holding_on":
            # AJ holding on tight with worried expression
            # Head (slightly tilted)
            head_tilt = math.sin(self.aj_animation_time * 10) * 0.2
            pygame.draw.circle(screen, (139, 90, 43), (int(aj_x + head_tilt * 5), aj_y), 8)
            pygame.draw.circle(screen, (0, 0, 0), (int(aj_x + head_tilt * 5), aj_y), 8, 2)
            
            # Hair (messy from wind)
            for i in range(3):
                hair_x = int(aj_x - 4 + i * 4 + math.sin(self.aj_animation_time * 5 + i) * 2)
                hair_y = int(aj_y - 8 + math.cos(self.aj_animation_time * 3 + i) * 1)
                pygame.draw.circle(screen, (34, 25, 19), (hair_x, hair_y), 2)
            
            # Wide eyes (surprised)
            pygame.draw.circle(screen, (255, 255, 255), (aj_x - 3, aj_y - 2), 2)
            pygame.draw.circle(screen, (0, 0, 0), (aj_x - 3, aj_y - 2), 1)
            pygame.draw.circle(screen, (255, 255, 255), (aj_x + 3, aj_y - 2), 2)
            pygame.draw.circle(screen, (0, 0, 0), (aj_x + 3, aj_y - 2), 1)
            
            # O-shaped mouth
            pygame.draw.circle(screen, (0, 0, 0), (aj_x, aj_y + 2), 2)
            
            # Arms holding tight to steering wheel (with white sleeves)
            pygame.draw.line(screen, (139, 90, 43), (aj_x - 8, aj_y + 10), (aj_x - 12, aj_y + 5), 3)
            pygame.draw.line(screen, (139, 90, 43), (aj_x + 8, aj_y + 10), (aj_x + 12, aj_y + 5), 3)
            
            # Body (white suit)
            pygame.draw.rect(screen, (255, 255, 255), (aj_x - 6, aj_y + 8, 12, 15))
            pygame.draw.rect(screen, (0, 0, 0), (aj_x - 6, aj_y + 8, 12, 15), 1)
            
        elif self.aj_animation == "flip":
            # AJ doing a flip animation
            flip_angle = self.aj_animation_time * 360 * 2  # 2 full rotations per second
            flip_radius = 10
            
            # Calculate position in circular motion
            flip_x = aj_x + int(flip_radius * math.cos(math.radians(flip_angle)))
            flip_y = aj_y + int(flip_radius * math.sin(math.radians(flip_angle)))
            
            # Head
            pygame.draw.circle(screen, (139, 90, 43), (flip_x, flip_y), 6)
            pygame.draw.circle(screen, (0, 0, 0), (flip_x, flip_y), 6, 2)
            
            # Hair flying
            pygame.draw.circle(screen, (34, 25, 19), (flip_x - 8, flip_y - 3), 3)
            
            # Excited eyes
            pygame.draw.circle(screen, (0, 0, 0), (flip_x - 2, flip_y - 1), 1)
            pygame.draw.circle(screen, (0, 0, 0), (flip_x + 2, flip_y - 1), 1)
            
            # Big smile
            pygame.draw.arc(screen, (0, 0, 0), (flip_x - 4, flip_y, 8, 6), 0, math.pi, 2)
            
            # Body (white suit, smaller during flip)
            pygame.draw.rect(screen, (255, 255, 255), (flip_x - 4, flip_y + 6, 8, 10))
            pygame.draw.rect(screen, (0, 0, 0), (flip_x - 4, flip_y + 6, 8, 10), 1)

class Obstacle:
    def __init__(self, x, y, width, height, color):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.speed = 100
    
    def update(self, dt):
        self.x -= self.speed * dt
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.get_rect(), border_radius=5)
        pygame.draw.rect(screen, (0, 0, 0), self.get_rect(), 3, border_radius=5)

class Ramp:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size  # "small", "medium", "large", "big"
        if size == "small":
            self.width, self.height, self.jump_power = 80, 50, 400
        elif size == "medium":
            self.width, self.height, self.jump_power = 120, 75, 500
        elif size == "large":
            self.width, self.height, self.jump_power = 160, 100, 600
        else:  # big
            self.width, self.height, self.jump_power = 220, 150, 800
        self.speed = 100
        
    def update(self, dt):
        self.x -= self.speed * dt
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        # Draw ramp base
        base_rect = pygame.Rect(self.x, self.y + self.height - 10, self.width, 10)
        pygame.draw.rect(screen, (139, 69, 19), base_rect)
        pygame.draw.rect(screen, (0, 0, 0), base_rect, 2)
        
        # Draw ramp slope
        ramp_points = [
            (self.x, self.y + self.height),
            (self.x + self.width, self.y),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, (160, 82, 45), ramp_points)
        pygame.draw.polygon(screen, (0, 0, 0), ramp_points, 3)
        
        # Add colored border for size identification instead of stripes
        if self.size == "small":
            border_color = (255, 255, 0)  # Yellow
        elif self.size == "medium":
            border_color = (255, 165, 0)  # Orange  
        elif self.size == "large":
            border_color = (255, 0, 0)    # Red
        else:  # big
            border_color = (138, 43, 226) # Purple
        pygame.draw.polygon(screen, border_color, ramp_points, 4)

class LoopyLoop:
    def __init__(self, x, y, config):
        self.x = x
        self.y = y
        self.width = 200
        self.height = 180
        self.config = config
        self.speed = 100
        self.triggered = False
        self.loop_phase = 0  # 0=approach, 1=in_loop, 2=exit
        
    def update(self, dt):
        self.x -= self.speed * dt
    
    def get_entry_rect(self):
        return pygame.Rect(self.x, self.y + self.height - 40, 40, 40)
    
    def get_exit_rect(self):
        return pygame.Rect(self.x + self.width - 40, self.y + self.height - 40, 40, 40)
    
    def draw(self, screen):
        # Draw tunnel entrance
        entrance_rect = pygame.Rect(self.x, self.y + self.height - 40, 40, 40)
        pygame.draw.rect(screen, (100, 50, 0), entrance_rect)
        pygame.draw.rect(screen, (0, 0, 0), entrance_rect, 3)
        
        # Draw the loop structure
        loop_center_x = self.x + self.width // 2
        loop_center_y = self.y + 60
        loop_radius = 50
        
        # Draw outer loop track
        pygame.draw.circle(screen, (139, 69, 19), (loop_center_x, loop_center_y), loop_radius + 15, 15)
        pygame.draw.circle(screen, (0, 0, 0), (loop_center_x, loop_center_y), loop_radius + 15, 3)
        
        # Draw inner circle (hollow)
        pygame.draw.circle(screen, (135, 206, 235), (loop_center_x, loop_center_y), loop_radius, 0)
        pygame.draw.circle(screen, (0, 0, 0), (loop_center_x, loop_center_y), loop_radius, 3)
        
        # Draw support pillars
        pygame.draw.rect(screen, (139, 69, 19), (loop_center_x - 60, loop_center_y + loop_radius, 15, 40))
        pygame.draw.rect(screen, (139, 69, 19), (loop_center_x + 45, loop_center_y + loop_radius, 15, 40))
        
        # Draw tunnel exit
        exit_rect = pygame.Rect(self.x + self.width - 40, self.y + self.height - 40, 40, 40)
        pygame.draw.rect(screen, (100, 50, 0), exit_rect)
        pygame.draw.rect(screen, (0, 0, 0), exit_rect, 3)

class RivalTruck:
    def __init__(self, config):
        self.config = config
        self.x = config.SCREEN_WIDTH + 100
        self.y = config.SCREEN_HEIGHT - 150
        self.width = 90
        self.height = 60
        self.speed = 150
        self.active = True
        self.speech_timer = 0
        self.show_speech = True
        
    def update(self, dt):
        if self.active:
            self.x -= self.speed * dt
            self.speech_timer += dt
            
            # Hide speech after 6 seconds
            if self.speech_timer > 6.0:
                self.show_speech = False
            
            # Remove when off screen
            if self.x + self.width < -100:
                self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw rival truck body (blue and gray)
        truck_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, (0, 100, 200), truck_rect, border_radius=12)
        pygame.draw.rect(screen, (0, 0, 0), truck_rect, 4, border_radius=12)
        
        # Draw gray sections
        gray_rect = pygame.Rect(self.x + 10, self.y + 10, self.width - 20, 20)
        pygame.draw.rect(screen, (128, 128, 128), gray_rect, border_radius=5)
        
        # Draw big white smoke stacks
        stack1_rect = pygame.Rect(self.x + 20, self.y - 25, 15, 25)
        stack2_rect = pygame.Rect(self.x + 45, self.y - 25, 15, 25)
        pygame.draw.rect(screen, (255, 255, 255), stack1_rect, border_radius=3)
        pygame.draw.rect(screen, (255, 255, 255), stack2_rect, border_radius=3)
        pygame.draw.rect(screen, (0, 0, 0), stack1_rect, 2, border_radius=3)
        pygame.draw.rect(screen, (0, 0, 0), stack2_rect, 2, border_radius=3)
        
        # Draw smoke from stacks
        for i in range(3):
            smoke_x = self.x + 22 + (i * 8) + random.randint(-3, 3)
            smoke_y = self.y - 30 - (i * 10)
            smoke_size = 8 - i * 2
            if smoke_size > 0:
                pygame.draw.circle(screen, (200, 200, 200), (smoke_x, smoke_y), smoke_size)
        
        # Draw wheels
        wheel_radius = 20
        left_wheel_x = self.x + 20
        right_wheel_x = self.x + self.width - 20
        wheel_y = self.y + self.height + 10
        
        pygame.draw.circle(screen, (40, 40, 40), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (left_wheel_x, wheel_y), wheel_radius - 5)
        pygame.draw.circle(screen, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 4)
        
        pygame.draw.circle(screen, (40, 40, 40), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (right_wheel_x, wheel_y), wheel_radius - 5)
        pygame.draw.circle(screen, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 4)
        
        # Draw speech bubble
        if self.show_speech:
            bubble_x = self.x - 150
            bubble_y = self.y - 50
            bubble_width = 140
            bubble_height = 40
            
            # Draw speech bubble
            bubble_rect = pygame.Rect(bubble_x, bubble_y, bubble_width, bubble_height)
            pygame.draw.ellipse(screen, (255, 255, 255), bubble_rect)
            pygame.draw.ellipse(screen, (0, 0, 0), bubble_rect, 3)
            
            # Draw bubble pointer
            pointer_points = [
                (bubble_x + bubble_width - 10, bubble_y + bubble_height // 2),
                (bubble_x + bubble_width + 10, bubble_y + bubble_height // 2 + 10),
                (bubble_x + bubble_width, bubble_y + bubble_height // 2 + 5)
            ]
            pygame.draw.polygon(screen, (255, 255, 255), pointer_points)
            pygame.draw.polygon(screen, (0, 0, 0), pointer_points, 2)
            
            # Draw text
            font = pygame.font.Font(None, 28)
            text = font.render("I'm going to cheat!", True, (0, 0, 0))
            text_rect = text.get_rect(center=(bubble_x + bubble_width // 2, bubble_y + bubble_height // 2))
            screen.blit(text, text_rect)

class PickleTruck:
    def __init__(self, config, rival_truck):
        self.config = config
        self.rival_truck = rival_truck
        self.x = config.SCREEN_WIDTH + 150  # Start behind rival truck
        self.y = config.SCREEN_HEIGHT - 130  # Slightly higher than rival
        self.width = 60  # Smaller than rival
        self.height = 40
        self.speed = 140  # Slightly slower to follow behind
        self.active = True
        self.speech_timer = 0
        self.show_speech = True
        
    def update(self, dt):
        if self.active and self.rival_truck.active:
            # Follow the rival truck
            target_x = self.rival_truck.x + 120  # Stay behind rival
            if self.x > target_x:
                self.x -= self.speed * dt
            else:
                self.x = target_x
                
            self.speech_timer += dt
            
            # Hide speech after 5 seconds
            if self.speech_timer > 5.0:
                self.show_speech = False
            
            # Remove when rival is gone or off screen
            if not self.rival_truck.active or self.x + self.width < -100:
                self.active = False
        else:
            self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw pickle truck body (green like a pickle)
        truck_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, (34, 139, 34), truck_rect, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), truck_rect, 3, border_radius=10)
        
        # Draw pickle bumps/texture
        for i in range(4):
            bump_x = self.x + 10 + i * 10
            bump_y = self.y + 8
            pygame.draw.circle(screen, (0, 100, 0), (bump_x, bump_y), 4)
            bump_y = self.y + 25
            pygame.draw.circle(screen, (0, 100, 0), (bump_x, bump_y), 3)
        
        # Draw wheels (smaller)
        wheel_radius = 12
        left_wheel_x = self.x + 15
        right_wheel_x = self.x + self.width - 15
        wheel_y = self.y + self.height + 6
        
        pygame.draw.circle(screen, (40, 40, 40), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (left_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(screen, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 3)
        
        pygame.draw.circle(screen, (40, 40, 40), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (right_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(screen, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 3)
        
        # Draw speech bubble
        if self.show_speech:
            bubble_x = self.x - 80
            bubble_y = self.y - 40
            bubble_width = 75
            bubble_height = 30
            
            # Draw speech bubble
            bubble_rect = pygame.Rect(bubble_x, bubble_y, bubble_width, bubble_height)
            pygame.draw.ellipse(screen, (255, 255, 255), bubble_rect)
            pygame.draw.ellipse(screen, (0, 0, 0), bubble_rect, 2)
            
            # Draw bubble pointer
            pointer_points = [
                (bubble_x + bubble_width - 5, bubble_y + bubble_height // 2),
                (bubble_x + bubble_width + 8, bubble_y + bubble_height // 2 + 8),
                (bubble_x + bubble_width, bubble_y + bubble_height // 2 + 3)
            ]
            pygame.draw.polygon(screen, (255, 255, 255), pointer_points)
            pygame.draw.polygon(screen, (0, 0, 0), pointer_points, 2)
            
            # Draw text
            font = pygame.font.Font(None, 24)
            text = font.render("I'm Pickle!", True, (0, 0, 0))
            text_rect = text.get_rect(center=(bubble_x + bubble_width // 2, bubble_y + bubble_height // 2))
            screen.blit(text, text_rect)

class CatTruck:
    def __init__(self, config):
        self.config = config
        self.x = random.randint(200, config.SCREEN_WIDTH - 200)
        self.y = 100  # Start high up
        self.width = 70
        self.height = 50
        self.active = True
        self.swing_angle = 0
        self.swing_speed = 3
        self.swing_radius = 120
        self.rope_length = 150
        self.center_x = self.x
        self.landed = False
        
    def update(self, dt):
        if self.active and not self.landed:
            # Swing physics
            self.swing_angle += self.swing_speed * dt
            
            # Calculate swinging position
            self.x = self.center_x + self.swing_radius * math.sin(self.swing_angle)
            self.y = 100 + self.rope_length * (1 - math.cos(self.swing_angle))
            
            # Land when swing is complete
            if self.swing_angle > math.pi:
                self.landed = True
                self.y = self.config.SCREEN_HEIGHT - 150
                
        elif self.landed:
            # Move off screen after landing
            self.x -= 100 * dt
            if self.x + self.width < 0:
                self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw rope/vine if still swinging
        if not self.landed:
            pygame.draw.line(screen, (139, 69, 19), 
                           (self.center_x, 50), 
                           (int(self.x + self.width // 2), int(self.y)), 5)
            
            # Draw tree branch
            branch_rect = pygame.Rect(self.center_x - 30, 40, 60, 15)
            pygame.draw.rect(screen, (101, 67, 33), branch_rect, border_radius=7)
            
            # Draw leaves
            for i in range(5):
                leaf_x = self.center_x - 25 + i * 10
                leaf_y = 35 + random.randint(-3, 3)
                pygame.draw.circle(screen, (0, 128, 0), (leaf_x, leaf_y), 6)
        
        # Draw cat truck body (yellow with stripes)
        truck_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, (255, 255, 0), truck_rect, border_radius=12)
        pygame.draw.rect(screen, (0, 0, 0), truck_rect, 4, border_radius=12)
        
        # Draw cat stripes
        for i in range(3):
            stripe_x = self.x + 10 + i * 15
            stripe_rect = pygame.Rect(stripe_x, self.y + 5, 8, self.height - 10)
            pygame.draw.rect(screen, (255, 165, 0), stripe_rect, border_radius=3)
        
        # Draw cat ears on top
        ear1_points = [(self.x + 15, self.y), (self.x + 10, self.y - 15), (self.x + 20, self.y - 10)]
        ear2_points = [(self.x + 50, self.y), (self.x + 45, self.y - 10), (self.x + 55, self.y - 15)]
        pygame.draw.polygon(screen, (255, 255, 0), ear1_points)
        pygame.draw.polygon(screen, (255, 255, 0), ear2_points)
        pygame.draw.polygon(screen, (0, 0, 0), ear1_points, 2)
        pygame.draw.polygon(screen, (0, 0, 0), ear2_points, 2)
        
        # Draw cat face
        eye1_x, eye1_y = self.x + 20, self.y + 15
        eye2_x, eye2_y = self.x + 45, self.y + 15
        pygame.draw.ellipse(screen, (0, 0, 0), (eye1_x, eye1_y, 8, 4))
        pygame.draw.ellipse(screen, (0, 0, 0), (eye2_x, eye1_y, 8, 4))
        
        # Draw cat nose
        nose_points = [(self.x + 32, self.y + 25), (self.x + 28, self.y + 30), (self.x + 36, self.y + 30)]
        pygame.draw.polygon(screen, (255, 192, 203), nose_points)
        
        # Draw whiskers
        pygame.draw.line(screen, (0, 0, 0), (self.x + 15, self.y + 25), (self.x + 5, self.y + 23), 2)
        pygame.draw.line(screen, (0, 0, 0), (self.x + 15, self.y + 30), (self.x + 5, self.y + 32), 2)
        pygame.draw.line(screen, (0, 0, 0), (self.x + 50, self.y + 25), (self.x + 60, self.y + 23), 2)
        pygame.draw.line(screen, (0, 0, 0), (self.x + 50, self.y + 30), (self.x + 60, self.y + 32), 2)
        
        # Draw claw wheels
        wheel_radius = 16
        left_wheel_x = self.x + 18
        right_wheel_x = self.x + self.width - 18
        wheel_y = self.y + self.height + 8
        
        # Draw wheel base
        pygame.draw.circle(screen, (40, 40, 40), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (left_wheel_x, wheel_y), wheel_radius - 4)
        pygame.draw.circle(screen, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 3)
        
        pygame.draw.circle(screen, (40, 40, 40), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (80, 80, 80), (right_wheel_x, wheel_y), wheel_radius - 4)
        pygame.draw.circle(screen, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 3)
        
        # Draw claws on wheels
        for angle in [0, 72, 144, 216, 288]:  # 5 claws evenly spaced
            claw_angle = math.radians(angle)
            claw_start_x = left_wheel_x + int((wheel_radius - 6) * math.cos(claw_angle))
            claw_start_y = wheel_y + int((wheel_radius - 6) * math.sin(claw_angle))
            claw_end_x = left_wheel_x + int((wheel_radius + 6) * math.cos(claw_angle))
            claw_end_y = wheel_y + int((wheel_radius + 6) * math.sin(claw_angle))
            pygame.draw.line(screen, (255, 255, 255), (claw_start_x, claw_start_y), (claw_end_x, claw_end_y), 3)
            
            claw_start_x = right_wheel_x + int((wheel_radius - 6) * math.cos(claw_angle))
            claw_start_y = wheel_y + int((wheel_radius - 6) * math.sin(claw_angle))
            claw_end_x = right_wheel_x + int((wheel_radius + 6) * math.cos(claw_angle))
            claw_end_y = wheel_y + int((wheel_radius + 6) * math.sin(claw_angle))
            pygame.draw.line(screen, (255, 255, 255), (claw_start_x, claw_start_y), (claw_end_x, claw_end_y), 3)

class TrickTruck:
    def __init__(self, config):
        self.config = config
        self.x = config.SCREEN_WIDTH + 100  # Start off screen
        self.y = config.SCREEN_HEIGHT - 130
        self.width = 90
        self.height = 55
        self.speed = 120
        self.active = True
        self.state = "entering"  # "entering", "performing", "exiting"
        self.trick_time = 0
        self.trick_type = "flip"  # "flip", "loop", "smoke"
        self.flip_angle = 0
        self.loop_position = 0
        self.smoke_particles = []
        self.performance_time = 0
        self.max_performance_time = 5.0  # 5 seconds of tricks
        self.center_x = config.SCREEN_WIDTH // 2
        self.target_x = self.center_x
        
        # Choose random trick type
        tricks = ["flip", "loop", "smoke"]
        self.trick_type = random.choice(tricks)
        
    def update(self, dt):
        if not self.active:
            return
            
        if self.state == "entering":
            # Move to center of screen
            if self.x > self.target_x:
                self.x -= self.speed * dt
            else:
                self.x = self.target_x
                self.state = "performing"
                self.performance_time = 0
                
        elif self.state == "performing":
            self.performance_time += dt
            self.trick_time += dt
            
            # Perform tricks based on type
            if self.trick_type == "flip":
                self.flip_angle += 8 * dt  # Flip rotation
                if self.flip_angle >= 2 * math.pi:
                    self.flip_angle = 0
                    
            elif self.trick_type == "loop":
                self.loop_position += 4 * dt
                if self.loop_position >= 2 * math.pi:
                    self.loop_position = 0
                    
            elif self.trick_type == "smoke":
                # Create smoke particles
                if int(self.trick_time * 10) % 2 == 0:  # Every 0.1 seconds
                    for _ in range(3):
                        smoke = {
                            'x': self.x + random.randint(-10, 50),
                            'y': self.y + random.randint(0, 20),
                            'vx': random.randint(-20, 20),
                            'vy': random.randint(-30, -10),
                            'life': 1.0,
                            'size': random.randint(8, 16)
                        }
                        self.smoke_particles.append(smoke)
            
            # Update smoke particles
            for particle in self.smoke_particles[:]:
                particle['x'] += particle['vx'] * dt
                particle['y'] += particle['vy'] * dt
                particle['life'] -= dt
                if particle['life'] <= 0:
                    self.smoke_particles.remove(particle)
            
            # End performance after max time
            if self.performance_time >= self.max_performance_time:
                self.state = "exiting"
                
        elif self.state == "exiting":
            # Move off screen to the left
            self.x -= self.speed * dt
            if self.x + self.width < -50:
                self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Calculate position based on trick
        draw_x, draw_y = self.x, self.y
        draw_angle = 0
        
        if self.state == "performing":
            if self.trick_type == "flip":
                draw_angle = self.flip_angle
            elif self.trick_type == "loop":
                # Move in a loop pattern
                loop_radius = 40
                draw_x = self.center_x + loop_radius * math.cos(self.loop_position)
                draw_y = self.y - 20 + loop_radius * math.sin(self.loop_position)
        
        # Draw smoke particles first (behind truck)
        for particle in self.smoke_particles:
            alpha = int(255 * particle['life'])
            color = (200, 200, 200, alpha)
            pygame.draw.circle(screen, color[:3], (int(particle['x']), int(particle['y'])), particle['size'])
        
        # Create rotated surface for truck if needed
        if draw_angle != 0:
            # Create truck surface
            truck_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            self._draw_truck_on_surface(truck_surface, 0, 0)
            
            # Rotate and draw
            rotated_surface = pygame.transform.rotate(truck_surface, math.degrees(draw_angle))
            rotated_rect = rotated_surface.get_rect(center=(draw_x + self.width//2, draw_y + self.height//2))
            screen.blit(rotated_surface, rotated_rect)
        else:
            self._draw_truck_on_surface(screen, draw_x, draw_y)
    
    def _draw_truck_on_surface(self, surface, x, y):
        # Draw dark blue truck body
        body_rect = pygame.Rect(x + 10, y + 15, self.width - 20, self.height - 25)
        pygame.draw.rect(surface, (25, 25, 112), body_rect, border_radius=8)
        pygame.draw.rect(surface, (0, 0, 0), body_rect, 3, border_radius=8)
        
        # Draw yellow streak on the side
        streak_rect = pygame.Rect(x + 15, y + 25, self.width - 30, 8)
        pygame.draw.rect(surface, (255, 255, 0), streak_rect, border_radius=4)
        
        # Draw big white star
        star_center_x = x + self.width // 2
        star_center_y = y + 35
        star_size = 12
        
        # Draw 5-pointed star
        star_points = []
        for i in range(10):
            angle = (i * math.pi) / 5
            if i % 2 == 0:
                radius = star_size
            else:
                radius = star_size * 0.4
            point_x = star_center_x + radius * math.cos(angle - math.pi/2)
            point_y = star_center_y + radius * math.sin(angle - math.pi/2)
            star_points.append((point_x, point_y))
        
        pygame.draw.polygon(surface, (255, 255, 255), star_points)
        pygame.draw.polygon(surface, (0, 0, 0), star_points, 2)
        
        # Draw wheels
        left_wheel_x = x + 20
        right_wheel_x = x + self.width - 25
        wheel_y = y + self.height - 10
        wheel_radius = 12
        
        # Draw wheel rims
        pygame.draw.circle(surface, (50, 50, 50), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(surface, (100, 100, 100), (left_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(surface, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 3)
        
        pygame.draw.circle(surface, (50, 50, 50), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(surface, (100, 100, 100), (right_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(surface, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 3)
        
        # Draw cab
        cab_rect = pygame.Rect(x + 5, y + 5, 25, 20)
        pygame.draw.rect(surface, (15, 15, 80), cab_rect, border_radius=5)
        pygame.draw.rect(surface, (0, 0, 0), cab_rect, 2, border_radius=5)
        
        # Draw windshield
        windshield_rect = pygame.Rect(x + 8, y + 8, 19, 8)
        pygame.draw.rect(surface, (173, 216, 230), windshield_rect)

class CompanionCat:
    def __init__(self, config, trick_truck):
        self.config = config
        self.trick_truck = trick_truck
        self.x = trick_truck.x + 100  # Start behind truck
        self.y = config.SCREEN_HEIGHT - 80  # On the ground
        self.width = 20
        self.height = 15
        self.speed = 100
        self.active = True
        self.animation_time = 0
        
    def update(self, dt):
        if not self.trick_truck.active:
            self.active = False
            return
            
        self.animation_time += dt
        
        # Follow the trick truck
        target_x = self.trick_truck.x + 60  # Stay behind truck
        distance = abs(self.x - target_x)
        
        if distance > 10:
            if self.x < target_x:
                self.x += self.speed * dt
            else:
                self.x -= self.speed * dt
        
        # Bound to screen
        self.x = max(-50, min(self.config.SCREEN_WIDTH + 50, self.x))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw cat body
        body_rect = pygame.Rect(self.x, self.y + 5, self.width - 5, self.height - 5)
        pygame.draw.ellipse(screen, (255, 165, 0), body_rect)  # Orange cat
        pygame.draw.ellipse(screen, (0, 0, 0), body_rect, 2)
        
        # Draw head
        head_rect = pygame.Rect(self.x + self.width - 8, self.y, 8, 8)
        pygame.draw.ellipse(screen, (255, 165, 0), head_rect)
        pygame.draw.ellipse(screen, (0, 0, 0), head_rect, 2)
        
        # Draw ears
        ear1 = [(self.x + self.width - 8, self.y + 2), (self.x + self.width - 5, self.y - 2), (self.x + self.width - 2, self.y + 2)]
        ear2 = [(self.x + self.width - 6, self.y + 2), (self.x + self.width - 3, self.y - 2), (self.x + self.width, self.y + 2)]
        pygame.draw.polygon(screen, (255, 165, 0), ear1)
        pygame.draw.polygon(screen, (255, 165, 0), ear2)
        pygame.draw.polygon(screen, (0, 0, 0), ear1, 2)
        pygame.draw.polygon(screen, (0, 0, 0), ear2, 2)
        
        # Draw tail (animated)
        tail_sway = math.sin(self.animation_time * 8) * 5
        tail_start = (self.x, self.y + 8)
        tail_end = (self.x - 10, self.y + 5 + tail_sway)
        pygame.draw.line(screen, (255, 165, 0), tail_start, tail_end, 3)
        
        # Draw eyes
        pygame.draw.circle(screen, (0, 0, 0), (int(self.x + self.width - 6), int(self.y + 3)), 1)
        pygame.draw.circle(screen, (0, 0, 0), (int(self.x + self.width - 4), int(self.y + 3)), 1)

class CamoBlaze:
    def __init__(self, config):
        self.config = config
        self.x = config.SCREEN_WIDTH + 50  # Start off screen
        self.y = config.SCREEN_HEIGHT - 130
        self.width = 85
        self.height = 50
        self.speed = 110
        self.active = True
        self.mud_trail = []  # List of mud spots
        self.last_mud_time = 0
        self.animation_time = 0
        
    def update(self, dt):
        if not self.active:
            return
            
        self.animation_time += dt
        self.last_mud_time += dt
        
        # Move across screen
        self.x -= self.speed * dt
        
        # Create muddy trail every 0.1 seconds
        if self.last_mud_time > 0.1:
            mud_spot = {
                'x': self.x + self.width // 2,
                'y': self.y + self.height - 5,
                'life': 3.0,  # Mud spots last 3 seconds
                'size': random.randint(8, 15)
            }
            self.mud_trail.append(mud_spot)
            self.last_mud_time = 0
        
        # Update mud trail
        for mud in self.mud_trail[:]:
            mud['life'] -= dt
            if mud['life'] <= 0:
                self.mud_trail.remove(mud)
        
        # Remove when off screen
        if self.x + self.width < -100:
            self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw mud trail first (behind truck)
        for mud in self.mud_trail:
            alpha = int(255 * (mud['life'] / 3.0))  # Fade out over time
            mud_color = (101, 67, 33)  # Brown mud color
            pygame.draw.circle(screen, mud_color, (int(mud['x']), int(mud['y'])), mud['size'])
            
            # Add some texture to mud spots
            for i in range(3):
                spot_x = mud['x'] + random.randint(-mud['size']//2, mud['size']//2)
                spot_y = mud['y'] + random.randint(-mud['size']//2, mud['size']//2)
                pygame.draw.circle(screen, (80, 50, 20), (int(spot_x), int(spot_y)), mud['size']//3)
        
        # Draw main truck body (red like Blaze)
        body_rect = pygame.Rect(self.x + 10, self.y + 10, self.width - 20, self.height - 20)
        pygame.draw.rect(screen, (220, 20, 60), body_rect, border_radius=8)
        pygame.draw.rect(screen, (0, 0, 0), body_rect, 3, border_radius=8)
        
        # Draw camo pattern on truck body
        camo_colors = [(34, 139, 34), (107, 142, 35), (85, 107, 47), (124, 252, 0)]
        
        # Draw random camo spots
        for i in range(8):
            camo_color = camo_colors[i % len(camo_colors)]
            spot_x = self.x + 15 + (i * 8) % (self.width - 30)
            spot_y = self.y + 15 + ((i * 5) % (self.height - 30))
            spot_size = random.randint(4, 8)
            
            # Draw irregular camo shapes
            points = []
            for j in range(6):
                angle = (j * math.pi * 2) / 6
                radius = spot_size + random.randint(-2, 2)
                point_x = spot_x + radius * math.cos(angle)
                point_y = spot_y + radius * math.sin(angle)
                points.append((point_x, point_y))
            
            pygame.draw.polygon(screen, camo_color, points)
        
        # Draw flame pattern (like Blaze but darker)
        flame_points = [
            (self.x + 20, self.y + 25),
            (self.x + 35, self.y + 15),
            (self.x + 40, self.y + 20),
            (self.x + 50, self.y + 12),
            (self.x + 55, self.y + 18),
            (self.x + 65, self.y + 10),
            (self.x + 70, self.y + 25),
            (self.x + 20, self.y + 35)
        ]
        pygame.draw.polygon(screen, (139, 69, 19), flame_points)  # Dark orange flames
        pygame.draw.polygon(screen, (0, 0, 0), flame_points, 2)
        
        # Draw moss green wheels
        left_wheel_x = self.x + 20
        right_wheel_x = self.x + self.width - 25
        wheel_y = self.y + self.height - 8
        wheel_radius = 12
        
        # Left wheel with moss green color
        pygame.draw.circle(screen, (34, 139, 34), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (85, 107, 47), (left_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(screen, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 3)
        
        # Right wheel with moss green color
        pygame.draw.circle(screen, (34, 139, 34), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (85, 107, 47), (right_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(screen, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 3)
        
        # Add wheel treads
        for i in range(8):
            angle = (i * math.pi * 2) / 8 + self.animation_time * 5
            tread_x = left_wheel_x + (wheel_radius - 5) * math.cos(angle)
            tread_y = wheel_y + (wheel_radius - 5) * math.sin(angle)
            pygame.draw.circle(screen, (0, 0, 0), (int(tread_x), int(tread_y)), 2)
            
            tread_x = right_wheel_x + (wheel_radius - 5) * math.cos(angle)
            tread_y = wheel_y + (wheel_radius - 5) * math.sin(angle)
            pygame.draw.circle(screen, (0, 0, 0), (int(tread_x), int(tread_y)), 2)
        
        # Draw grille/front
        grille_rect = pygame.Rect(self.x + 5, self.y + 20, 8, 15)
        pygame.draw.rect(screen, (50, 50, 50), grille_rect)
        pygame.draw.rect(screen, (0, 0, 0), grille_rect, 2)
        
        # Draw headlights
        pygame.draw.circle(screen, (255, 255, 200), (self.x + 8, self.y + 23), 3)
        pygame.draw.circle(screen, (255, 255, 200), (self.x + 8, self.y + 32), 3)
        pygame.draw.circle(screen, (0, 0, 0), (self.x + 8, self.y + 23), 3, 2)
        pygame.draw.circle(screen, (0, 0, 0), (self.x + 8, self.y + 32), 3, 2)

class DinoTruck:
    def __init__(self, config):
        self.config = config
        self.x = config.SCREEN_WIDTH + 100  # Start off screen
        self.y = config.SCREEN_HEIGHT - 140
        self.width = 100
        self.height = 60
        self.speed = 90
        self.active = True
        self.state = "egg"  # "egg", "hatching", "moving", "exiting"
        self.animation_time = 0
        self.hatch_time = 0
        self.egg_cracks = []
        self.tail_sway = 0
        self.spine_animation = 0
        
        # Start in egg position
        self.egg_x = config.SCREEN_WIDTH - 150
        self.egg_y = config.SCREEN_HEIGHT - 120
        self.x = self.egg_x
        self.y = self.egg_y - 20  # Truck will be slightly above egg position
        
    def update(self, dt):
        if not self.active:
            return
            
        self.animation_time += dt
        self.tail_sway = math.sin(self.animation_time * 3) * 10
        self.spine_animation = math.sin(self.animation_time * 4) * 2
        
        if self.state == "egg":
            self.hatch_time += dt
            
            # Add cracks to egg over time
            if self.hatch_time > 1.0 and len(self.egg_cracks) < 5:
                crack = {
                    'x': random.randint(-20, 20),
                    'y': random.randint(-25, 25),
                    'length': random.randint(10, 25),
                    'angle': random.uniform(0, 2 * math.pi)
                }
                self.egg_cracks.append(crack)
            
            # Start hatching after 3 seconds
            if self.hatch_time > 3.0:
                self.state = "hatching"
                self.hatch_time = 0
                
        elif self.state == "hatching":
            self.hatch_time += dt
            
            # Hatching animation lasts 2 seconds
            if self.hatch_time > 2.0:
                self.state = "moving"
                self.hatch_time = 0
                
        elif self.state == "moving":
            # Move across screen
            self.x -= self.speed * dt
            
            # Exit when off screen
            if self.x + self.width < -50:
                self.state = "exiting"
                
        elif self.state == "exiting":
            self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        if self.state == "egg":
            self._draw_egg(screen)
        elif self.state == "hatching":
            self._draw_hatching(screen)
        else:  # moving or exiting
            self._draw_dino_truck(screen)
    
    def _draw_egg(self, screen):
        # Draw big egg
        egg_width = 60
        egg_height = 80
        egg_center_x = self.egg_x
        egg_center_y = self.egg_y
        
        # Draw egg shape (ellipse)
        egg_rect = pygame.Rect(egg_center_x - egg_width//2, egg_center_y - egg_height//2, egg_width, egg_height)
        pygame.draw.ellipse(screen, (240, 248, 255), egg_rect)  # Off-white egg
        pygame.draw.ellipse(screen, (0, 0, 0), egg_rect, 3)
        
        # Draw speckles on egg
        for i in range(8):
            speckle_x = egg_center_x + random.randint(-25, 25)
            speckle_y = egg_center_y + random.randint(-35, 35)
            pygame.draw.circle(screen, (210, 210, 210), (speckle_x, speckle_y), 3)
        
        # Draw cracks
        for crack in self.egg_cracks:
            crack_start_x = egg_center_x + crack['x']
            crack_start_y = egg_center_y + crack['y']
            crack_end_x = crack_start_x + crack['length'] * math.cos(crack['angle'])
            crack_end_y = crack_start_y + crack['length'] * math.sin(crack['angle'])
            pygame.draw.line(screen, (139, 69, 19), (crack_start_x, crack_start_y), (crack_end_x, crack_end_y), 2)
    
    def _draw_hatching(self, screen):
        # Draw egg pieces breaking apart
        progress = self.hatch_time / 2.0  # 0 to 1 over 2 seconds
        
        # Draw egg shell pieces
        for i in range(4):
            piece_offset = progress * (20 + i * 10)
            angle = (i * math.pi / 2) + progress * 0.5
            
            piece_x = self.egg_x + piece_offset * math.cos(angle)
            piece_y = self.egg_y + piece_offset * math.sin(angle)
            
            # Draw egg shell piece
            piece_points = [
                (piece_x, piece_y),
                (piece_x + 15, piece_y + 5),
                (piece_x + 10, piece_y + 20),
                (piece_x - 5, piece_y + 15)
            ]
            pygame.draw.polygon(screen, (240, 248, 255), piece_points)
            pygame.draw.polygon(screen, (0, 0, 0), piece_points, 2)
        
        # Draw emerging dino truck (gradually more visible)
        if progress > 0.3:
            alpha = min(255, int(255 * (progress - 0.3) / 0.7))
            self._draw_dino_truck_with_alpha(screen, alpha)
    
    def _draw_dino_truck_with_alpha(self, screen, alpha):
        # For simplicity, just draw normal truck when alpha > 128
        if alpha > 128:
            self._draw_dino_truck(screen)
    
    def _draw_dino_truck(self, screen):
        # Draw main truck body (light green)
        body_rect = pygame.Rect(self.x + 15, self.y + 20, self.width - 30, self.height - 30)
        pygame.draw.rect(screen, (144, 238, 144), body_rect, border_radius=8)
        pygame.draw.rect(screen, (0, 0, 0), body_rect, 3, border_radius=8)
        
        # Draw darker green stripes (dinosaur pattern)
        for i in range(3):
            stripe_y = self.y + 25 + i * 8
            stripe_rect = pygame.Rect(self.x + 20, stripe_y, self.width - 40, 4)
            pygame.draw.rect(screen, (34, 139, 34), stripe_rect, border_radius=2)
        
        # Draw spikes along the top (spines)
        spine_count = 6
        for i in range(spine_count):
            spine_x = self.x + 20 + (i * (self.width - 40) // spine_count)
            spine_base_y = self.y + 20
            spine_tip_y = self.y + 8 + self.spine_animation
            
            # Draw triangular spine
            spine_points = [
                (spine_x, spine_base_y),
                (spine_x + 6, spine_base_y),
                (spine_x + 3, spine_tip_y)
            ]
            pygame.draw.polygon(screen, (85, 107, 47), spine_points)
            pygame.draw.polygon(screen, (0, 0, 0), spine_points, 2)
        
        # Draw spiky tail
        tail_segments = 4
        tail_start_x = self.x + self.width - 15
        tail_start_y = self.y + 35
        
        for i in range(tail_segments):
            segment_length = 15 - i * 2
            segment_x = tail_start_x + (i * 12) + self.tail_sway * (1 - i * 0.2)
            segment_y = tail_start_y + (i * 3)
            
            # Draw tail segment
            segment_rect = pygame.Rect(segment_x, segment_y - 3, segment_length, 6)
            pygame.draw.rect(screen, (144, 238, 144), segment_rect, border_radius=3)
            pygame.draw.rect(screen, (0, 0, 0), segment_rect, 2, border_radius=3)
            
            # Draw spikes on tail segment
            for j in range(2):
                spike_x = segment_x + j * 6
                spike_y = segment_y
                spike_points = [
                    (spike_x, spike_y - 3),
                    (spike_x + 3, spike_y - 8),
                    (spike_x + 6, spike_y - 3)
                ]
                pygame.draw.polygon(screen, (85, 107, 47), spike_points)
                pygame.draw.polygon(screen, (0, 0, 0), spike_points, 1)
        
        # Draw wheels (with spiky treads)
        left_wheel_x = self.x + 25
        right_wheel_x = self.x + self.width - 30
        wheel_y = self.y + self.height - 12
        wheel_radius = 14
        
        # Draw wheels
        pygame.draw.circle(screen, (34, 139, 34), (left_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (85, 107, 47), (left_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(screen, (0, 0, 0), (left_wheel_x, wheel_y), wheel_radius, 3)
        
        pygame.draw.circle(screen, (34, 139, 34), (right_wheel_x, wheel_y), wheel_radius)
        pygame.draw.circle(screen, (85, 107, 47), (right_wheel_x, wheel_y), wheel_radius - 3)
        pygame.draw.circle(screen, (0, 0, 0), (right_wheel_x, wheel_y), wheel_radius, 3)
        
        # Add spiky treads to wheels
        for i in range(8):
            angle = (i * math.pi * 2) / 8 + self.animation_time * 4
            
            # Left wheel spikes
            spike_x = left_wheel_x + (wheel_radius - 2) * math.cos(angle)
            spike_y = wheel_y + (wheel_radius - 2) * math.sin(angle)
            spike_end_x = left_wheel_x + (wheel_radius + 4) * math.cos(angle)
            spike_end_y = wheel_y + (wheel_radius + 4) * math.sin(angle)
            pygame.draw.line(screen, (0, 0, 0), (spike_x, spike_y), (spike_end_x, spike_end_y), 2)
            
            # Right wheel spikes
            spike_x = right_wheel_x + (wheel_radius - 2) * math.cos(angle)
            spike_y = wheel_y + (wheel_radius - 2) * math.sin(angle)
            spike_end_x = right_wheel_x + (wheel_radius + 4) * math.cos(angle)
            spike_end_y = wheel_y + (wheel_radius + 4) * math.sin(angle)
            pygame.draw.line(screen, (0, 0, 0), (spike_x, spike_y), (spike_end_x, spike_end_y), 2)
        
        # Draw dinosaur head/cab
        head_rect = pygame.Rect(self.x + 5, self.y + 15, 20, 25)
        pygame.draw.rect(screen, (144, 238, 144), head_rect, border_radius=5)
        pygame.draw.rect(screen, (0, 0, 0), head_rect, 2, border_radius=5)
        
        # Draw eyes
        pygame.draw.circle(screen, (255, 255, 0), (self.x + 12, self.y + 22), 3)  # Yellow eyes
        pygame.draw.circle(screen, (0, 0, 0), (self.x + 12, self.y + 22), 3, 1)
        pygame.draw.circle(screen, (0, 0, 0), (self.x + 12, self.y + 22), 1)  # Pupil
        
        # Draw small horn
        horn_points = [
            (self.x + 15, self.y + 15),
            (self.x + 18, self.y + 10),
            (self.x + 21, self.y + 15)
        ]
        pygame.draw.polygon(screen, (85, 107, 47), horn_points)
        pygame.draw.polygon(screen, (0, 0, 0), horn_points, 1)

class Helicopter:
    def __init__(self, config):
        self.config = config
        self.x = random.randint(100, config.SCREEN_WIDTH - 100)
        self.y = random.randint(80, 200)
        self.width = 100  # Elongated width
        self.height = 45   # Slightly reduced height for elongated look
        self.active = True
        self.hover_time = 0
        self.hover_offset = 0
        self.rotor_angle = 0
        self.life_time = 0
        self.max_life = 8.0  # Stay for 8 seconds
        
    def update(self, dt):
        if self.active:
            self.hover_time += dt
            self.rotor_angle += 15 * dt  # Fast rotor rotation
            self.life_time += dt
            
            # Hovering motion
            self.hover_offset = math.sin(self.hover_time * 3) * 8
            self.y = self.y + self.hover_offset * dt
            
            # Slight side-to-side drift
            self.x += math.sin(self.hover_time * 0.8) * 20 * dt
            
            # Keep in bounds
            self.x = max(50, min(self.config.SCREEN_WIDTH - 50, self.x))
            self.y = max(80, min(250, self.y))
            
            # Remove after max life time
            if self.life_time > self.max_life:
                self.active = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw main rotor (spinning)
        rotor_center_x = self.x + self.width // 2
        rotor_center_y = self.y - 10
        rotor_length = 45
        
        # Draw rotor blades (spinning effect)
        for i in range(2):  # Two rotor blades
            angle = self.rotor_angle + i * math.pi
            blade_end_x = rotor_center_x + rotor_length * math.cos(angle)
            blade_end_y = rotor_center_y + rotor_length * math.sin(angle) * 0.3  # Flatten for perspective
            pygame.draw.line(screen, (100, 100, 100), (rotor_center_x, rotor_center_y), (blade_end_x, blade_end_y), 4)
        
        # Draw rotor hub
        pygame.draw.circle(screen, (50, 50, 50), (rotor_center_x, rotor_center_y), 8)
        pygame.draw.circle(screen, (0, 0, 0), (rotor_center_x, rotor_center_y), 8, 2)
        
        # Draw helicopter body (darker green)
        body_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.ellipse(screen, (34, 139, 34), body_rect)  # Dark green body
        pygame.draw.ellipse(screen, (0, 0, 0), body_rect, 3)
        
        # Draw light brown hat on top
        hat_rect = pygame.Rect(self.x + 25, self.y - 12, self.width - 50, 15)
        pygame.draw.ellipse(screen, (210, 180, 140), hat_rect)  # Light brown hat
        pygame.draw.ellipse(screen, (0, 0, 0), hat_rect, 2)
        
        # Draw hat brim
        brim_rect = pygame.Rect(self.x + 20, self.y - 8, self.width - 40, 8)
        pygame.draw.ellipse(screen, (210, 180, 140), brim_rect)
        pygame.draw.ellipse(screen, (0, 0, 0), brim_rect, 2)
        
        # Draw cockpit window (elongated)
        window_rect = pygame.Rect(self.x + 15, self.y + 8, 50, 18)
        pygame.draw.ellipse(screen, (150, 200, 255), window_rect)
        pygame.draw.ellipse(screen, (0, 0, 0), window_rect, 2)
        
        # Draw big cartoon eyes (adjusted for elongated shape)
        eye1_center = (self.x + 25, self.y + 18)
        eye2_center = (self.x + 45, self.y + 18)
        
        # White eye background
        pygame.draw.circle(screen, (255, 255, 255), eye1_center, 8)
        pygame.draw.circle(screen, (255, 255, 255), eye2_center, 8)
        pygame.draw.circle(screen, (0, 0, 0), eye1_center, 8, 2)
        pygame.draw.circle(screen, (0, 0, 0), eye2_center, 8, 2)
        
        # Animated pupils that look around
        pupil_offset_x = int(3 * math.sin(self.hover_time * 2))
        pupil_offset_y = int(2 * math.cos(self.hover_time * 1.5))
        
        pupil1_pos = (eye1_center[0] + pupil_offset_x, eye1_center[1] + pupil_offset_y)
        pupil2_pos = (eye2_center[0] + pupil_offset_x, eye2_center[1] + pupil_offset_y)
        
        pygame.draw.circle(screen, (0, 0, 0), pupil1_pos, 4)
        pygame.draw.circle(screen, (0, 0, 0), pupil2_pos, 4)
        
        # Eye highlights
        pygame.draw.circle(screen, (255, 255, 255), (pupil1_pos[0] - 2, pupil1_pos[1] - 2), 2)
        pygame.draw.circle(screen, (255, 255, 255), (pupil2_pos[0] - 2, pupil2_pos[1] - 2), 2)
        
        # Draw tail rotor
        tail_x = self.x + self.width - 5
        tail_y = self.y + self.height // 2
        tail_rotor_radius = 8
        
        # Spinning tail rotor
        for i in range(3):
            angle = self.rotor_angle * 2 + i * (2 * math.pi / 3)  # 3 blades, faster spin
            blade_end_x = tail_x + tail_rotor_radius * math.cos(angle)
            blade_end_y = tail_y + tail_rotor_radius * math.sin(angle)
            pygame.draw.line(screen, (100, 100, 100), (tail_x, tail_y), (blade_end_x, blade_end_y), 2)
        
        # Tail rotor hub
        pygame.draw.circle(screen, (50, 50, 50), (tail_x, tail_y), 4)
        
        # Draw landing skids (adjusted for elongated shape)
        skid_y = self.y + self.height - 5
        pygame.draw.line(screen, (100, 100, 100), (self.x + 20, skid_y), (self.x + 35, skid_y), 4)
        pygame.draw.line(screen, (100, 100, 100), (self.x + 65, skid_y), (self.x + 80, skid_y), 4)

class Star:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 20
        self.collected = False
        self.bob_offset = 0
        self.bob_speed = 3
    
    def update(self, dt):
        self.x -= 100 * dt
        self.bob_offset += self.bob_speed * dt
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2 + math.sin(self.bob_offset) * 5, self.size, self.size)
    
    def draw(self, screen):
        if not self.collected:
            y_pos = self.y + math.sin(self.bob_offset) * 5
            # Draw star shape
            pygame.draw.circle(screen, (255, 255, 0), (int(self.x), int(y_pos)), self.size)
            pygame.draw.circle(screen, (255, 215, 0), (int(self.x), int(y_pos)), self.size, 3)

class MonsterTruckWorld(GameState):
    def __init__(self, screen, config, state_manager, audio_manager):
        super().__init__(screen, config, state_manager)
        self.audio_manager = audio_manager
        self.font = pygame.font.Font(None, 48)
        self.truck = MonsterTruck(100, config.SCREEN_HEIGHT - 150, config)
        self.stars = []
        self.ramps = []
        self.loopy_loops = []
        self.rival_trucks = []
        self.pickle_trucks = []
        self.cat_trucks = []
        self.helicopters = []
        self.trick_trucks = []
        self.companion_cats = []
        self.camo_blazes = []
        self.dino_trucks = []
        self.score = 0
        self.last_star_time = 0
        self.last_ramp_time = 0
        self.last_loop_time = 0
        self.last_rival_time = 0
        self.last_cat_time = 0
        self.last_helicopter_time = 0
        self.last_trick_time = 0
        self.last_camo_time = 0
        self.last_dino_time = 0
        self.ground_y = config.SCREEN_HEIGHT - 100
        self.grass_offset = 0  # For moving grass animation
        
    def enter(self):
        # Reset game state
        self.truck = MonsterTruck(100, self.config.SCREEN_HEIGHT - 150, self.config)
        self.stars = []
        self.ramps = []
        self.loopy_loops = []
        self.rival_trucks = []
        self.pickle_trucks = []
        self.cat_trucks = []
        self.helicopters = []
        self.trick_trucks = []
        self.companion_cats = []
        self.camo_blazes = []
        self.dino_trucks = []
        self.score = 0
        self.last_star_time = 0
        self.last_ramp_time = 0
        self.last_loop_time = 0
        self.last_rival_time = 0
        self.last_cat_time = 0
        self.last_helicopter_time = 0
        self.last_trick_time = 0
        self.last_camo_time = 0
        self.last_dino_time = 0
        self.grass_offset = 0
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                self.truck.jump()
                self.audio_manager.play_sound('jump')
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                self.truck.jump()
                self.audio_manager.play_sound('jump')
    
    def update(self, dt):
        self.truck.update(dt)
        
        # Update grass animation
        self.grass_offset += 100 * dt  # Move grass to show horizontal movement
        if self.grass_offset >= 20:  # Reset when it reaches the spacing
            self.grass_offset = 0
        
        # Removed obstacle spawning - ramps are the only ground objects now
        
        # Spawn stars
        self.last_star_time += dt
        if self.last_star_time > self.config.COLLECTIBLE_SPAWN_RATE:
            self.spawn_star()
            self.last_star_time = 0
        
        # Spawn ramps (now the primary ground objects) - less frequent
        self.last_ramp_time += dt
        if self.last_ramp_time > self.config.OBSTACLE_SPAWN_RATE * 3.0:  # Much less frequent ramps
            self.spawn_ramp()
            self.last_ramp_time = 0
        
        # Spawn loopy loops occasionally (rarer than ramps)
        self.last_loop_time += dt
        if self.last_loop_time > 25.0:  # Every 25 seconds (much rarer than ramps)
            self.spawn_loopy_loop()
            self.last_loop_time = 0
        
        # Spawn rival trucks occasionally
        self.last_rival_time += dt
        if self.last_rival_time > 12.0:  # Every 12 seconds
            self.spawn_rival_truck()
            self.last_rival_time = 0
        
        # Spawn cat trucks occasionally
        self.last_cat_time += dt
        if self.last_cat_time > 18.0:  # Every 18 seconds
            self.spawn_cat_truck()
            self.last_cat_time = 0
        
        # Spawn helicopters occasionally
        self.last_helicopter_time += dt
        if self.last_helicopter_time > 22.0:  # Every 22 seconds
            self.spawn_helicopter()
            self.last_helicopter_time = 0
        
        # Spawn trick trucks occasionally
        self.last_trick_time += dt
        if self.last_trick_time > 30.0:  # Every 30 seconds
            self.spawn_trick_truck()
            self.last_trick_time = 0
        
        # Spawn camo blaze occasionally
        self.last_camo_time += dt
        if self.last_camo_time > 35.0:  # Every 35 seconds
            self.spawn_camo_blaze()
            self.last_camo_time = 0
        
        # Spawn dino trucks occasionally
        self.last_dino_time += dt
        if self.last_dino_time > 40.0:  # Every 40 seconds
            self.spawn_dino_truck()
            self.last_dino_time = 0
        
        # Removed obstacle updates - using ramps only now
        
        # Update ramps
        for ramp in self.ramps[:]:
            ramp.update(dt)
            if ramp.x + ramp.width < 0:
                self.ramps.remove(ramp)
            elif not self.truck.is_jumping and not self.truck.in_loop and not self.truck.on_ramp and ramp.get_rect().colliderect(self.truck.get_rect()):
                # Start riding up the ramp
                self.truck.start_ramp_ride(ramp)
                self.audio_manager.play_sound('jump')
                self.score += 20  # Big bonus points for using ramps
        
        # Update loopy loops
        for loop in self.loopy_loops[:]:
            loop.update(dt)
            if loop.x + loop.width < 0:
                self.loopy_loops.remove(loop)
            elif not self.truck.in_loop and not self.truck.is_jumping and loop.get_entry_rect().colliderect(self.truck.get_rect()):
                # Enter the loop
                loop_center_x = loop.x + loop.width // 2
                loop_center_y = loop.y + 60
                self.truck.start_loop(loop_center_x, loop_center_y)
                self.score += 50  # Big bonus for completing loops
        
        # Update rival trucks
        for rival in self.rival_trucks[:]:
            rival.update(dt)
            if not rival.active:
                self.rival_trucks.remove(rival)
        
        # Update pickle trucks
        for pickle in self.pickle_trucks[:]:
            pickle.update(dt)
            if not pickle.active:
                self.pickle_trucks.remove(pickle)
        
        # Update cat trucks
        for cat in self.cat_trucks[:]:
            cat.update(dt)
            if not cat.active:
                self.cat_trucks.remove(cat)
        
        # Update helicopters
        for helicopter in self.helicopters[:]:
            helicopter.update(dt)
            if not helicopter.active:
                self.helicopters.remove(helicopter)
        
        # Update trick trucks
        for trick_truck in self.trick_trucks[:]:
            trick_truck.update(dt)
            if not trick_truck.active:
                self.trick_trucks.remove(trick_truck)
        
        # Update companion cats
        for cat in self.companion_cats[:]:
            cat.update(dt)
            if not cat.active:
                self.companion_cats.remove(cat)
        
        # Update camo blazes
        for camo_blaze in self.camo_blazes[:]:
            camo_blaze.update(dt)
            if not camo_blaze.active:
                self.camo_blazes.remove(camo_blaze)
        
        # Update dino trucks
        for dino_truck in self.dino_trucks[:]:
            dino_truck.update(dt)
            if not dino_truck.active:
                self.dino_trucks.remove(dino_truck)
        
        # Update stars
        for star in self.stars[:]:
            star.update(dt)
            if star.x + star.size < 0:
                self.stars.remove(star)
            elif not star.collected and star.get_rect().colliderect(self.truck.get_rect()):
                star.collected = True
                self.score += 10
                self.stars.remove(star)
                self.audio_manager.play_sound('success')
        
        # Removed obstacle collision detection - ramps are the only ground objects
    
    # Removed spawn_obstacle method - using ramps only
    
    def spawn_star(self):
        x = self.config.SCREEN_WIDTH + 50
        y = random.randint(200, self.config.SCREEN_HEIGHT - 200)
        star = Star(x, y)
        self.stars.append(star)
    
    def spawn_ramp(self):
        # Choose random ramp size with big ramps being rare
        ramp_choice = random.randint(1, 100)
        if ramp_choice <= 5:  # 5% chance for big ramps
            size = "big"
        elif ramp_choice <= 30:  # 25% chance for large
            size = "large"
        elif ramp_choice <= 65:  # 35% chance for medium
            size = "medium"
        else:  # 35% chance for small
            size = "small"
        
        # Only spawn ramps at the edge of visible screen
        x = self.config.SCREEN_WIDTH
        
        # Position ramp on ground (adjust for larger sizes)
        if size == "small":
            y = self.ground_y - 50
        elif size == "medium":
            y = self.ground_y - 75
        elif size == "large":
            y = self.ground_y - 100
        else:  # big
            y = self.ground_y - 150
            
        ramp = Ramp(x, y, size)
        self.ramps.append(ramp)
    
    def spawn_loopy_loop(self):
        x = self.config.SCREEN_WIDTH
        y = self.ground_y - 180  # Position loop above ground
        loop = LoopyLoop(x, y, self.config)
        self.loopy_loops.append(loop)
    
    def spawn_rival_truck(self):
        rival = RivalTruck(self.config)
        self.rival_trucks.append(rival)
        
        # Also spawn a pickle truck to follow the rival
        pickle = PickleTruck(self.config, rival)
        self.pickle_trucks.append(pickle)
    
    def spawn_cat_truck(self):
        cat = CatTruck(self.config)
        self.cat_trucks.append(cat)
    
    def spawn_helicopter(self):
        helicopter = Helicopter(self.config)
        self.helicopters.append(helicopter)
    
    def spawn_trick_truck(self):
        trick_truck = TrickTruck(self.config)
        self.trick_trucks.append(trick_truck)
        
        # Also spawn a companion cat
        companion_cat = CompanionCat(self.config, trick_truck)
        self.companion_cats.append(companion_cat)
    
    def spawn_camo_blaze(self):
        camo_blaze = CamoBlaze(self.config)
        self.camo_blazes.append(camo_blaze)
    
    def spawn_dino_truck(self):
        dino_truck = DinoTruck(self.config)
        self.dino_trucks.append(dino_truck)
    
    def draw(self):
        # Sky gradient background
        for y in range(self.config.SCREEN_HEIGHT):
            color_ratio = y / self.config.SCREEN_HEIGHT
            r = int(135 + (173 - 135) * color_ratio)
            g = int(206 + (216 - 206) * color_ratio)  
            b = int(235 + (230 - 235) * color_ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.config.SCREEN_WIDTH, y))
        
        # Draw ground
        ground_rect = pygame.Rect(0, self.ground_y, self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT - self.ground_y)
        pygame.draw.rect(self.screen, (34, 139, 34), ground_rect)
        
        # Draw animated grass texture on ground (moving to show horizontal movement)
        for x in range(-20, self.config.SCREEN_WIDTH + 20, 20):
            grass_x = x - self.grass_offset
            pygame.draw.line(self.screen, (0, 100, 0), (grass_x, self.ground_y), (grass_x, self.ground_y + 10), 2)
        
        # Draw ramps (the only ground objects now)
        for ramp in self.ramps:
            ramp.draw(self.screen)
        
        # Draw loopy loops
        for loop in self.loopy_loops:
            loop.draw(self.screen)
        
        # Draw stars
        for star in self.stars:
            star.draw(self.screen)
        
        # Draw rival trucks
        for rival in self.rival_trucks:
            rival.draw(self.screen)
        
        # Draw pickle trucks
        for pickle in self.pickle_trucks:
            pickle.draw(self.screen)
        
        # Draw cat trucks
        for cat in self.cat_trucks:
            cat.draw(self.screen)
        
        # Draw helicopters
        for helicopter in self.helicopters:
            helicopter.draw(self.screen)
        
        # Draw trick trucks
        for trick_truck in self.trick_trucks:
            trick_truck.draw(self.screen)
        
        # Draw companion cats
        for cat in self.companion_cats:
            cat.draw(self.screen)
        
        # Draw camo blazes
        for camo_blaze in self.camo_blazes:
            camo_blaze.draw(self.screen)
        
        # Draw dino trucks
        for dino_truck in self.dino_trucks:
            dino_truck.draw(self.screen)
        
        # Draw truck
        self.truck.draw(self.screen)
        
        # Draw UI
        score_text = self.font.render(f"Stars: {self.score}", True, self.config.BLACK)
        self.screen.blit(score_text, (20, 20))
        
        # Draw instructions
        instruction_text = self.font.render("Click/Space to Jump! Hit ramps for bigger jumps! (Up to 20x in air!)", True, self.config.BLACK)
        instruction_rect = instruction_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 50))
        self.screen.blit(instruction_text, instruction_rect)
        
        # Draw back button
        back_text = self.font.render("Press ESC for Menu", True, self.config.BLACK)
        self.screen.blit(back_text, (20, self.config.SCREEN_HEIGHT - 50))