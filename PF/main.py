import os
import sys
import array
import random
import time
import math
import pygame

# Initialize pygame and its components
pygame.mixer.pre_init(44100, -16, 2, 512)  # must be before pygame.init()
pygame.init()
pygame.font.init()
pygame.mixer.init()

# --- WINDOW CONFIGURATION ---
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 800
FPS = 60

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("MISSION IMPOSSIBLE: ESCAPE")
clock = pygame.time.Clock()

# --- COLOR PALETTE (TERRA FIGHTER THEME) ---
COLOR_BG_DARK = (20, 25, 22)       # Dark forest/slate background
COLOR_BG_LIGHT = (35, 45, 40)      # Lighter green/slate
COLOR_GOLD = (245, 180, 45)        # Vibrant orange/gold (health bars)
COLOR_GOLD_BRIGHT = (255, 200, 50) # Bright UI orange
COLOR_BRONZE = (110, 85, 60)       # Earthy brown
COLOR_CRIMSON = (200, 40, 50)      # Blood red/Crimson
COLOR_RED_GLOW = (255, 60, 60)     # Bright red glow
COLOR_TEXT_LIGHT = (240, 245, 245) # Crisp white/cyan tint
COLOR_TEXT_MUTED = (140, 160, 155) # Muted teal/grey
COLOR_PORTAL = (0, 220, 255)       # Cyan magic portal
COLOR_LASER = (0, 255, 220)        # Teal laser/magic
COLOR_OBSTACLE = (55, 70, 60)      # Mossy stone

# --- FONTS ---
# Fallback to standard system fonts, Georgia fits the Terra Fighter theme beautifully
def get_font(name, size, bold=False, italic=False):
    try:
        return pygame.font.SysFont(name, size, bold, italic)
    except:
        return pygame.font.Font(None, size)

FONT_TITLE = get_font("Consolas", 38, bold=True)
FONT_SUBTITLE = get_font("Consolas", 20, bold=True, italic=True)
FONT_MENU = get_font("Consolas", 18, bold=True)
FONT_UI = get_font("Consolas", 15, bold=True)
FONT_BODY = get_font("Consolas", 13)
FONT_BODY_BOLD = get_font("Consolas", 13, bold=True)
FONT_MONO = get_font("Consolas", 13)

# --- PARTICLE SYSTEM (BACKGROUND DUST STORM) ---
class ParticleSystem:
    def __init__(self, count=150):
        self.particles = []
        for _ in range(count):
            self.particles.append(self._create_particle(random_y=True))

    def _create_particle(self, random_y=False):
        return {
            "x": random.randint(0, WINDOW_WIDTH),
            "y": random.randint(0, WINDOW_HEIGHT) if random_y else -10,
            "vx": random.uniform(-1.5, -0.5), # Blows left
            "vy": random.uniform(1.0, 2.5),    # Blows down
            "size": random.randint(1, 3),
            "color": (
                random.randint(130, 200),
                random.randint(100, 160),
                random.randint(70, 120)
            ),
            "alpha": random.randint(40, 150)
        }

    def update(self):
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["x"] < -10 or p["y"] > WINDOW_HEIGHT + 10:
                # Reset particle at the top or right side
                p["x"] = random.randint(0, WINDOW_WIDTH + 100)
                p["y"] = -10
                p["vx"] = random.uniform(-1.5, -0.5)
                p["vy"] = random.uniform(1.0, 2.5)

    def draw(self, surface):
        for p in self.particles:
            p_surf = pygame.Surface((p["size"] * 2, p["size"] * 2), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (*p["color"], p["alpha"]), (p["size"], p["size"]), p["size"])
            surface.blit(p_surf, (int(p["x"]), int(p["y"])))

# --- SCREEN SHAKE & DYNAMIC GLOW UTILS ---
class ScreenShake:
    def __init__(self):
        self.duration = 0
        self.intensity = 0

    def trigger(self, duration, intensity):
        self.duration = duration
        self.intensity = intensity

    def get_offset(self):
        if self.duration > 0:
            self.duration -= 1
            dx = random.randint(-self.intensity, self.intensity)
            dy = random.randint(-self.intensity, self.intensity)
            return dx, dy
        return 0, 0

def draw_glow_circle(surface, center, radius, color, max_alpha=80):
    pass # Disabled glow circles to match new clean aesthetic

# --- PROGRAMMATIC GRAPHICAL DRAWERS ---
def draw_metallic_frame(surface, rect, border_width=4, fill_color=COLOR_BG_LIGHT):
    # Base background
    pygame.draw.rect(surface, fill_color, rect)
    
    # Outer dark golden border
    pygame.draw.rect(surface, COLOR_BRONZE, rect, border_width)
    
    # Inner light gold highlights
    inner_rect = rect.inflate(-border_width * 2, -border_width * 2)
    pygame.draw.rect(surface, COLOR_GOLD, inner_rect, 1)

    # Corner decorative triangles
    size = 12
    corners = [
        (rect.topleft, (rect.left + size, rect.top), (rect.left, rect.top + size)),
        (rect.topright, (rect.right - size, rect.top), (rect.right, rect.top + size)),
        (rect.bottomleft, (rect.left + size, rect.bottom), (rect.left, rect.bottom - size)),
        (rect.bottomright, (rect.right - size, rect.bottom), (rect.right, rect.bottom - size))
    ]
    for c_points in corners:
        pygame.draw.polygon(surface, COLOR_GOLD_BRIGHT, c_points)

def draw_menu_button(surface, rect, text, is_hovered, pressed=False):
    # Sleek, modern flat button style
    bg_color = (40, 60, 50) if is_hovered else (20, 25, 22)
    if pressed:
        bg_color = (50, 75, 60)
        
    # Draw button body
    pygame.draw.rect(surface, bg_color, rect, border_radius=4)
    
    # Left accent line
    accent_color = COLOR_GOLD_BRIGHT if is_hovered else COLOR_LASER
    accent_rect = pygame.Rect(rect.left, rect.top, 4, rect.height)
    pygame.draw.rect(surface, accent_color, accent_rect, border_top_left_radius=4, border_bottom_left_radius=4)
    
    # Top/Bottom faint lines for frame without a full box
    pygame.draw.line(surface, (30, 40, 35), (rect.left + 4, rect.top), (rect.right, rect.top), 1)
    pygame.draw.line(surface, (30, 40, 35), (rect.left + 4, rect.bottom - 1), (rect.right, rect.bottom - 1), 1)

    # Draw text
    text_surf = FONT_MENU.render(text, True, COLOR_TEXT_LIGHT if is_hovered else COLOR_TEXT_MUTED)
    text_rect = text_surf.get_rect(center=rect.center)
    if pressed:
        text_rect.x += 1
        text_rect.y += 1
    surface.blit(text_surf, text_rect)

def draw_warrior_silhouette(surface, x_pos, y_pos):
    # Tactical Hunt Man with original sizing and colors
    skin = (210, 150, 110)
    armor_dark = (40, 50, 45)
    armor_light = (80, 100, 90)
    pants_teal = (30, 60, 50)
    boots_col = (30, 40, 35)
    harness_col = (60, 40, 20)
    
    # Head
    pygame.draw.circle(surface, skin, (x_pos, y_pos), 25)
    
    # Hair (Short tactical)
    pygame.draw.polygon(surface, (20, 15, 10), [
        (x_pos - 25, y_pos - 5), (x_pos - 20, y_pos - 25),
        (x_pos, y_pos - 30), (x_pos + 20, y_pos - 20),
        (x_pos + 25, y_pos), (x_pos + 10, y_pos - 15)
    ])
    
    # Looking left: Earpiece/Glasses
    pygame.draw.circle(surface, COLOR_LASER, (x_pos - 15, y_pos + 5), 3) # Glowing eye
    pygame.draw.circle(surface, COLOR_LASER, (x_pos - 2, y_pos + 5), 3)
    
    # Body (Tactical shirt)
    chest_points = [
        (x_pos - 25, y_pos + 25), (x_pos + 25, y_pos + 25),
        (x_pos + 35, y_pos + 60), (x_pos + 25, y_pos + 130),
        (x_pos - 25, y_pos + 130), (x_pos - 35, y_pos + 60)
    ]
    pygame.draw.polygon(surface, armor_dark, chest_points)
    
    # Tactical lines
    pygame.draw.polygon(surface, armor_light, [
        (x_pos - 15, y_pos + 25), (x_pos + 15, y_pos + 25),
        (x_pos + 20, y_pos + 80), (x_pos, y_pos + 120), (x_pos - 20, y_pos + 80)
    ], 2)
    
    # Harness
    pygame.draw.line(surface, harness_col, (x_pos - 35, y_pos + 45), (x_pos + 25, y_pos + 130), 8)
    pygame.draw.line(surface, harness_col, (x_pos + 35, y_pos + 45), (x_pos - 25, y_pos + 130), 8)
    pygame.draw.circle(surface, COLOR_GOLD_BRIGHT, (x_pos, y_pos + 85), 6) # Buckle
    
    # Shoulder pads
    pygame.draw.circle(surface, COLOR_GOLD, (x_pos - 35, y_pos + 35), 12)
    pygame.draw.circle(surface, COLOR_GOLD, (x_pos + 35, y_pos + 35), 12)
    
    # Pants (down to 310)
    pants_points = [
        (x_pos - 25, y_pos + 130), (x_pos + 25, y_pos + 130),
        (x_pos + 30, y_pos + 180), (x_pos + 22, y_pos + 310),
        (x_pos + 5, y_pos + 310), (x_pos, y_pos + 200),
        (x_pos - 5, y_pos + 310), (x_pos - 22, y_pos + 310),
        (x_pos - 30, y_pos + 180)
    ]
    pygame.draw.polygon(surface, pants_teal, pants_points)
    pygame.draw.line(surface, COLOR_GOLD, (x_pos - 28, y_pos + 135), (x_pos + 28, y_pos + 135), 6)
    
    # Boots (down to 360)
    pygame.draw.polygon(surface, boots_col, [
        (x_pos - 24, y_pos + 310), (x_pos - 4, y_pos + 310),
        (x_pos - 2, y_pos + 360), (x_pos - 30, y_pos + 360)
    ])
    pygame.draw.line(surface, COLOR_GOLD, (x_pos - 24, y_pos + 325), (x_pos - 3, y_pos + 325), 3)

    pygame.draw.polygon(surface, boots_col, [
        (x_pos + 4, y_pos + 310), (x_pos + 24, y_pos + 310),
        (x_pos + 30, y_pos + 360), (x_pos + 2, y_pos + 360)
    ])
    pygame.draw.line(surface, COLOR_GOLD, (x_pos + 4, y_pos + 325), (x_pos + 25, y_pos + 325), 3)
    
    # Left Arm
    pygame.draw.line(surface, armor_dark, (x_pos - 35, y_pos + 45), (x_pos - 75, y_pos + 70), 14)
    pygame.draw.line(surface, skin, (x_pos - 75, y_pos + 70), (x_pos - 95, y_pos + 110), 12)
    
    # Right Arm
    pygame.draw.line(surface, armor_dark, (x_pos + 35, y_pos + 45), (x_pos + 65, y_pos + 90), 14)
    pygame.draw.line(surface, skin, (x_pos + 65, y_pos + 90), (x_pos + 80, y_pos + 130), 12)
    pygame.draw.line(surface, COLOR_GOLD, (x_pos + 70, y_pos + 110), (x_pos + 85, y_pos + 160), 6)
    
    # Laser Gun
    weapon_center = (x_pos - 95, y_pos + 110)
    gun_color = (50, 50, 50)
    pygame.draw.rect(surface, gun_color, (weapon_center[0] - 10, weapon_center[1] - 5, 12, 18))
    pygame.draw.rect(surface, gun_color, (weapon_center[0] - 35, weapon_center[1] - 10, 30, 10))
    pygame.draw.circle(surface, COLOR_LASER, (weapon_center[0] - 35, weapon_center[1] - 5), 4)
    pygame.draw.line(surface, COLOR_LASER, (weapon_center[0] - 35, weapon_center[1] - 5), (weapon_center[0] - 80, weapon_center[1] - 5), 2)

# --- EXPLOSION PARTICLE EFFECT ---
class Explosion:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.particles = []
        for _ in range(25):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 6)
            self.particles.append({
                "px": x, "py": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": random.randint(15, 30),
                "size": random.randint(2, 5)
            })

    def update(self):
        for p in self.particles:
            p["px"] += p["vx"]
            p["py"] += p["vy"]
            p["vx"] *= 0.95
            p["vy"] *= 0.95
            p["life"] -= 1
        self.particles = [p for p in self.particles if p["life"] > 0]

    def draw(self, surface):
        for p in self.particles:
            alpha = int((p["life"] / 30.0) * 255)
            p_surf = pygame.Surface((p["size"] * 2, p["size"] * 2), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (*self.color, alpha), (p["size"], p["size"]), p["size"])
            surface.blit(p_surf, (int(p["px"] - p["size"]), int(p["py"] - p["size"])))

# --- GAME LOGIC ENTITIES ---
class Player:
    def __init__(self, col, row):
        # We start with float coordinates for smoothness
        self.x = col * 14.0
        self.y = row * 14.0
        self.vis_x = self.x
        self.vis_y = self.y
        self.hit_cooldown = 0
        self.facing = 'w'

    def update(self):
        # Smooth interpolation to grid target
        self.vis_x += (self.x - self.vis_x) * 0.25
        self.vis_y += (self.y - self.vis_y) * 0.25
        if self.hit_cooldown > 0:
            self.hit_cooldown -= 1
        if getattr(self, 'dash_cooldown', 0) > 0:
            self.dash_cooldown -= 1

    def draw(self, surface, offset_x, offset_y):
        x = offset_x + self.vis_x + 7
        y = offset_y + self.vis_y + 7
        
        # Tactical Hunt Man (Colors like before)
        skin = (210, 150, 110)
        armor_dark = (40, 50, 45)
        armor_light = (80, 100, 90)
        pants_teal = (30, 60, 50)
        gold = COLOR_GOLD
        
        if self.hit_cooldown % 6 < 3:
            gold = COLOR_RED_GLOW
            armor_dark = (80, 30, 30) # Flash red
            
        # Draw legs (stepping)
        step = math.sin(time.time() * 10) * 4 if abs(self.x - self.vis_x) > 1 or abs(self.y - self.vis_y) > 1 else 0
        pygame.draw.rect(surface, pants_teal, (int(x - 5), int(y + 2 + step), 4, 10))
        pygame.draw.rect(surface, pants_teal, (int(x + 1), int(y + 2 - step), 4, 10))
        
        # Harness/Vest
        pygame.draw.polygon(surface, armor_dark, [(x-7, y-8), (x+7, y-8), (x+5, y+4), (x-5, y+4)])
        pygame.draw.rect(surface, armor_light, (int(x - 5), int(y - 6), 10, 8), border_radius=1)
        pygame.draw.line(surface, gold, (x-4, y-2), (x+4, y-2), 2)
        
        # Shoulders
        pygame.draw.circle(surface, gold, (int(x - 7), int(y - 6)), 4)
        pygame.draw.circle(surface, gold, (int(x + 7), int(y - 6)), 4)
        
        # Head
        pygame.draw.circle(surface, skin, (int(x), int(y - 12)), 6)
        # Hair
        pygame.draw.arc(surface, (20, 15, 10), (int(x-6), int(y-18), 12, 12), 0, math.pi, 3)
        
        # Earpiece / Glasses
        if self.facing == 's':
            pygame.draw.line(surface, COLOR_LASER, (x-3, y-12), (x+3, y-12), 2)
        elif self.facing == 'w':
            pass
        elif self.facing == 'a':
            pygame.draw.circle(surface, COLOR_LASER, (int(x-4), int(y-12)), 2)
        elif self.facing == 'd':
            pygame.draw.circle(surface, COLOR_LASER, (int(x+4), int(y-12)), 2)
            
        # Weapon (Laser Gun) based on facing
        weapon_color = (50, 50, 50)
        if self.facing == 'w':
            pygame.draw.line(surface, weapon_color, (x+5, y-2), (x+5, y-12), 2)
            pygame.draw.circle(surface, gold, (int(x+5), int(y-12)), 2)
        elif self.facing == 's':
            pygame.draw.line(surface, weapon_color, (x+5, y-2), (x+5, y+8), 2)
            pygame.draw.circle(surface, gold, (int(x+5), int(y+8)), 2)
        elif self.facing == 'a':
            pygame.draw.line(surface, weapon_color, (x-2, y), (x-12, y), 2)
            pygame.draw.circle(surface, gold, (int(x-12), int(y)), 2)
        elif self.facing == 'd':
            pygame.draw.line(surface, weapon_color, (x+2, y), (x+12, y), 2)
            pygame.draw.circle(surface, gold, (int(x+12), int(y)), 2)

class Robot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vis_x = x
        self.vis_y = y
        self.fire_cooldown = random.randint(30, 60)

    def update(self):
        self.vis_x += (self.x - self.vis_x) * 0.3
        self.vis_y += (self.y - self.vis_y) * 0.3

    def draw(self, surface, offset_x, offset_y):
        x = offset_x + self.vis_x + 7
        y = offset_y + self.vis_y + 7
        
        # Ninja/Mech Guard Design
        armor = (30, 40, 35)
        accent = COLOR_LASER
        
        # Legs
        step = math.sin(time.time() * 15 + x) * 3
        pygame.draw.line(surface, armor, (x-4, y+2), (x-6, y+10-step), 3)
        pygame.draw.line(surface, armor, (x+4, y+2), (x+6, y+10+step), 3)
        
        # Torso
        pygame.draw.polygon(surface, armor, [(x-8, y-6), (x+8, y-6), (x+6, y+4), (x-6, y+4)])
        pygame.draw.line(surface, accent, (x-4, y-2), (x+4, y-2), 2)
        
        # Shoulders (sharp pads)
        pygame.draw.polygon(surface, (50, 60, 55), [(x-12, y-8), (x-6, y-10), (x-6, y-4)])
        pygame.draw.polygon(surface, (50, 60, 55), [(x+12, y-8), (x+6, y-10), (x+6, y-4)])
        
        # Head (triangular mask)
        pygame.draw.polygon(surface, (20, 20, 20), [(x-5, y-14), (x+5, y-14), (x, y-6)])
        pygame.draw.circle(surface, accent, (int(x), int(y-11)), 2)

class Soloman:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vis_x = x
        self.vis_y = y
        self.fire_cooldown = random.randint(40, 90)

    def update(self):
        self.vis_x += (self.x - self.vis_x) * 0.2
        self.vis_y += (self.y - self.vis_y) * 0.2

    def draw(self, surface, offset_x, offset_y):
        x = offset_x + self.vis_x + 7
        y = offset_y + self.vis_y + 7
        
        phase_2 = getattr(self, 'phase', 1) == 2
        
        # Colors change in phase 2
        armor_base = (10, 5, 5) if phase_2 else (20, 25, 30)
        armor_plate = (100, 30, 30) if phase_2 else (70, 80, 75)
        gold = (255, 100, 50) if phase_2 else COLOR_GOLD_BRIGHT
        energy = (255, 50, 50) if phase_2 else COLOR_PORTAL
        
        # Giant Cape
        cape_sway = math.sin(time.time() * (6 if phase_2 else 3)) * 5
        cape_color = (80, 10, 10) if phase_2 else (40, 10, 10)
        pygame.draw.polygon(surface, cape_color, [(x-18, y-6), (x+18, y-6), (x+25+cape_sway, y+30), (x-25+cape_sway, y+30)])
        
        # Spiked Pauldrons (Shoulders)
        pygame.draw.polygon(surface, armor_base, [(x-16, y-12), (x-22, y-18), (x-12, y-18)])
        pygame.draw.polygon(surface, armor_base, [(x+16, y-12), (x+22, y-18), (x+12, y-18)])
        
        # Heavy Legs
        step = math.sin(time.time() * 10) * 4 if abs(self.x - self.vis_x) > 1 else 0
        pygame.draw.rect(surface, armor_base, (int(x-12), int(y+6-step), 10, 16))
        pygame.draw.rect(surface, armor_base, (int(x+2), int(y+6+step), 10, 16))
        
        # Huge Torso Shielding
        pygame.draw.polygon(surface, armor_plate, [(x-18, y-14), (x+18, y-14), (x+12, y+10), (x-12, y+10)])
        pygame.draw.polygon(surface, gold, [(x-18, y-14), (x+18, y-14), (x+12, y+10), (x-12, y+10)], 3)
        
        # Energy Core (Eye)
        core_radius = 5 + int(math.sin(time.time() * 10) * 2) if phase_2 else 4
        pygame.draw.circle(surface, energy, (int(x), int(y-4)), core_radius)
        
        # Horned Helmet
        pygame.draw.polygon(surface, armor_plate, [(x-8, y-22), (x+8, y-22), (x, y-12)])
        pygame.draw.line(surface, gold, (x-8, y-22), (x-14, y-30), 3)
        pygame.draw.line(surface, gold, (x+8, y-22), (x+14, y-30), 3)
        
        # Weapon (Double bladed staff)
        spin = time.time() * 10
        wx1 = x + math.cos(spin) * 20
        wy1 = y + math.sin(spin) * 20
        wx2 = x - math.cos(spin) * 20
        wy2 = y - math.sin(spin) * 20
        pygame.draw.line(surface, gold, (wx1, wy1), (wx2, wy2), 3)
        pygame.draw.circle(surface, energy, (int(wx1), int(wy1)), 4)
        pygame.draw.circle(surface, energy, (int(wx1), int(wy1)), 4)
        pygame.draw.circle(surface, energy, (int(wx2), int(wy2)), 4)

class EnemyLaser:
    def __init__(self, x, y, dir_key, is_little=False):
        self.x = x
        self.y = y
        self.dir = dir_key
        self.speed = 12.0
        self.vis_x = x
        self.vis_y = y
        self.is_little = is_little

    def update(self):
        if self.dir == 'w': self.y -= self.speed
        elif self.dir == 's': self.y += self.speed
        elif self.dir == 'a': self.x -= self.speed
        elif self.dir == 'd': self.x += self.speed
        elif self.dir == 'nw':
            self.x -= self.speed * 0.707
            self.y -= self.speed * 0.707
        elif self.dir == 'ne':
            self.x += self.speed * 0.707
            self.y -= self.speed * 0.707
        elif self.dir == 'sw':
            self.x -= self.speed * 0.707
            self.y += self.speed * 0.707
        elif self.dir == 'se':
            self.x += self.speed * 0.707
            self.y += self.speed * 0.707
        self.vis_x = self.x
        self.vis_y = self.y

    def draw(self, surface, offset_x, offset_y):
        x = offset_x + self.vis_x + 7
        y = offset_y + self.vis_y + 7
        pygame.draw.circle(surface, COLOR_CRIMSON, (int(x), int(y)), 4)
        trail = 15
        if self.dir == 'w': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x, y+trail), 4)
        elif self.dir == 's': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x, y-trail), 4)
        elif self.dir == 'a': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x+trail, y), 4)
        elif self.dir == 'd': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x-trail, y), 4)
        elif self.dir == 'nw': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x+trail*0.707, y+trail*0.707), 4)
        elif self.dir == 'ne': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x-trail*0.707, y+trail*0.707), 4)
        elif self.dir == 'sw': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x+trail*0.707, y-trail*0.707), 4)
        elif self.dir == 'se': pygame.draw.line(surface, COLOR_CRIMSON, (x, y), (x-trail*0.707, y-trail*0.707), 4)

class EliteRobot:
    """A bigger, more dangerous elite enemy."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vis_x = x
        self.vis_y = y
        self.fire_cooldown = random.randint(60, 120)

    def update(self):
        self.vis_x += (self.x - self.vis_x) * 0.25
        self.vis_y += (self.y - self.vis_y) * 0.25

    def draw(self, surface, offset_x, offset_y):
        x = offset_x + self.vis_x + 7
        y = offset_y + self.vis_y + 7

        steel    = (30, 38, 50)
        steel_hi = (60, 75, 95)
        gold     = COLOR_GOLD
        red      = COLOR_RED_GLOW
        step = math.sin(time.time() * 10 + x) * 2

        # --- Short compact legs ---
        pygame.draw.rect(surface, steel, (int(x-5), int(y+5-step), 4, 8))
        pygame.draw.rect(surface, steel, (int(x+1), int(y+5+step), 4, 8))
        # Boot highlights
        pygame.draw.rect(surface, gold, (int(x-6), int(y+12-step), 6, 2))
        pygame.draw.rect(surface, gold, (int(x+1), int(y+12+step), 6, 2))

        # --- Compact trapezoidal torso ---
        pygame.draw.polygon(surface, steel_hi, [
            (x-8, y-8), (x+8, y-8),
            (x+6, y+6), (x-6, y+6)
        ])
        pygame.draw.polygon(surface, gold, [
            (x-8, y-8), (x+8, y-8),
            (x+6, y+6), (x-6, y+6)
        ], 1)

        # --- Pulsing chest core ---
        pulse = int(math.sin(time.time() * 7) * 1)
        pygame.draw.circle(surface, red, (int(x), int(y)), 2 + pulse)

        # --- Small shoulder pads (NOT protruding far) ---
        pygame.draw.rect(surface, steel, (int(x-12), int(y-8), 5, 7))
        pygame.draw.rect(surface, steel, (int(x+7),  int(y-8), 5, 7))
        # Tiny cannon tips
        pygame.draw.line(surface, red, (int(x-12), int(y-2)), (int(x-14), int(y-2)), 2)
        pygame.draw.line(surface, red, (int(x+12), int(y-2)), (int(x+14), int(y-2)), 2)

        # --- Compact helmet ---
        pygame.draw.rect(surface, steel, (int(x-6), int(y-18), 12, 11), border_radius=3)
        pygame.draw.rect(surface, gold,  (int(x-6), int(y-18), 12, 11), 1, border_radius=3)
        # Single glowing visor slit
        pygame.draw.rect(surface, red, (int(x-4), int(y-14), 8, 3), border_radius=1)
        # Short antenna
        pygame.draw.line(surface, steel_hi, (int(x), int(y-18)), (int(x), int(y-23)), 1)
        pygame.draw.circle(surface, red, (int(x), int(y-23)), 2)

class Laser:
    def __init__(self, x, y, dir_key):
        self.x = x
        self.y = y
        self.vis_x = x
        self.vis_y = y
        self.dir = dir_key
        self.speed = 25.0

    def update(self):
        if self.dir == 'w':
            self.y -= self.speed
        elif self.dir == 's':
            self.y += self.speed
        elif self.dir == 'a':
            self.x -= self.speed
        elif self.dir == 'd':
            self.x += self.speed
        
        self.vis_x = self.x
        self.vis_y = self.y

    def draw(self, surface, offset_x, offset_y):
        x = offset_x + self.vis_x + 7
        y = offset_y + self.vis_y + 7
        
        # Sleek laser bolt
        pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), 3)
        trail_len = 15
        if self.dir == 'w':
            pygame.draw.line(surface, COLOR_LASER, (x, y), (x, y + trail_len), 4)
        elif self.dir == 's':
            pygame.draw.line(surface, COLOR_LASER, (x, y), (x, y - trail_len), 4)
        elif self.dir == 'a':
            pygame.draw.line(surface, COLOR_LASER, (x, y), (x + trail_len, y), 4)
        elif self.dir == 'd':
            pygame.draw.line(surface, COLOR_LASER, (x, y), (x - trail_len, y), 4)

# --- SOUND MANAGER (100% programmatic, no audio files needed) ---
class SoundManager:
    """Generates all game sounds procedurally using sine/noise waves."""

    SR = 44100  # sample rate

    def __init__(self):
        self.ok = pygame.mixer.get_init() is not None
        if not self.ok:
            return
        try:
            self.shoot      = self._sweep(900, 180, 0.13, 0.45)
            self.hit_enemy  = self._explosion(0.28, 0.55)
            self.hit_boss   = self._explosion(0.40, 0.70)
            self.hit_player = self._square(160, 0.22, 0.50)
            self.move       = self._step(0.06, 0.25)
            self.level_up   = self._arpeggio([523, 659, 784, 1047], 0.10, 0.40)
            self.you_win    = self._arpeggio([523, 659, 784, 1047, 1319, 1568], 0.13, 0.45)
            self.game_over  = self._arpeggio([440, 370, 294, 220], 0.16, 0.45)
            self._win_played = False
            self._over_played = False
        except Exception:
            self.ok = False

    # ------------------------------------------------------------------ helpers
    def _buf(self, mono):
        """Convert mono list of ints → stereo pygame.mixer.Sound."""
        buf = array.array('h')
        for v in mono:
            v = max(-32767, min(32767, v))
            buf.append(v)
            buf.append(v)   # duplicate for stereo
        return pygame.mixer.Sound(buffer=buf)

    def _sweep(self, f0, f1, dur, vol=0.4):
        """Frequency sweep (laser zap)."""
        n = int(self.SR * dur)
        phase = 0.0
        s = []
        for i in range(n):
            frac = i / n
            freq = f0 + (f1 - f0) * frac
            phase += 2 * math.pi * freq / self.SR
            env = (1.0 - frac) ** 0.7
            s.append(int(math.sin(phase) * vol * env * 32767))
        return self._buf(s)

    def _square(self, freq, dur, vol=0.35):
        """Square wave buzz (player hit)."""
        n = int(self.SR * dur)
        s = []
        for i in range(n):
            frac = i / n
            env = (1.0 - frac) ** 0.5
            raw = 1.0 if math.sin(2 * math.pi * freq * i / self.SR) >= 0 else -1.0
            s.append(int(raw * vol * env * 32767))
        return self._buf(s)

    def _explosion(self, dur, vol=0.5):
        """Noise burst + low thump (explosion)."""
        n = int(self.SR * dur)
        s = []
        for i in range(n):
            frac = i / n
            env = (1.0 - frac) ** 1.5
            noise = random.uniform(-1, 1) * 0.65
            thump_t = i / self.SR
            thump = math.sin(2 * math.pi * 70 * thump_t) * max(0, 1 - frac * 4) * 0.5
            s.append(int((noise + thump) * vol * env * 32767))
        return self._buf(s)

    def _arpeggio(self, notes, note_dur, vol=0.40):
        """Short musical arpeggio (level-up / win / lose)."""
        s = []
        for freq in notes:
            n = int(self.SR * note_dur)
            for i in range(n):
                frac = i / n
                env = math.sin(math.pi * frac)     # bell envelope
                s.append(int(math.sin(2 * math.pi * freq * i / self.SR)
                             * vol * env * 32767))
        return self._buf(s)

    def _step(self, dur, vol=0.15):
        """Low thud footstep."""
        n = int(self.SR * dur)
        s = []
        for i in range(n):
            frac = i / n
            env = (1.0 - frac) ** 2
            # low frequency tap + a tiny bit of noise
            val = math.sin(2 * math.pi * 120 * (i / self.SR)) * 0.7 + random.uniform(-0.3, 0.3)
            s.append(int(val * vol * env * 32767))
        return self._buf(s)

    # ------------------------------------------------------------------ public
    def play(self, sound, loops=0):
        if self.ok:
            try:
                sound.play(loops=loops)
            except Exception:
                pass

    def reset_oneshots(self):
        """Call at the start of every new game so win/over sounds replay."""
        self._win_played  = False
        self._over_played = False

    def play_win(self):
        if not self._win_played:
            self.play(self.you_win)
            self._win_played = True

    def play_over(self):
        if not self._over_played:
            self.play(self.game_over)
            self._over_played = True


# Global sound manager instance
sfx = SoundManager()

class Game:
    def __init__(self):
        self.state = "MENU"
        self.player_name = ""
        self.level = 1
        self.score = 0
        self.lives = 3
        self.little_laser_hits = 0
        
        # Grid parameters — board fills upper portion, HUD sits below
        self.rows_count = 52
        self.cols_count = 56
        self.board_width  = self.cols_count * 14   # 784px
        self.board_height = self.rows_count * 14   # 728px
        self.board_x = (WINDOW_WIDTH - self.board_width) // 2   # centered
        self.board_y = 10

        # Background dust storm
        self.particles = ParticleSystem(180)
        self.shake = ScreenShake()
        
        # Entities lists
        self.player = None
        self.robots = []
        self.soloman = None
        self.laser = None 
        self.extra_lasers = []  # multishot side bolts
        self.enemy_lasers = []
        self.obstacles = []
        self.explosions = []
        self.door_col = 0
        
        # Timers
        self.start_time = 0
        self.sec_counter = 0
        self.last_robot_move = 0
        self.last_soloman_move = 0
        self.pending_respawns = []
        self.soloman_lives = 3
        
        self.hit_stop_timer = 0
        self.scorch_marks = []
        
        # --- Upgrades ---
        self.upgrade_multishot = False
        self.upgrade_speed    = 0   # 0-3, each adds 0.3 to movement
        self.upgrade_health   = 0   # 0-3, each adds 1 bonus life on purchase
        
        # Input parameters
        self.input_active = True
        self.input_cursor_timer = 0
        
        # Pre-load highscores
        self.highscores = []
        self.load_highscores()

        # Menu buttons list of rects
        self.menu_btn_rects = [
            pygame.Rect(100, 310, 260, 48),  # Start Game
            pygame.Rect(100, 400, 260, 48),  # Leaderboard
            pygame.Rect(100, 490, 260, 48),  # Rules
            pygame.Rect(100, 580, 260, 48)   # Exit
        ]

    def start_new_game(self):
        self.level = 1
        self.score = 0
        self.lives = 3
        self.laser = None
        self.extra_lasers = []
        self.enemy_lasers = []
        self.explosions = []
        self.scorch_marks = []
        self.hit_stop_timer = 0
        self.upgrade_multishot = False
        self.upgrade_speed = 0
        self.upgrade_health = 0
        sfx.reset_oneshots()
        self.generate_level()
        self.state = "PLAYING"
        self.start_time = time.time()
        self.sec_counter = time.time()

    def generate_level(self):
        # 1. Reset Entities
        self.player = Player(self.cols_count // 2, self.rows_count - 3)  # Centered at bottom
        self.laser = None
        self.extra_lasers = []
        self.enemy_lasers = []
        self.pending_respawns = []
        self.soloman_lives = 3

        # 2. Door portal placement at the top wall (row 0)
        self.door_col = random.randint(2, self.cols_count - 6)

        # ------------------------------------------------------------------ #
        # 3. Create Obstacles — BAND-BASED even distribution, fixed width      #
        # ------------------------------------------------------------------ #
        self.obstacles = []
        # Width is fixed per level (not increasing too fast)
        width = 4 + self.level              # 5, 6, 7, 8, 9 per level
        
        if self.level <= 2:
            count = 4 + (self.level - 1) * 2
        else:
            count = 6 + (self.level - 2)

        # Divide the playable rows into equal vertical bands
        min_row = 6
        max_row = self.rows_count - 8       # keep clear near top & player spawn
        band_h  = max(3, (max_row - min_row) // count)
        GAP     = 4   # min column gap between walls on the same or adjacent rows

        for band_idx in range(count):
            band_start = min_row + band_idx * band_h
            band_end   = min(max_row, band_start + band_h - 1)
            # Try up to 40 random positions inside this band
            for _attempt in range(40):
                rand_row = random.randint(band_start, max(band_start, band_end))
                rand_col = random.randint(3, self.cols_count - width - 3)

                overlap = False
                for ox, oy, ow in self.obstacles:
                    if abs(rand_row - oy) <= 2:
                        if not (rand_col > ox + ow + GAP or rand_col + width + GAP < ox):
                            overlap = True
                            break
                if not overlap:
                    self.obstacles.append((rand_col, rand_row, width))
                    break

        # ------------------------------------------------------------------ #
        # 4. Create Robots — placed on free cells only                        #
        # ------------------------------------------------------------------ #
        self.robots = []
        self.elite_robots = []
        
        # Level-dependent counts and types
        if self.level == 1:
            enemy_count = 3
            max_elites = 0
            has_soloman = False
            self.soloman_lives = 0
        elif self.level == 2:
            enemy_count = 4
            max_elites = 1
            has_soloman = False
            self.soloman_lives = 0
        elif self.level == 3:
            enemy_count = 5
            max_elites = 2
            has_soloman = False
            self.soloman_lives = 0
        elif self.level == 4:
            enemy_count = 5
            max_elites = 2
            has_soloman = True
            self.soloman_lives = 1
        else:  # level >= 5
            enemy_count = 6
            max_elites = 3
            has_soloman = True
            self.soloman_lives = 3

        occupied = set()  # track occupied grid cells to avoid robot overlap

        def cell_free(rx, ry):
            """True when grid cell (rx,ry) is clear — checks at entity CENTER."""
            if (rx, ry) in occupied:
                return False
            # Use center of the 14px cell
            cx = rx * 14.0 + 7
            cy = ry * 14.0 + 7
            return not self.check_cell_collision(cx, cy, exclude_player=True)

        for _ in range(enemy_count * 20):
            if len(self.robots) >= enemy_count:
                break
            rx = random.randint(3, self.cols_count - 5)
            ry = random.randint(3, self.rows_count - 5)
            if cell_free(rx, ry):
                self.robots.append(Robot(rx * 14.0, ry * 14.0))
                occupied.add((rx, ry))

        # 4b. Elite Robots
        for _ in range(200):
            if len(self.elite_robots) >= max_elites:
                break
            rx = random.randint(3, self.cols_count - 8)
            ry = random.randint(3, self.rows_count - 5)
            if cell_free(rx, ry):
                self.elite_robots.append(EliteRobot(rx * 14.0, ry * 14.0))
                occupied.add((rx, ry))

        # 5. Solomon Lane (Boss) — guaranteed free cell
        self.soloman = None
        if has_soloman:
            for _ in range(500):
                sx = random.randint(3, self.cols_count - 5)
                sy = random.randint(3, self.rows_count - 5)
                if cell_free(sx, sy):
                    self.soloman = Soloman(sx * 14.0, sy * 14.0)
                    occupied.add((sx, sy))
                    break

    def level_up(self):
        self.level += 1
        self.score += 5
        self.laser = None
        self.enemy_lasers = []
        self.save_highscores()
        sfx.play(sfx.level_up)

        if self.level > 5:
            self.state = "YOU_WIN"
        else:
            self.state = "UPGRADE_SHOP"
            self.last_robot_move = time.time()

    def check_cell_collision(self, x, y, exclude_player=False):
        # x,y are expected to be the CENTER of the entity
        # Check boundaries
        if x < 21 or x >= self.board_width - 21 or y < 21 or y >= self.board_height - 21:
            return True

        # Check obstacles — wall is 28px tall, 12px safety buffer all around
        for ox, oy, ow in self.obstacles:
            ox_px = ox * 14
            oy_px = oy * 14
            ow_px = ow * 14
            wall_h = 28
            if (ox_px - 12 <= x <= ox_px + ow_px + 12 and
                    oy_px - 12 <= y <= oy_px + wall_h + 12):
                return True

        # Check against player
        if not exclude_player and self.player:
            if abs(self.player.x - x) < 20 and abs(self.player.y - y) < 20:
                return True

        return False

    def check_player_collision_at(self, px, py):
        # px, py = player top-left; check center = px+7, py+7
        cx, cy = px + 7, py + 7
        # Boundaries
        if cx < 21 or cx >= self.board_width - 21 or cy < 21 or cy >= self.board_height - 21:
            return "WALL"

        # Obstacles — same 12px buffer, checked at player center
        for ox, oy, ow in self.obstacles:
            ox_px = ox * 14
            oy_px = oy * 14
            ow_px = ow * 14
            wall_h = 28
            if (ox_px - 12 <= cx <= ox_px + ow_px + 12 and
                    oy_px - 12 <= cy <= oy_px + wall_h + 12):
                return "OBSTACLE"

        # Solomon
        if self.soloman:
            if abs(self.soloman.x - px) < 25 and abs(self.soloman.y - py) < 25:
                return "SOLOMAN"

        # Robots
        for robot in self.robots:
            if abs(robot.x - px) < 18 and abs(robot.y - py) < 18:
                return "ROBOT"

        # Elite Robots
        for er in self.elite_robots:
            if abs(er.x - px) < 20 and abs(er.y - py) < 20:
                return "ELITE"

        return None

    def trigger_player_hit(self):
        self.lives -= 1
        self.player.hit_cooldown = 45
        self.shake.trigger(20, 10)
        sfx.play(sfx.hit_player)

        if self.lives <= 0:
            sfx.play_over()
            self.save_highscores()
            self.state = "GAME_OVER"

    def handle_player_movement(self, dx, dy):
        base_speed = 28.0
        speed = base_speed + getattr(self, 'upgrade_speed', 0) * 8.0
        new_px = self.player.x + dx * speed
        new_py = self.player.y + dy * speed

        # Update facing direction
        if dx > 0: self.player.facing = 'd'
        elif dx < 0: self.player.facing = 'a'
        elif dy > 0: self.player.facing = 's'
        elif dy < 0: self.player.facing = 'w'

        collision = self.check_player_collision_at(new_px, new_py)
        if collision is None:
            self.player.x = new_px
            self.player.y = new_py
            sfx.play(sfx.move)
        elif collision in ("WALL", "OBSTACLE"):
            # Bumping into wall/obstacle simply blocks movement
            pass
        else:
            # Bumping into enemy
            if self.player.hit_cooldown == 0:
                self.trigger_player_hit()

    def handle_player_dash(self):
        if getattr(self.player, 'dash_cooldown', 0) > 0:
            return
        
        dx, dy = 0, 0
        if self.player.facing == 'w': dy = -1
        elif self.player.facing == 's': dy = 1
        elif self.player.facing == 'a': dx = -1
        elif self.player.facing == 'd': dx = 1
        
        self.player.hit_cooldown = 15
        for _ in range(3):
            speed = 28.0
            new_px = self.player.x + dx * speed
            new_py = self.player.y + dy * speed
            collision = self.check_player_collision_at(new_px, new_py)
            if collision in ("WALL", "OBSTACLE"):
                break
            elif collision is not None:
                if self.player.hit_cooldown == 0:
                    self.trigger_player_hit()
                break
            self.player.x = new_px
            self.player.y = new_py
            
        self.player.dash_cooldown = 60
        sfx.play(sfx.move)

    def handle_player_firing(self, fire_dir):
        if self.laser is not None:
            return
        px, py = self.player.x, self.player.y - 14.0
        self.player.facing = fire_dir
        self.laser = Laser(px, py, fire_dir)
        if self.upgrade_multishot:
            offset = 14
            if fire_dir in ('w', 's'):
                self.extra_lasers.append(Laser(px - offset, py, fire_dir))
                self.extra_lasers.append(Laser(px + offset, py, fire_dir))
            else:
                self.extra_lasers.append(Laser(px, py - offset, fire_dir))
                self.extra_lasers.append(Laser(px, py + offset, fire_dir))
        sfx.play(sfx.shoot)

    def update_physics(self):
        if getattr(self, 'hit_stop_timer', 0) > 0:
            self.hit_stop_timer -= 1
            return

        self.particles.update()
        self.player.update()
        for exp in self.explosions:
            exp.update()
        self.explosions = [exp for exp in self.explosions if len(exp.particles) > 0]
        
        current_time = time.time()
        if current_time - self.sec_counter >= 10.0:
            self.score += 1
            self.sec_counter = current_time

        # Process Respawns
        new_pending = []
        for spawn in self.pending_respawns:
            if current_time >= spawn['time']:
                if spawn['type'] == 'robot':
                    for _a in range(200):
                        rx = random.randint(5, self.cols_count - 6)
                        ry = random.randint(5, self.rows_count - 6)
                        # Check at center
                        if not self.check_cell_collision(rx*14.0+7, ry*14.0+7, exclude_player=True):
                            self.robots.append(Robot(rx * 14.0, ry * 14.0))
                            break
                elif spawn['type'] == 'soloman':
                    for _a in range(200):
                        nsx = random.randint(5, self.cols_count - 6)
                        nsy = random.randint(5, self.rows_count - 6)
                        if not self.check_cell_collision(nsx*14.0+7, nsy*14.0+7, exclude_player=True):
                            self.soloman = Soloman(nsx * 14.0, nsy * 14.0)
                            break
                elif spawn['type'] == 'elite':
                    for _a in range(200):
                        rx = random.randint(5, self.cols_count - 8)
                        ry = random.randint(5, self.rows_count - 6)
                        if not self.check_cell_collision(rx*14.0+7, ry*14.0+7, exclude_player=True):
                            self.elite_robots.append(EliteRobot(rx * 14.0, ry * 14.0))
                            break
            else:
                new_pending.append(spawn)
        self.pending_respawns = new_pending

        # Check Level Up
        if self.player.y <= 14.0 and abs(self.player.x - (self.door_col * 14 + 21)) < 28:
            self.level_up()
            return

        # Laser Projectile Update
        if self.laser:
            self.laser.update()
            lx, ly = self.laser.x, self.laser.y
            
            hit_wall = False
            if lx <= 0 or lx >= self.board_width or ly <= 0 or ly >= self.board_height:
                hit_wall = True
            else:
                for ox, oy, ow in self.obstacles:
                    ox_px = ox * 14
                    oy_px = oy * 14
                    ow_px = ow * 14
                    if oy_px - 7 <= ly <= oy_px + 21 and ox_px <= lx <= ox_px + ow_px:
                        hit_wall = True
                        break
            
            if hit_wall:
                self.laser = None
            else:
                laser_consumed = False

                # --- Check regular robots ---
                robot_hit = None
                for robot in self.robots:
                    if abs(robot.x - lx) < 20 and abs(robot.y - ly) < 20:
                        robot_hit = robot
                        break
                if robot_hit:
                    self.score += 2
                    self.explosions.append(Explosion(self.board_x + robot_hit.vis_x + 7, self.board_y + robot_hit.vis_y + 7, COLOR_GOLD_BRIGHT))
                    self.scorch_marks.append((robot_hit.vis_x + 7, robot_hit.vis_y + 7, random.randint(8, 12)))
                    self.robots.remove(robot_hit)
                    self.hit_stop_timer = 2
                    self.pending_respawns.append({'type': 'robot', 'time': current_time + random.uniform(4.0, 5.0)})
                    self.laser = None
                    self.shake.trigger(10, 5)
                    sfx.play(sfx.hit_enemy)
                    laser_consumed = True

                # --- Check Solomon ---
                if not laser_consumed and self.soloman:
                    if abs(self.soloman.x - lx) < 30 and abs(self.soloman.y - ly) < 30:
                        self.score += 5
                        self.explosions.append(Explosion(self.board_x + self.soloman.vis_x + 7, self.board_y + self.soloman.vis_y + 7, COLOR_PORTAL))
                        self.scorch_marks.append((self.soloman.vis_x + 7, self.soloman.vis_y + 7, random.randint(18, 25)))
                        self.soloman_lives -= 1
                        self.hit_stop_timer = 6
                        self.soloman = None
                        if self.soloman_lives > 0:
                            self.pending_respawns.append({'type': 'soloman', 'time': current_time + random.uniform(4.0, 5.0)})
                        self.laser = None
                        self.shake.trigger(15, 8)
                        sfx.play(sfx.hit_boss)
                        laser_consumed = True

                # --- Check elite robots (ALWAYS, not only when Solomon is absent) ---
                if not laser_consumed:
                    elite_hit = None
                    for er in self.elite_robots:
                        if abs(er.x - lx) < 25 and abs(er.y - ly) < 25:
                            elite_hit = er
                            break
                    if elite_hit:
                        self.score += 4
                        self.explosions.append(Explosion(self.board_x + int(elite_hit.vis_x) + 7, self.board_y + int(elite_hit.vis_y) + 7, COLOR_GOLD))
                        self.scorch_marks.append((elite_hit.vis_x + 7, elite_hit.vis_y + 7, random.randint(14, 18)))
                        self.elite_robots.remove(elite_hit)
                        self.hit_stop_timer = 4
                        self.pending_respawns.append({'type': 'elite', 'time': current_time + random.uniform(4.0, 5.0)})
                        self.laser = None
                        self.shake.trigger(12, 6)
                        sfx.play(sfx.hit_enemy)


        # Enemy Lasers Update
        new_elasers = []
        for el in self.enemy_lasers:
            el.update()
            hit_wall = False
            lx, ly = el.x, el.y
            if lx <= 0 or lx >= self.board_width or ly <= 0 or ly >= self.board_height:
                hit_wall = True
            else:
                for ox, oy, ow in self.obstacles:
                    if oy*14 - 7 <= ly <= oy*14 + 21 and ox*14 <= lx <= ox*14 + ow*14:
                        hit_wall = True
                        break
            if not hit_wall:
                if abs(self.player.x - lx) < 20 and abs(self.player.y - ly) < 20:
                    if self.player.hit_cooldown == 0:
                        if getattr(el, 'is_little', False):
                            self.little_laser_hits += 1
                            if self.little_laser_hits >= 3:
                                self.trigger_player_hit()
                                self.little_laser_hits = 0
                        else:
                            self.trigger_player_hit()
                    continue
                new_elasers.append(el)
        self.enemy_lasers = new_elasers

        # Extra Lasers (multishot side bolts) - they only hit walls, not used for collision vs enemies
        new_extra = []
        for el in getattr(self, 'extra_lasers', []):
            el.update()
            if not (el.x <= 0 or el.x >= self.board_width or el.y <= 0 or el.y >= self.board_height):
                new_extra.append(el)
        self.extra_lasers = new_extra

        # Enemy Real-Time Movement
        if self.soloman:
            self.soloman.phase = 2 if self.soloman_lives <= 1 else 1
            boss_speed = (0.60 + (self.level * 0.02)) * (1.5 if self.soloman.phase == 2 else 1.0)
            diff_x = self.player.x - self.soloman.x
            diff_y = self.player.y - self.soloman.y
            dist = math.hypot(diff_x, diff_y)
            if 0 < dist < 400:
                nx = diff_x / dist
                ny = diff_y / dist
                new_sx = self.soloman.x + nx * boss_speed
                new_sy = self.soloman.y + ny * boss_speed
                # Check at Solomon's center (+7)
                cx, cy = new_sx + 7, new_sy + 7
                if not self.check_cell_collision(cx, cy, exclude_player=True):
                    self.soloman.x = new_sx
                    self.soloman.y = new_sy
                elif not self.check_cell_collision(self.soloman.x + 7, cy, exclude_player=True):
                    self.soloman.y = new_sy
                elif not self.check_cell_collision(cx, self.soloman.y + 7, exclude_player=True):
                    self.soloman.x = new_sx
                    
                if self.soloman.fire_cooldown > 0:
                    self.soloman.fire_cooldown -= 1
                else:
                    if self.soloman.phase == 2:
                        for dk in ['w', 'a', 's', 'd', 'nw', 'ne', 'sw', 'se']:
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x, self.soloman.y, dk))
                        self.soloman.fire_cooldown = random.randint(30, 60)
                        sfx.play(sfx.shoot)
                    else:
                        if abs(diff_x) < 20:
                            dir_key = 's' if diff_y > 0 else 'w'
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x, self.soloman.y, dir_key))
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x - 15, self.soloman.y, dir_key))
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x + 15, self.soloman.y, dir_key))
                            self.soloman.fire_cooldown = random.randint(40, 90)
                            sfx.play(sfx.shoot)
                        elif abs(diff_y) < 20:
                            dir_key = 'd' if diff_x > 0 else 'a'
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x, self.soloman.y, dir_key))
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x, self.soloman.y - 15, dir_key))
                            self.enemy_lasers.append(EnemyLaser(self.soloman.x, self.soloman.y + 15, dir_key))
                            self.soloman.fire_cooldown = random.randint(40, 90)
                            sfx.play(sfx.shoot)
                    
            if abs(self.soloman.x - self.player.x) < 20 and abs(self.soloman.y - self.player.y) < 20:
                if self.player.hit_cooldown == 0:
                    self.trigger_player_hit()
            self.soloman.update()

        robot_speed = 0.65 + (self.level * 0.02)
        for robot in self.robots:
            diff_x = self.player.x - robot.x
            diff_y = self.player.y - robot.y
            dist = math.hypot(diff_x, diff_y)
            if 0 < dist < 250:
                nx = diff_x / dist
                ny = diff_y / dist
                new_rx = robot.x + nx * robot_speed
                new_ry = robot.y + ny * robot_speed
                # Check collision at the robot's CENTER (+7 offset) so it
                # cannot overlap the visual sprite with any brick
                cx, cy = new_rx + 7, new_ry + 7
                if not self.check_cell_collision(cx, cy, exclude_player=True):
                    robot.x = new_rx
                    robot.y = new_ry
                elif not self.check_cell_collision(robot.x + 7, cy, exclude_player=True):
                    robot.y = new_ry
                elif not self.check_cell_collision(cx, robot.y + 7, exclude_player=True):
                    robot.x = new_rx
                    
            if hasattr(robot, 'fire_cooldown'):
                if robot.fire_cooldown > 0:
                    robot.fire_cooldown -= 1
                else:
                    if abs(diff_x) < 20:
                        self.enemy_lasers.append(EnemyLaser(robot.x, robot.y, 's' if diff_y > 0 else 'w', True))
                        robot.fire_cooldown = random.randint(30, 60)
                        sfx.play(sfx.shoot)
                    elif abs(diff_y) < 20:
                        self.enemy_lasers.append(EnemyLaser(robot.x, robot.y, 'd' if diff_x > 0 else 'a', True))
                        robot.fire_cooldown = random.randint(30, 60)
                        sfx.play(sfx.shoot)
                    
            if abs(robot.x - self.player.x) < 15 and abs(robot.y - self.player.y) < 15:
                if self.player.hit_cooldown == 0:
                    self.trigger_player_hit()
            robot.update()

        # Elite Robot movement (slower but bigger hitbox)
        elite_speed = 0.55 + (self.level * 0.01)
        for er in self.elite_robots:
            diff_x = self.player.x - er.x
            diff_y = self.player.y - er.y
            dist = math.hypot(diff_x, diff_y)
            if 0 < dist < 300:
                nx = diff_x / dist
                ny = diff_y / dist
                new_erx = er.x + nx * elite_speed
                new_ery = er.y + ny * elite_speed
                # Elite is drawn at +10 center offset
                cx, cy = new_erx + 10, new_ery + 10
                if not self.check_cell_collision(cx, cy, exclude_player=True):
                    er.x = new_erx
                    er.y = new_ery
                elif not self.check_cell_collision(er.x + 10, cy, exclude_player=True):
                    er.y = new_ery
                elif not self.check_cell_collision(cx, er.y + 10, exclude_player=True):
                    er.x = new_erx

                if er.fire_cooldown > 0:
                    er.fire_cooldown -= 1
                else:
                    if abs(diff_x) < 20:
                        self.enemy_lasers.append(EnemyLaser(er.x, er.y, 's' if diff_y > 0 else 'w'))
                        er.fire_cooldown = random.randint(60, 120)
                        sfx.play(sfx.shoot)
                    elif abs(diff_y) < 20:
                        self.enemy_lasers.append(EnemyLaser(er.x, er.y, 'd' if diff_x > 0 else 'a'))
                        er.fire_cooldown = random.randint(60, 120)
                        sfx.play(sfx.shoot)

            if abs(er.x - self.player.x) < 20 and abs(er.y - self.player.y) < 20:
                if self.player.hit_cooldown == 0:
                    self.trigger_player_hit()
            er.update()

    def load_highscores(self):
        self.highscores = []
        if os.path.exists("highscore.txt"):
            try:
                with open("highscore.txt", "r") as f:
                    lines = f.readlines()
                    if len(lines) >= 2:
                        for line in lines[2:]:
                            parts = line.strip().split()
                            if len(parts) >= 2:
                                name = parts[0]
                                try:
                                    score = int(parts[1])
                                    self.highscores.append((name, score))
                                except:
                                    pass
            except Exception as e:
                pass
        
        while len(self.highscores) < 5:
            self.highscores.append(("Ares", 10))
        self.highscores.sort(key=lambda x: x[1], reverse=True)

    def save_highscores(self):
        if not self.player_name:
            return
            
        name = self.player_name.replace(" ", "")
        
        found = False
        for i, (n, s) in enumerate(self.highscores):
            if n == name:
                found = True
                if self.score > s:
                    self.highscores[i] = (name, self.score)
                break
                
        if not found:
            self.highscores.append((name, self.score))
            
        self.highscores.sort(key=lambda x: x[1], reverse=True)
        self.highscores = self.highscores[:10]
        
        try:
            with open("highscore.txt", "w") as f:
                f.write(f"{'Player':<20}{'Score'}\n")
                f.write("-----------------------------------\n")
                for n, s in self.highscores:
                    f.write(f"{n:<20}{s:<15}\n")
        except Exception as e:
            pass

    def draw_game_screen(self, surface):
        current_time = time.time()
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)

        shake_x, shake_y = self.shake.get_offset()
        offset_x = self.board_x + shake_x
        offset_y = self.board_y + shake_y

        # --- ARENA ---
        arena_rect = pygame.Rect(offset_x, offset_y, self.board_width, self.board_height)
        pygame.draw.rect(surface, (28, 32, 30), arena_rect)

        # Scorch marks
        for sm_x, sm_y, sm_r in getattr(self, 'scorch_marks', []):
            pygame.draw.circle(surface, (15, 18, 16), (int(offset_x + sm_x), int(offset_y + sm_y)), sm_r)

        for i in range(1, self.cols_count):
            pygame.draw.line(surface, (38, 44, 40),
                             (offset_x + i * 14, offset_y),
                             (offset_x + i * 14, offset_y + self.board_height), 1)
        for j in range(1, self.rows_count):
            pygame.draw.line(surface, (38, 44, 40),
                             (offset_x, offset_y + j * 14),
                             (offset_x + self.board_width, offset_y + j * 14), 1)

        pygame.draw.rect(surface, COLOR_BRONZE, arena_rect, 4)
        pygame.draw.rect(surface, COLOR_GOLD, arena_rect.inflate(4, 4), 1)

        # --- PORTAL DOOR ---
        door_x = offset_x + self.door_col * 14 + 21
        door_y = offset_y + 32
        anim_frame = int(time.time() * 10)
        pygame.draw.circle(surface, COLOR_PORTAL, (int(door_x), int(door_y)), 30, 3)
        for r in range(10, 25, 4):
            rot_offset = (anim_frame * 0.15) * (r // 5)
            pts = []
            for i in range(5):
                angle = rot_offset + i * (math.pi * 2 / 5)
                pts.append((door_x + int(math.cos(angle) * r),
                             door_y + int(math.sin(angle) * (r * 0.6))))
            pygame.draw.polygon(surface, COLOR_GOLD_BRIGHT, pts, 1)

        # --- OBSTACLES (BRICKS) ---
        for ox, oy, ow in self.obstacles:
            wall_x = offset_x + ox * 14
            wall_y = offset_y + oy * 14
            wall_w = ow * 14
            wall_h = 28

            shadow_surf = pygame.Surface((wall_w, wall_h), pygame.SRCALPHA)
            shadow_surf.fill((0, 0, 0, 80))
            surface.blit(shadow_surf, (wall_x + 4, wall_y + 4))

            base_rect = pygame.Rect(wall_x, wall_y, wall_w, wall_h)
            pygame.draw.rect(surface, (38, 52, 46), base_rect)
            pygame.draw.line(surface, (25, 35, 30),
                             (wall_x, wall_y + 14), (wall_x + wall_w, wall_y + 14), 2)

            brick_colors = [(50, 68, 60), (42, 58, 50)]
            for bi in range(ow):
                bx = wall_x + bi * 14
                pygame.draw.rect(surface, brick_colors[bi % 2],
                                 pygame.Rect(bx + 1, wall_y + 1, 12, 12))
                pygame.draw.rect(surface, brick_colors[(bi + 1) % 2],
                                 pygame.Rect(bx + 1, wall_y + 15, 12, 12))

            pygame.draw.line(surface, COLOR_GOLD,
                             (wall_x, wall_y), (wall_x + wall_w, wall_y), 2)
            pygame.draw.line(surface, COLOR_LASER,
                             (wall_x, wall_y + wall_h - 1),
                             (wall_x + wall_w, wall_y + wall_h - 1), 1)
            pygame.draw.line(surface, COLOR_GOLD,
                             (wall_x, wall_y), (wall_x, wall_y + wall_h), 2)
            pygame.draw.line(surface, COLOR_GOLD,
                             (wall_x + wall_w - 1, wall_y),
                             (wall_x + wall_w - 1, wall_y + wall_h), 2)
            pygame.draw.circle(surface, COLOR_GOLD_BRIGHT, (wall_x + 4, wall_y + 4), 2)
            pygame.draw.circle(surface, COLOR_GOLD_BRIGHT, (wall_x + wall_w - 4, wall_y + 4), 2)
            pygame.draw.circle(surface, COLOR_GOLD_BRIGHT, (wall_x + 4, wall_y + wall_h - 4), 2)
            pygame.draw.circle(surface, COLOR_GOLD_BRIGHT,
                               (wall_x + wall_w - 4, wall_y + wall_h - 4), 2)

        # --- ENTITIES ---
        if self.player:
            self.player.draw(surface, offset_x, offset_y)
        for robot in self.robots:
            robot.draw(surface, offset_x, offset_y)
        for er in self.elite_robots:
            er.draw(surface, offset_x, offset_y)
        if self.soloman:
            self.soloman.draw(surface, offset_x, offset_y)
        if self.laser:
            self.laser.draw(surface, offset_x, offset_y)
        for el in getattr(self, 'extra_lasers', []):
            el.draw(surface, offset_x, offset_y)
        for el in self.enemy_lasers:
            el.draw(surface, offset_x, offset_y)
        for exp in self.explosions:
            exp.draw(surface)

        # ================================================================== #
        #  BOTTOM HUD  (sits below the arena)                                #
        # ================================================================== #
        hud_top = offset_y + self.board_height + 6
        hud_h   = WINDOW_HEIGHT - hud_top - 4
        hud_rect = pygame.Rect(self.board_x, hud_top, self.board_width, hud_h)
        pygame.draw.rect(surface, (22, 28, 25), hud_rect)
        pygame.draw.rect(surface, COLOR_BRONZE, hud_rect, 2)

        # ---------- SPY name ----------
        spy_lbl = FONT_BODY_BOLD.render("SPY:", True, COLOR_TEXT_MUTED)
        spy_val = FONT_UI.render(self.player_name[:10], True, COLOR_TEXT_LIGHT)
        surface.blit(spy_lbl, (self.board_x + 10, hud_top + 6))
        surface.blit(spy_val, (self.board_x + 10, hud_top + 22))

        # ---------- LEVEL ----------
        sep1 = self.board_x + 140
        lv_lbl = FONT_BODY_BOLD.render("LEVEL:", True, COLOR_TEXT_MUTED)
        lv_val  = FONT_UI.render(f"{self.level} / 5", True, COLOR_GOLD)
        surface.blit(lv_lbl, (sep1, hud_top + 6))
        surface.blit(lv_val, (sep1, hud_top + 22))

        # ---------- SCORE ----------
        sep2 = self.board_x + 280
        sc_lbl = FONT_BODY_BOLD.render("SCORE:", True, COLOR_TEXT_MUTED)
        sc_val  = FONT_UI.render(str(self.score), True, COLOR_TEXT_LIGHT)
        surface.blit(sc_lbl, (sep2, hud_top + 6))
        surface.blit(sc_val, (sep2, hud_top + 22))

        # ---------- LIVES (icons) ----------
        sep3 = self.board_x + 420
        lv_lbl2 = FONT_BODY_BOLD.render("LIVES:", True, COLOR_TEXT_MUTED)
        surface.blit(lv_lbl2, (sep3, hud_top + 6))
        for idx in range(3):
            lx = sep3 + idx * 36
            ly = hud_top + 22
            if idx < self.lives:
                pygame.draw.polygon(surface, COLOR_GOLD,
                    [(lx+13, ly), (lx+26, ly+7), (lx+19, ly+22),
                     (lx+7, ly+22), (lx, ly+7)])
                pygame.draw.polygon(surface, COLOR_CRIMSON,
                    [(lx+13, ly+4), (lx+22, ly+9), (lx+17, ly+18),
                     (lx+9, ly+18), (lx+4, ly+9)])
            else:
                pygame.draw.polygon(surface, (45, 55, 50),
                    [(lx+13, ly), (lx+26, ly+7), (lx+19, ly+22),
                     (lx+7, ly+22), (lx, ly+7)], 2)

        # ---------- TIMER bar ----------
        sep4 = self.board_x + 560
        tm_lbl = FONT_BODY_BOLD.render("TIME:", True, COLOR_TEXT_MUTED)
        surface.blit(tm_lbl, (sep4, hud_top + 6))
        elapsed = current_time - self.sec_counter
        pct = min(1.0, max(0.0, elapsed / 10.0))
        bar_rect = pygame.Rect(sep4, hud_top + 24, 140, 12)
        pygame.draw.rect(surface, (35, 45, 40), bar_rect, border_radius=3)
        pygame.draw.rect(surface, COLOR_GOLD, bar_rect, 1, border_radius=3)
        fw = int(136 * pct)
        if fw > 0:
            pygame.draw.rect(surface, COLOR_GOLD_BRIGHT,
                             pygame.Rect(sep4 + 2, hud_top + 26, fw, 8), border_radius=2)

        # ---------- DASH indicator ----------
        sep5 = self.board_x + 720
        dash_lbl = FONT_BODY_BOLD.render("DASH:", True, COLOR_TEXT_MUTED)
        surface.blit(dash_lbl, (sep5, hud_top + 6))
        dc = getattr(self.player, 'dash_cooldown', 0) if self.player else 0
        dash_ready = dc == 0
        dash_txt = FONT_UI.render("OK" if dash_ready else "...", True,
                                  COLOR_PORTAL if dash_ready else COLOR_TEXT_MUTED)
        surface.blit(dash_txt, (sep5, hud_top + 22))

    def draw_upgrade_shop(self, surface):
        """Full-screen upgrade shop shown between levels."""
        surface.fill((10, 14, 12))
        self.particles.draw(surface)

        cx = WINDOW_WIDTH // 2

        # Title
        title = FONT_TITLE.render("UPGRADE TERMINAL", True, COLOR_GOLD_BRIGHT)
        surface.blit(title, title.get_rect(center=(cx, 80)))
        sub = FONT_SUBTITLE.render(f"SECTOR 0{self.level - 1} SECURED | INITIATING SECTOR 0{self.level}", True, COLOR_PORTAL)
        surface.blit(sub, sub.get_rect(center=(cx, 124)))
        pygame.draw.line(surface, COLOR_GOLD, (cx - 320, 148), (cx + 320, 148), 2)

        score_txt = FONT_UI.render(f"AVAILABLE CREDITS: {self.score}", True, COLOR_GOLD)
        surface.blit(score_txt, score_txt.get_rect(center=(cx, 170)))

        # Define upgrades: (label, detail, cost, attr, max_val)
        UPGRADES = [
            ("[1]  MULTI-SHOT MODULE",    "Equip multi-directional laser spread", 8,  "multishot", 1),
            ("[2]  EXOSUIT THRUSTERS",    "Increase movement velocity",           6,  "speed",     3),
            ("[3]  RESERVE SHIELD CORE",  "Add +1 auxiliary shield core",         10, "health",    3),
        ]

        card_w, card_h = 520, 110
        card_x = cx - card_w // 2
        card_ys = [210, 340, 470]

        if not hasattr(self, '_shop_btn_rects'):
            self._shop_btn_rects = []
        self._shop_btn_rects = []

        for i, (label, detail, cost, attr, max_val) in enumerate(UPGRADES):
            cy_card = card_ys[i]
            rect = pygame.Rect(card_x, cy_card, card_w, card_h)
            self._shop_btn_rects.append(rect)

            # Check ownership / maxed
            if attr == "multishot":
                owned = self.upgrade_multishot
                level_val = 1 if owned else 0
            elif attr == "speed":
                owned = self.upgrade_speed >= max_val
                level_val = self.upgrade_speed
            else:  # health
                owned = self.upgrade_health >= max_val
                level_val = self.upgrade_health

            affordable = self.score >= cost and not (attr == "multishot" and owned)
            maxed = (attr == "multishot" and owned) or level_val >= max_val

            border_col = COLOR_GOLD if (affordable and not maxed) else (60, 70, 65)
            bg_col     = (20, 30, 25) if (affordable and not maxed) else (15, 20, 18)

            # Hover highlight
            mouse = pygame.mouse.get_pos()
            if rect.collidepoint(mouse) and affordable and not maxed:
                bg_col = (30, 45, 38)

            pygame.draw.rect(surface, bg_col, rect, border_radius=10)
            pygame.draw.rect(surface, border_col, rect, 2, border_radius=10)

            lbl_surf = FONT_UI.render(label, True, COLOR_GOLD_BRIGHT if (affordable and not maxed) else COLOR_TEXT_MUTED)
            surface.blit(lbl_surf, (card_x + 20, cy_card + 14))

            det_surf = FONT_BODY.render(detail, True, COLOR_TEXT_LIGHT)
            surface.blit(det_surf, (card_x + 20, cy_card + 38))

            cost_surf = FONT_BODY_BOLD.render(f"Cost: {cost} CREDITS", True, COLOR_PORTAL)
            surface.blit(cost_surf, (card_x + 20, cy_card + 60))

            if maxed:
                st = FONT_UI.render("MAX UPGRADE", True, COLOR_GOLD)
            elif attr == "multishot" and owned:
                st = FONT_UI.render("EQUIPPED", True, COLOR_PORTAL)
            elif not affordable:
                st = FONT_UI.render("LOCKED", True, COLOR_CRIMSON)
            else:
                st = FONT_UI.render(f"LEVEL {level_val}/{max_val}" if max_val > 1 else "AVAILABLE", True, COLOR_LASER)
            surface.blit(st, (card_x + card_w - 140, cy_card + 36))

        # Skip button
        skip_rect = pygame.Rect(cx - 100, 610, 200, 44)
        if not hasattr(self, '_shop_skip_rect'):
            self._shop_skip_rect = skip_rect
        self._shop_skip_rect = skip_rect
        sk_col = COLOR_GOLD if skip_rect.collidepoint(pygame.mouse.get_pos()) else COLOR_TEXT_MUTED
        pygame.draw.rect(surface, (20, 28, 24), skip_rect, border_radius=8)
        pygame.draw.rect(surface, sk_col, skip_rect, 2, border_radius=8)
        sk_txt = FONT_MENU.render("DEPLOY", True, sk_col)
        surface.blit(sk_txt, sk_txt.get_rect(center=skip_rect.center))

    def _apply_shop_upgrade(self, idx):
        """Apply upgrade at shop slot idx, deduct score, refresh level."""
        UPGRADES = [
            ("multishot", 8,  1),
            ("speed",     6,  3),
            ("health",    10, 3),
        ]
        attr, cost, max_val = UPGRADES[idx]
        if self.score < cost:
            return
        if attr == "multishot":
            if self.upgrade_multishot:
                return
            self.upgrade_multishot = True
            self.score -= cost
        elif attr == "speed":
            if self.upgrade_speed >= max_val:
                return
            self.upgrade_speed += 1
            self.score -= cost
        elif attr == "health":
            if self.upgrade_health >= max_val:
                return
            self.upgrade_health += 1
            self.lives = min(self.lives + 1, 6)
            self.score -= cost

    def _leave_shop(self):
        """Leave shop, start next level."""
        self.lives = max(self.lives, 3)   # restore to at least 3
        self.scorch_marks = []
        self.state = "LEVEL_UP"
        self.generate_level()
        self.last_robot_move = time.time()
        self.last_soloman_move = time.time()

    def draw_menu_screen(self, surface):
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)
        
        # Title - MISSION IMPOSSIBLE
        title_surf = FONT_TITLE.render("MISSION IMPOSSIBLE", True, COLOR_GOLD_BRIGHT)
        title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 132))
        shadow_surf1 = FONT_TITLE.render("MISSION IMPOSSIBLE", True, (20, 30, 25))
        surface.blit(shadow_surf1, (title_rect.x + 2, title_rect.y + 2))
        shadow_surf2 = FONT_TITLE.render("MISSION IMPOSSIBLE", True, COLOR_LASER)
        surface.blit(shadow_surf2, (title_rect.x + 1, title_rect.y + 1))
        surface.blit(title_surf, title_rect)
        
        # Divider
        pygame.draw.line(surface, COLOR_GOLD, (210, 162), (690, 162), 1)
        
        subtitle_surf = FONT_SUBTITLE.render("CHRONICLES OF ESCAPE", True, COLOR_TEXT_MUTED)
        subtitle_rect = subtitle_surf.get_rect(center=(WINDOW_WIDTH // 2, 182))
        surface.blit(subtitle_surf, subtitle_rect)

        # Warrior on right side
        draw_warrior_silhouette(surface, 615, 310)
        
        # Menu items on the left - vertically centered
        menu_items = ["  START MISSION", "  LEADERBOARD", "  MISSION BRIEF", "  ABORT"]
        mouse_pos = pygame.mouse.get_pos()
        
        for idx, item in enumerate(menu_items):
            btn_rect = self.menu_btn_rects[idx]
            is_hover = btn_rect.collidepoint(mouse_pos)
            draw_menu_button(surface, btn_rect, item, is_hover)
        
        # Version watermark removed

    def draw_name_entry(self, surface):
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)
        
        frame_rect = pygame.Rect((WINDOW_WIDTH - 600) // 2, 200, 600, 380)
        draw_metallic_frame(surface, frame_rect, border_width=4, fill_color=COLOR_BG_LIGHT)
        
        title_surf = FONT_SUBTITLE.render("IDENTIFY YOUR MISSION SPY", True, COLOR_GOLD_BRIGHT)
        surface.blit(title_surf, title_surf.get_rect(center=(WINDOW_WIDTH // 2, 250)))
        
        subtitle_surf = FONT_BODY.render("Input Player Name:", True, COLOR_TEXT_MUTED)
        surface.blit(subtitle_surf, subtitle_surf.get_rect(center=(WINDOW_WIDTH // 2, 290)))
        
        input_w = 400
        input_rect = pygame.Rect((WINDOW_WIDTH - input_w) // 2, 320, input_w, 50)
        pygame.draw.rect(surface, (25, 35, 30), input_rect)
        pygame.draw.rect(surface, COLOR_GOLD, input_rect, 2)
        
        name_surf = FONT_MENU.render(self.player_name, True, COLOR_TEXT_LIGHT)
        name_rect = name_surf.get_rect(center=(WINDOW_WIDTH // 2, 345))
        surface.blit(name_surf, name_rect)
        
        if self.input_active:
            self.input_cursor_timer = (self.input_cursor_timer + 1) % 60
            if self.input_cursor_timer < 30:
                cx = name_rect.right + 4 if self.player_name else WINDOW_WIDTH // 2
                pygame.draw.line(surface, COLOR_GOLD_BRIGHT, (cx, 330), (cx, 360), 3)

        help_surf = FONT_BODY_BOLD.render("PRESS ENTER TO COMMENCE MISSION", True, COLOR_GOLD)
        surface.blit(help_surf, help_surf.get_rect(center=(WINDOW_WIDTH // 2, 420)))
        
        back_surf = FONT_BODY.render("Press ESC to return to Main Menu", True, COLOR_TEXT_MUTED)
        surface.blit(back_surf, back_surf.get_rect(center=(WINDOW_WIDTH // 2, 480)))

    def draw_rules_screen(self, surface):
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)
        
        cx = WINDOW_WIDTH // 2
        fw = 700
        frame_rect = pygame.Rect(cx - fw // 2, 80, fw, 640)
        draw_metallic_frame(surface, frame_rect, border_width=4, fill_color=COLOR_BG_LIGHT)
        
        title_surf = FONT_SUBTITLE.render("SPY MISSION PROTOCOL (RULES)", True, COLOR_GOLD_BRIGHT)
        surface.blit(title_surf, title_surf.get_rect(center=(cx, 122)))
        
        rules = [
            "1. ETHAN HUNT (TERRA HERO) OPERATES GRID CHANNELS UNDER COVERT STATUS.",
            "   - Navigate using KEYBOARD ARROWS in four directions.",
            "   - Bumping into walls or obstacles blocks you; hitting an enemy causes damage (-1 Life).",
            "   - Reaching the golden portal at the top exits current sector (Level Up!).",
            "",
            "2. WEAPON CAPABILITIES (GOLDEN LASERS):",
            "   - Fire energy blasts using W (Up), A (Left), S (Down), D (Right) keys.",
            "   - Only one laser projectile can exist on screen simultaneously.",
            "   - Lasers disintegrate Robot Guardians (+2 pts) and repel Warlord Solomon (+5 pts).",
            "",
            "3. THREAT EVALUATION:",
            "   - Robot Guardians count increases with each sector level.",
            "   - Enemies now track the player in REAL TIME, moving smoothly from all directions.",
            "   - Solomon Lane (Boss) aggressively tracks player and speeds up per sector.",
            "",
            "4. STAT RETENTION:",
            "   - Max lives: 3. Health resets each level.",
            "   - Surviving every 10 seconds awards +1 score point."
        ]
        
        text_x = cx - fw // 2 + 40
        curr_y = 175
        for line in rules:
            color = COLOR_TEXT_LIGHT if "1." in line or "2." in line or "3." in line or "4." in line else COLOR_TEXT_MUTED
            font = FONT_BODY_BOLD if "1." in line or "2." in line or "3." in line or "4." in line else FONT_BODY
            txt_surf = font.render(line, True, color)
            surface.blit(txt_surf, (text_x, curr_y))
            curr_y += 24
            
        btn_w, btn_h = 240, 45
        btn_rect = pygame.Rect((WINDOW_WIDTH - btn_w) // 2, 630, btn_w, btn_h)
        mouse_pos = pygame.mouse.get_pos()
        is_hover = btn_rect.collidepoint(mouse_pos)
        draw_menu_button(surface, btn_rect, "RETURN TO MENU", is_hover)

    def draw_leaderboard(self, surface):
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)
        
        cx = WINDOW_WIDTH // 2
        fw = 500
        frame_rect = pygame.Rect(cx - fw // 2, 100, fw, 600)
        draw_metallic_frame(surface, frame_rect, border_width=4, fill_color=COLOR_BG_LIGHT)
        
        title_surf = FONT_SUBTITLE.render("SECRET LEADERBOARD RECORD", True, COLOR_GOLD_BRIGHT)
        surface.blit(title_surf, title_surf.get_rect(center=(cx, 135)))
        
        header_surf = FONT_UI.render(f"{'PLAYER NAME':<25}{'SCORE':<10}", True, COLOR_TEXT_MUTED)
        surface.blit(header_surf, header_surf.get_rect(center=(cx, 200)))
        pygame.draw.line(surface, COLOR_GOLD, (cx - 180, 220), (cx + 180, 220), 2)
        
        score_y = 245
        for i, (name, val) in enumerate(self.highscores[:10]):
            color = COLOR_GOLD_BRIGHT if i == 0 else (COLOR_TEXT_LIGHT if i < 3 else COLOR_TEXT_MUTED)
            num_lbl = FONT_MENU.render(f"{i+1}.", True, color)
            name_lbl = FONT_MENU.render(name, True, color)
            val_lbl = FONT_MENU.render(str(val), True, color)
            
            surface.blit(num_lbl, (cx - 170, score_y))
            surface.blit(name_lbl, (cx - 120, score_y))
            surface.blit(val_lbl, (cx + 100, score_y))
            score_y += 35
            
        btn_w, btn_h = 240, 45
        btn_rect = pygame.Rect((WINDOW_WIDTH - btn_w) // 2, 630, btn_w, btn_h)
        mouse_pos = pygame.mouse.get_pos()
        is_hover = btn_rect.collidepoint(mouse_pos)
        draw_menu_button(surface, btn_rect, "RETURN TO MENU", is_hover)

    def draw_you_win_screen(self, surface):
        sfx.play_win()
        surface.fill((10, 20, 15))
        self.particles.draw(surface)

        # Animated golden rays
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        t = time.time()
        for i in range(18):
            angle = t * 0.6 + i * (math.pi * 2 / 18)
            ex = cx + int(math.cos(angle) * 380)
            ey = cy + int(math.sin(angle) * 380)
            ray_surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(ray_surf, (245, 180, 45, 18), (cx, cy), (ex, ey), 6)
            surface.blit(ray_surf, (0, 0))

        frame_rect = pygame.Rect(200, 200, 500, 400)
        draw_metallic_frame(surface, frame_rect, border_width=5, fill_color=COLOR_BG_LIGHT)

        # Pulsing title
        pulse = 1.0 + 0.06 * math.sin(t * 4)
        title_lbl = FONT_TITLE.render("YOU WIN!", True, COLOR_GOLD_BRIGHT)
        scaled = pygame.transform.scale(title_lbl,
            (int(title_lbl.get_width() * pulse), int(title_lbl.get_height() * pulse)))
        surface.blit(scaled, scaled.get_rect(center=(WINDOW_WIDTH // 2, 270)))

        sub_lbl = FONT_SUBTITLE.render("ALL 5 SECTORS CLEARED!", True, COLOR_TEXT_MUTED)
        surface.blit(sub_lbl, sub_lbl.get_rect(center=(WINDOW_WIDTH // 2, 330)))

        score_lbl = FONT_MENU.render(f"FINAL SCORE: {self.score}", True, COLOR_TEXT_LIGHT)
        surface.blit(score_lbl, score_lbl.get_rect(center=(WINDOW_WIDTH // 2, 390)))

        spy_lbl = FONT_MENU.render(f"SPY: {self.player_name}", True, COLOR_TEXT_MUTED)
        surface.blit(spy_lbl, spy_lbl.get_rect(center=(WINDOW_WIDTH // 2, 440)))

        # Centered Return button
        btn_w, btn_h = 240, 45
        btn_rect = pygame.Rect((WINDOW_WIDTH - btn_w) // 2, 510, btn_w, btn_h)
        mouse_pos = pygame.mouse.get_pos()
        draw_menu_button(surface, btn_rect, "RETURN TO MENU", btn_rect.collidepoint(mouse_pos))

    def draw_level_up_screen(self, surface):
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)

        frame_rect = pygame.Rect(100, 250, 700, 300)
        draw_metallic_frame(surface, frame_rect, border_width=4, fill_color=(25, 35, 30))

        title_lbl = FONT_TITLE.render("SECTOR CLEARED", True, COLOR_GOLD_BRIGHT)
        title_rect = title_lbl.get_rect(center=(WINDOW_WIDTH // 2, 330))
        surface.blit(title_lbl, title_rect)

        msg_lbl = FONT_SUBTITLE.render(f"TRANSITING TO SECTOR {self.level}...", True, COLOR_TEXT_LIGHT)
        msg_rect = msg_lbl.get_rect(center=(WINDOW_WIDTH // 2, 410))
        surface.blit(msg_lbl, msg_rect)

        vortex_x = WINDOW_WIDTH // 2
        vortex_y = 480
        for i in range(12):
            angle = time.time() * 4 + i * (math.pi * 2 / 12)
            px = vortex_x + int(math.cos(angle) * 30)
            py = vortex_y + int(math.sin(angle) * 15)
            pygame.draw.circle(surface, COLOR_PORTAL, (px, py), 4)

    def draw_game_over_screen(self, surface):
        surface.fill(COLOR_BG_DARK)
        self.particles.draw(surface)

        frame_rect = pygame.Rect(200, 180, 500, 440)
        draw_metallic_frame(surface, frame_rect, border_width=4, fill_color=COLOR_BG_LIGHT)

        title_lbl = FONT_TITLE.render("MISSION FAILED", True, COLOR_GOLD_BRIGHT)
        title_rect = title_lbl.get_rect(center=(WINDOW_WIDTH // 2, 250))
        shadow_surf = FONT_TITLE.render("MISSION FAILED", True, (0, 0, 0))
        surface.blit(shadow_surf, (title_rect.x + 3, title_rect.y + 3))
        surface.blit(title_lbl, title_rect)

        msg_lbl = FONT_MENU.render("You lost all shield capabilities!", True, COLOR_TEXT_MUTED)
        surface.blit(msg_lbl, msg_lbl.get_rect(center=(WINDOW_WIDTH // 2, 310)))

        is_new_high = len(self.highscores) > 0 and self.score >= self.highscores[0][1]
        if is_new_high:
            score_lbl = FONT_SUBTITLE.render("NEW LEAD RECORD SCORE!", True, COLOR_GOLD_BRIGHT)
            surface.blit(score_lbl, score_lbl.get_rect(center=(WINDOW_WIDTH // 2, 350)))

        spy_txt = FONT_MENU.render(f"SPY NAME: {self.player_name}", True, COLOR_GOLD)
        surface.blit(spy_txt, spy_txt.get_rect(center=(WINDOW_WIDTH // 2, 400)))
        
        score_txt = FONT_MENU.render(f"FINAL SCORE: {self.score}", True, COLOR_GOLD)
        surface.blit(score_txt, score_txt.get_rect(center=(WINDOW_WIDTH // 2, 440)))
        
        level_txt = FONT_MENU.render(f"LAST LEVEL CLEARED: {max(0, self.level - 1)}", True, COLOR_GOLD)
        surface.blit(level_txt, level_txt.get_rect(center=(WINDOW_WIDTH // 2, 480)))

        btn_w, btn_h = 240, 45
        btn_rect = pygame.Rect((WINDOW_WIDTH - btn_w) // 2, 540, btn_w, btn_h)
        mouse_pos = pygame.mouse.get_pos()
        draw_menu_button(surface, btn_rect, "RETURN TO MENU", btn_rect.collidepoint(mouse_pos))

    # --- PROCESS EVENT FLOW ---
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_highscores()
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                if self.state == "UPGRADE_SHOP":
                    for i, rect in enumerate(getattr(self, '_shop_btn_rects', [])):
                        if rect.collidepoint(mouse_pos):
                            self._apply_shop_upgrade(i)
                            break
                    if hasattr(self, '_shop_skip_rect') and self._shop_skip_rect.collidepoint(mouse_pos):
                        self._leave_shop()
                elif self.state == "MENU":
                    # Button 1: Start Game
                    if self.menu_btn_rects[0].collidepoint(mouse_pos):
                        self.state = "NAME_ENTRY"
                    # Button 2: Highscores
                    elif self.menu_btn_rects[1].collidepoint(mouse_pos):
                        self.load_highscores()
                        self.state = "LEADERBOARD"
                    # Button 3: Rules
                    elif self.menu_btn_rects[2].collidepoint(mouse_pos):
                        self.state = "RULES"
                    # Button 4: Abort Game
                    elif self.menu_btn_rects[3].collidepoint(mouse_pos):
                        self.save_highscores()
                        pygame.quit()
                        sys.exit()
                        
                elif self.state == "RULES":
                    if pygame.Rect(330, 630, 240, 45).collidepoint(mouse_pos):
                        self.state = "MENU"
                        
                elif self.state == "LEADERBOARD":
                    if pygame.Rect(330, 630, 240, 45).collidepoint(mouse_pos):
                        self.state = "MENU"
                        
                elif self.state == "GAME_OVER":
                    if pygame.Rect(330, 540, 240, 45).collidepoint(mouse_pos):
                        self.state = "MENU"

                elif self.state == "YOU_WIN":
                    if pygame.Rect(330, 510, 240, 45).collidepoint(mouse_pos):
                        self.state = "MENU"

            elif event.type == pygame.KEYDOWN:
                if self.state == "MENU":
                    if event.key == pygame.K_1:
                        self.state = "NAME_ENTRY"
                    elif event.key == pygame.K_2:
                        self.load_highscores()
                        self.state = "LEADERBOARD"
                    elif event.key == pygame.K_3:
                        self.state = "RULES"
                    elif event.key == pygame.K_4 or event.key == pygame.K_ESCAPE:
                        self.save_highscores()
                        pygame.quit()
                        sys.exit()
                        
                elif self.state == "NAME_ENTRY":
                    if event.key == pygame.K_ESCAPE:
                        self.state = "MENU"
                    elif event.key == pygame.K_RETURN:
                        if len(self.player_name.strip()) > 0:
                            self.start_new_game()
                    elif event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    else:
                        # Character limits (No spaces, limit to 12 chars)
                        if event.unicode != ' ' and len(self.player_name) < 12:
                            # Accept letters, numbers, symbols
                            if event.unicode.isalnum() or event.unicode in "-_":
                                self.player_name += event.unicode
                                
                elif self.state == "PLAYING":
                    # Movement Controls (Arrow keys)
                    if event.key == pygame.K_UP:
                        self.handle_player_movement(0, -1)
                    elif event.key == pygame.K_DOWN:
                        self.handle_player_movement(0, 1)
                    elif event.key == pygame.K_LEFT:
                        self.handle_player_movement(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.handle_player_movement(1, 0)
                    
                    elif event.key == pygame.K_SPACE:
                        self.handle_player_dash()
                        
                    # Firing Controls (W, A, S, D)
                    elif event.key == pygame.K_w:
                        self.handle_player_firing('w')
                    elif event.key == pygame.K_s:
                        self.handle_player_firing('s')
                    elif event.key == pygame.K_a:
                        self.handle_player_firing('a')
                    elif event.key == pygame.K_d:
                        self.handle_player_firing('d')
                        
                    # Quick abort / restart options
                    elif event.key == pygame.K_ESCAPE:
                        self.save_highscores()
                        self.state = "MENU"
                        
                elif self.state in ["RULES", "LEADERBOARD", "GAME_OVER", "YOU_WIN"]:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        self.state = "MENU"
                elif self.state == "UPGRADE_SHOP":
                    if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                        self._leave_shop()
                    elif event.key == pygame.K_1:
                        self._apply_shop_upgrade(0)
                    elif event.key == pygame.K_2:
                        self._apply_shop_upgrade(1)
                    elif event.key == pygame.K_3:
                        self._apply_shop_upgrade(2)

    def run(self):
        while True:
            self.handle_events()
            
            # --- UPDATE STATE PHYSICS ---
            if self.state == "PLAYING":
                self.update_physics()
            elif self.state == "LEVEL_UP":
                # Quick 1.5s visual break
                if time.time() - self.last_robot_move >= 1.5:
                    self.state = "PLAYING"
                    self.sec_counter = time.time()
                    self.last_robot_move = time.time()
                    self.last_soloman_move = time.time()
            elif self.state == "UPGRADE_SHOP":
                self.particles.update()
            else:
                self.particles.update()

            # --- RENDER TO SCREEN ---
            if self.state == "MENU":
                self.draw_menu_screen(screen)
            elif self.state == "NAME_ENTRY":
                self.draw_name_entry(screen)
            elif self.state == "RULES":
                self.draw_rules_screen(screen)
            elif self.state == "LEADERBOARD":
                self.draw_leaderboard(screen)
            elif self.state == "PLAYING":
                self.draw_game_screen(screen)
            elif self.state == "LEVEL_UP":
                self.draw_level_up_screen(screen)
            elif self.state == "GAME_OVER":
                self.draw_game_over_screen(screen)
            elif self.state == "YOU_WIN":
                self.draw_you_win_screen(screen)
            elif self.state == "UPGRADE_SHOP":
                self.draw_upgrade_shop(screen)

            pygame.display.flip()
            clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()
