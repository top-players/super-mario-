"""
===============================================================================
MARIO RUN 2D (PLATFORMER) - Side-Scrolling Runner (Pygame, Delta-Time)
===============================================================================

HOW TO INSTALL PYGAME & RUN THIS GAME:
1. Make sure you have Python 3.8+ installed.
2. Open your terminal / command prompt and install Pygame:
       pip install pygame
3. Run the game with:
       python mario_run_2d_improved.py

CONTROLS:
- ENTER           : Start game
- SPACE / UP      : Jump (hold longer for a higher jump!)
- S / DOWN        : Duck / slide under low beams
- P               : Pause / Resume
- R               : Restart after Game Over or Winning
- ESC             : Quit
===============================================================================
"""

import math
import random
import sys
import pygame

# -----------------------------------------------------------------------------
# 1. GLOBAL CONFIGURATION & DIFFICULTY SETTINGS  # CHANGED
# -----------------------------------------------------------------------------
WIDTH = 960
HEIGHT = 540
FPS = 60
GROUND_Y = 445
PLAYER_HOME_X = 180          # NEW: Target X position player drifts back to

# Physics & Gameplay (delta-time units: pixels/second)
GRAVITY = 1850.0             # CHANGED: Higher jump (~200px) to reach elevated blocks
RELEASE_GRAVITY_MULT = 2.3
JUMP_FORCE = -860.0          # CHANGED
SPRING_FORCE = -1120.0
INVINCIBILITY_TIME = 1.5
SESSION_LIMIT_SECONDS = 300.0  # NEW: 300s play limit before passcode lock
UNLOCK_PASSCODE = "2405"       # NEW: Passcode to unlock after 300s
# REMOVED: SHOT_COOLDOWN, PLAYER_RANGE (shooting removed)

# Min and max sizes (width, height) for random wooden blocks in 2D pixels
BLOCK_SIZE_CONFIG = {
    "min_width": 190,
    "max_width": 400,
    "min_height": 26,
    "max_height": 42,
}

# Stage themes for parallax backgrounds (day, sunset, night, snow, desert, volcano)
THEMES = {
    "day": {
        "sky_top": (85, 170, 255), "sky_bottom": (185, 228, 255), "celestial": (255, 240, 140),
        "is_moon": False, "mountain": (95, 135, 185), "hill": (70, 165, 90),
        "tree": (40, 125, 55), "grass": (65, 185, 75), "dirt": (125, 80, 45), "stone": (105, 95, 85),
    },
    "sunset": {
        "sky_top": (110, 60, 145), "sky_bottom": (255, 155, 95), "celestial": (255, 120, 75),
        "is_moon": False, "mountain": (115, 70, 110), "hill": (140, 95, 65),
        "tree": (85, 55, 45), "grass": (165, 125, 55), "dirt": (110, 65, 40), "stone": (95, 70, 65),
    },
    "desert": {
        "sky_top": (75, 165, 235), "sky_bottom": (245, 225, 165), "celestial": (255, 245, 175),
        "is_moon": False, "mountain": (195, 155, 105), "hill": (215, 180, 115),
        "tree": (75, 145, 75), "grass": (210, 175, 95), "dirt": (165, 120, 65), "stone": (145, 120, 90),
    },
    "snow": {
        "sky_top": (120, 160, 210), "sky_bottom": (225, 240, 255), "celestial": (250, 250, 255),
        "is_moon": False, "mountain": (155, 180, 210), "hill": (210, 230, 245),
        "tree": (55, 110, 95), "grass": (235, 245, 255), "dirt": (110, 125, 145), "stone": (150, 165, 180),
    },
    "night": {
        "sky_top": (15, 22, 55), "sky_bottom": (45, 65, 125), "celestial": (235, 240, 255),
        "is_moon": True, "mountain": (30, 40, 80), "hill": (35, 75, 75),
        "tree": (25, 55, 55), "grass": (45, 115, 85), "dirt": (65, 55, 60), "stone": (85, 85, 100),
    },
    "volcano": {
        "sky_top": (45, 15, 25), "sky_bottom": (165, 55, 35), "celestial": (255, 110, 40),
        "is_moon": False, "mountain": (65, 30, 35), "hill": (85, 40, 35),
        "tree": (50, 30, 30), "grass": (115, 45, 35), "dirt": (55, 35, 35), "stone": (95, 55, 45),
    },
}

# Extended per-stage difficulty settings (Stages 1 to 10, 120s each)  # CHANGED
# REMOVED: enemy_speed, tough_hp, enemy_shoot_chance, enemies
STAGE_SETTINGS = {
    1:  {"duration": 120, "run_speed": 270.0, "gap_min": 55,  "gap_max": 85,  "pit_min": 0,   "pit_max": 0,   "platform_scale": 1.15, "moving_chance": 0.00, "crumble_chance": 0.00, "spring_chance": 0.05, "patterns": ["staircase_up", "staircase_down", "high_low_split"], "theme": "day"},
    2:  {"duration": 120, "run_speed": 295.0, "gap_min": 65,  "gap_max": 100, "pit_min": 80,  "pit_max": 110, "platform_scale": 1.05, "moving_chance": 0.05, "crumble_chance": 0.00, "spring_chance": 0.08, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "coin_arc"], "theme": "sunset"},
    3:  {"duration": 120, "run_speed": 320.0, "gap_min": 75,  "gap_max": 115, "pit_min": 95,  "pit_max": 130, "platform_scale": 1.00, "moving_chance": 0.12, "crumble_chance": 0.10, "spring_chance": 0.10, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "two_level_route", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "desert"},
    4:  {"duration": 120, "run_speed": 345.0, "gap_min": 85,  "gap_max": 125, "pit_min": 105, "pit_max": 145, "platform_scale": 0.95, "moving_chance": 0.18, "crumble_chance": 0.16, "spring_chance": 0.12, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "snow"},
    5:  {"duration": 120, "run_speed": 370.0, "gap_min": 90,  "gap_max": 135, "pit_min": 115, "pit_max": 160, "platform_scale": 0.90, "moving_chance": 0.22, "crumble_chance": 0.22, "spring_chance": 0.14, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "night"},
    6:  {"duration": 120, "run_speed": 395.0, "gap_min": 95,  "gap_max": 145, "pit_min": 120, "pit_max": 170, "platform_scale": 0.86, "moving_chance": 0.26, "crumble_chance": 0.26, "spring_chance": 0.15, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "day"},
    7:  {"duration": 120, "run_speed": 420.0, "gap_min": 100, "gap_max": 150, "pit_min": 130, "pit_max": 180, "platform_scale": 0.82, "moving_chance": 0.30, "crumble_chance": 0.30, "spring_chance": 0.16, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "sunset"},
    8:  {"duration": 120, "run_speed": 445.0, "gap_min": 105, "gap_max": 155, "pit_min": 135, "pit_max": 190, "platform_scale": 0.78, "moving_chance": 0.34, "crumble_chance": 0.34, "spring_chance": 0.18, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "snow"},
    9:  {"duration": 120, "run_speed": 470.0, "gap_min": 110, "gap_max": 160, "pit_min": 140, "pit_max": 200, "platform_scale": 0.75, "moving_chance": 0.38, "crumble_chance": 0.38, "spring_chance": 0.18, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "night"},
    10: {"duration": 120, "run_speed": 500.0, "gap_min": 115, "gap_max": 165, "pit_min": 145, "pit_max": 210, "platform_scale": 0.72, "moving_chance": 0.42, "crumble_chance": 0.42, "spring_chance": 0.20, "patterns": ["staircase_up", "staircase_down", "stepping_stones", "high_low_split", "two_level_route", "zigzag", "tunnel", "pillars", "pit_hops", "coin_arc"], "theme": "volcano"},
}


# -----------------------------------------------------------------------------
# 2. PARTICLE & VISUAL EFFECT HELPERS
# -----------------------------------------------------------------------------
class Particle:
    """Reusable 2D particle for dust, coin sparkles, and crumbling splinters."""

    def __init__(self, x, y, vx, vy, color, size, life, gravity=300.0):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity

    def update(self, dt, scroll_speed):
        self.x += (self.vx - scroll_speed * 0.35) * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt
        return self.life <= 0

    def draw(self, surface):
        ratio = max(0.0, self.life / self.max_life)
        r = max(1, int(self.size * ratio))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), r)


# -----------------------------------------------------------------------------
# 3. BACKGROUND & TEXTURED GROUND (WITH PITS & SURFACE CACHING)  # CHANGED
# -----------------------------------------------------------------------------
class Background:
    """Parallax 4-layer background + cached textured ground tiles + pits."""

    def __init__(self):
        self.sky_cache = None
        self.ground_tile = None
        self.tile_w = 128
        self.scroll = 0.0
        self.clouds = [(i * 220 + 60, 65 + (i % 3) * 35, 34 + (i % 2) * 12) for i in range(6)]
        self.set_theme("day")

    def set_theme(self, theme_name):
        """Pre-render static sky gradient and ground tile onto cached surfaces."""
        self.theme = THEMES[theme_name]

        self.sky_cache = pygame.Surface((WIDTH, GROUND_Y))
        top = self.theme["sky_top"]
        bot = self.theme["sky_bottom"]
        for y in range(GROUND_Y):
            t = y / GROUND_Y
            col = (
                int(top[0] + (bot[0] - top[0]) * t),
                int(top[1] + (bot[1] - top[1]) * t),
                int(top[2] + (bot[2] - top[2]) * t),
            )
            pygame.draw.line(self.sky_cache, col, (0, y), (WIDTH, y))

        tile_h = HEIGHT - GROUND_Y
        self.ground_tile = pygame.Surface((self.tile_w, tile_h))
        self.ground_tile.fill(self.theme["dirt"])
        pygame.draw.rect(self.ground_tile, self.theme["grass"], (0, 0, self.tile_w, 14))
        for gx in range(0, self.tile_w, 16):
            pygame.draw.polygon(
                self.ground_tile,
                self.theme["grass"],
                [(gx, 14), (gx + 8, 20), (gx + 16, 14)],
            )
        for sx, sy, sr in [(18, 36, 4), (54, 58, 5), (92, 32, 3), (110, 68, 4)]:
            pygame.draw.circle(self.ground_tile, self.theme["stone"], (sx, sy), sr)

    def update(self, dt, run_speed):
        self.scroll += run_speed * dt

    def draw(self, surface, pits):
        """Draw cached sky, celestial body, 3 parallax layers, ground tiles, and pits."""
        surface.blit(self.sky_cache, (0, 0))

        cx, cy = WIDTH - 140, 88
        pygame.draw.circle(surface, self.theme["celestial"], (cx, cy), 34)
        if self.theme["is_moon"]:
            pygame.draw.circle(surface, self.theme["sky_top"], (cx + 12, cy - 8), 28)

        m_off = int(self.scroll * 0.15) % 260
        for i in range(-1, WIDTH // 260 + 2):
            mx = i * 260 - m_off
            pts = [(mx, GROUND_Y), (mx + 130, GROUND_Y - 155), (mx + 260, GROUND_Y)]
            pygame.draw.polygon(surface, self.theme["mountain"], pts)

        c_off = self.scroll * 0.28
        for base_x, y, r in self.clouds:
            x = int((base_x - c_off) % (WIDTH + 200)) - 100
            pygame.draw.circle(surface, (250, 252, 255), (x, y), r)
            pygame.draw.circle(surface, (250, 252, 255), (x + r, y - 6), int(r * 1.15))
            pygame.draw.circle(surface, (250, 252, 255), (x + r * 2, y), int(r * 0.9))

        h_off = int(self.scroll * 0.48) % 220
        for i in range(-1, WIDTH // 220 + 2):
            hx = i * 220 - h_off
            pygame.draw.ellipse(surface, self.theme["hill"], (hx, GROUND_Y - 58, 230, 116))
            tx = hx + 115
            pygame.draw.rect(surface, (90, 60, 35), (tx - 5, GROUND_Y - 82, 10, 32))
            pygame.draw.circle(surface, self.theme["tree"], (tx, GROUND_Y - 94), 22)

        g_off = int(self.scroll) % self.tile_w
        for gx in range(-g_off, WIDTH, self.tile_w):
            surface.blit(self.ground_tile, (gx, GROUND_Y))

        # Draw dark pits over the ground  # NEW
        for pit in pits:
            pygame.draw.rect(surface, (20, 24, 38), pit)
            pygame.draw.rect(surface, self.theme["sky_bottom"], (pit.x, pit.y, pit.width, 8))


# -----------------------------------------------------------------------------
# 4. PLAYER CLASS (PLATFORMER COLLISION + HUMAN-LIKE ANIMATION)  # CHANGED
# -----------------------------------------------------------------------------
class Player:
    """2D runner character with platform landing, head bumps, side push, and dust FX."""

    def __init__(self, x, y):
        self.stand_w = 36
        self.stand_h = 62
        self.duck_h = 34
        self.rect = pygame.Rect(x, y - self.stand_h, self.stand_w, self.stand_h)
        self.vel_y = 0.0
        self.on_ground = True
        self.ducking = False
        self.lives = 3
        self.invincible_timer = 0.0
        self.run_anim_time = 0.0
        self.dust_timer = 0.0
        self.standing_block = None  # NEW: Tracks current platform (e.g. moving block)
        # REMOVED: shot_timer, rapid_fire_timer, has_shield, shoot_anim_timer

    def reset_for_run(self):
        self.rect = pygame.Rect(PLAYER_HOME_X, GROUND_Y - self.stand_h, self.stand_w, self.stand_h)
        self.vel_y = 0.0
        self.on_ground = True
        self.ducking = False
        self.lives = 3
        self.invincible_timer = 0.0
        self.run_anim_time = 0.0
        self.standing_block = None

    def start_jump(self):
        if self.on_ground and not self.ducking:
            self.vel_y = JUMP_FORCE
            self.on_ground = False
            self.standing_block = None

    def respawn_safe(self):  # NEW
        """Respawn above safe ground after falling in a pit or pushed off-screen."""
        self.rect.x = PLAYER_HOME_X
        self.rect.bottom = GROUND_Y - 120
        self.vel_y = -240.0
        self.on_ground = False
        self.standing_block = None
        self.invincible_timer = INVINCIBILITY_TIME

    def is_over_pit(self, pits):  # NEW
        foot_l = self.rect.left + 6
        foot_r = self.rect.right - 6
        for pit in pits:
            if foot_l >= pit.left and foot_r <= pit.right:
                return True
        return False

    def update(self, dt, run_speed, jump_held, want_duck, blocks, pits, particles):  # CHANGED
        if self.invincible_timer > 0:
            self.invincible_timer = max(0.0, self.invincible_timer - dt)
        self.run_anim_time += dt * (run_speed * 0.045)

        # Carry player with moving block if standing on one  # NEW
        if self.on_ground and self.standing_block is not None and not self.standing_block.broken:
            self.rect.x += self.standing_block.dx
            self.rect.y += self.standing_block.dy

        # Ducking hitbox adjustment (anchored at feet)
        if want_duck and self.on_ground:
            if not self.ducking:
                bottom = self.rect.bottom
                self.ducking = True
                self.rect.height = self.duck_h
                self.rect.bottom = bottom
        elif self.ducking:
            bottom = self.rect.bottom
            self.ducking = False
            self.rect.height = self.stand_h
            self.rect.bottom = bottom

        # Gently recover back toward PLAYER_HOME_X when not blocked
        if self.rect.x < PLAYER_HOME_X:
            self.rect.x = min(PLAYER_HOME_X, self.rect.x + int(95 * dt))

        # Horizontal collision against block sides (blocks scroll left into player)  # NEW
        for blk in blocks:
            if blk.broken:
                continue
            if self.rect.colliderect(blk.rect):
                overlap_bottom = self.rect.bottom - blk.rect.top
                if 0 < overlap_bottom <= 24 and self.vel_y >= 0:
                    # Smoothly step onto connected/slightly higher wooden block
                    self.rect.bottom = blk.rect.top
                    self.vel_y = 0.0
                    self.on_ground = True
                    self.standing_block = blk
                elif self.rect.bottom > blk.rect.top + 8 and self.rect.top < blk.rect.bottom - 8:
                    # Touching a block never pushes the player off-screen to lose a life
                    self.rect.x = max(24, blk.x - self.rect.width) if hasattr(blk, "x") else max(24, blk.rect.left - self.rect.width)

        # Running dust particles
        if self.on_ground:
            self.dust_timer -= dt
            if self.dust_timer <= 0:
                self.dust_timer = 0.14
                particles.append(
                    Particle(self.rect.left + 6, self.rect.bottom - 3, -60, random.uniform(-45, -15), (210, 200, 185), 5, 0.32, 120)
                )

        # Gravity & vertical platform collision  # CHANGED
        prev_bottom = self.rect.bottom
        prev_top = self.rect.top

        if self.vel_y < 0 and not jump_held:
            self.vel_y += GRAVITY * RELEASE_GRAVITY_MULT * dt
        else:
            self.vel_y += GRAVITY * dt

        self.rect.y += int(self.vel_y * dt)
        was_airborne = not self.on_ground
        self.on_ground = False
        self.standing_block = None

        # Check landing on top or bumping head on blocks
        for blk in blocks:
            if blk.broken:
                continue
            if self.rect.colliderect(blk.rect):
                if self.vel_y >= 0 and prev_bottom <= blk.rect.top + 18:
                    self.rect.bottom = blk.rect.top
                    if blk.kind == "spring":
                        self.vel_y = SPRING_FORCE
                        self.on_ground = False
                        blk.trigger_spring()
                    else:
                        self.vel_y = 0.0
                        self.on_ground = True
                        self.standing_block = blk
                        if blk.kind == "crumbling":
                            blk.trigger_crumble()
                    if was_airborne:
                        for _ in range(5):
                            particles.append(
                                Particle(self.rect.centerx, self.rect.bottom - 2, random.uniform(-80, 80), random.uniform(-70, -20), (220, 210, 195), 6, 0.35, 160)
                            )
                elif self.vel_y < 0 and prev_top >= blk.rect.bottom - 18:
                    self.rect.top = blk.rect.bottom
                    self.vel_y = 0.0

        # Ground collision (only if not over a pit)
        if not self.is_over_pit(pits) and self.rect.bottom >= GROUND_Y and self.vel_y >= 0:
            if prev_bottom <= GROUND_Y + 24:
                self.rect.bottom = GROUND_Y
                self.vel_y = 0.0
                self.on_ground = True
                if was_airborne:
                    for _ in range(5):
                        particles.append(
                            Particle(self.rect.centerx, GROUND_Y - 2, random.uniform(-80, 80), random.uniform(-70, -20), (220, 210, 195), 6, 0.35, 160)
                        )

    def draw(self, surface):
        """Draw polished human-like character with shading, outlines, and animation."""
        if self.rect.bottom <= GROUND_Y + 10:
            shadow_w = max(16, int(self.rect.width * (1.0 - max(0, GROUND_Y - self.rect.bottom) / 260.0)))
            pygame.draw.ellipse(surface, (20, 25, 35, 110), (self.rect.centerx - shadow_w // 2, GROUND_Y - 4, shadow_w, 8))

        if self.invincible_timer > 0 and int(self.invincible_timer * 14) % 2 == 0:
            return

        cx = self.rect.centerx
        bottom = self.rect.bottom
        swing = math.sin(self.run_anim_time) * 10 if (self.on_ground and not self.ducking) else 0

        if self.ducking:
            pygame.draw.rect(surface, (35, 70, 165), (cx - 18, bottom - 18, 28, 14), border_radius=4)
            pygame.draw.rect(surface, (45, 95, 210), (cx - 10, bottom - 28, 24, 16), border_radius=4)
            pygame.draw.rect(surface, (255, 210, 40), (cx - 6, bottom - 28, 18, 5))
            pygame.draw.circle(surface, (255, 210, 165), (cx + 10, bottom - 30), 10)
            pygame.draw.circle(surface, (20, 20, 20), (cx + 14, bottom - 31), 2)
            pygame.draw.rect(surface, (220, 35, 35), (cx + 1, bottom - 41, 18, 7), border_radius=3)
            return

        back_leg_x = cx - 4 - int(swing)
        leg_y = bottom - 20 if self.on_ground else bottom - 26
        pygame.draw.rect(surface, (30, 60, 145), (back_leg_x - 4, leg_y, 9, 16), border_radius=2)
        pygame.draw.rect(surface, (95, 50, 20), (back_leg_x - 4, leg_y + 13, 13, 6), border_radius=2)

        torso_rect = pygame.Rect(cx - 11, bottom - 42, 22, 24)
        pygame.draw.rect(surface, (45, 95, 210), torso_rect, border_radius=4)
        pygame.draw.rect(surface, (25, 55, 130), torso_rect, 2, border_radius=4)
        pygame.draw.rect(surface, (255, 210, 40), (cx - 12, bottom - 43, 24, 6), border_radius=2)

        front_leg_x = cx + 2 + int(swing)
        pygame.draw.rect(surface, (40, 80, 185), (front_leg_x - 4, leg_y, 9, 16), border_radius=2)
        pygame.draw.rect(surface, (115, 65, 28), (front_leg_x - 4, leg_y + 13, 13, 6), border_radius=2)

        head_y = bottom - 52
        pygame.draw.circle(surface, (255, 210, 165), (cx + 1, head_y), 11)
        pygame.draw.circle(surface, (180, 130, 95), (cx + 1, head_y), 11, 1)
        pygame.draw.circle(surface, (20, 20, 20), (cx + 6, head_y - 2), 2)
        pygame.draw.rect(surface, (220, 35, 35), (cx - 10, head_y - 13, 22, 8), border_radius=3)
        pygame.draw.rect(surface, (220, 35, 35), (cx + 2, head_y - 8, 13, 4), border_radius=2)

        arm_x = cx - int(swing * 0.7)
        arm_y = bottom - 42 if not self.on_ground else bottom - 38
        pygame.draw.rect(surface, (220, 45, 45), (arm_x - 3, arm_y, 8, 16), border_radius=3)


# -----------------------------------------------------------------------------
# 5. BLOCK CLASS (SOLID, MOVING, CRUMBLING, AND SPRING PLATFORMS)  # CHANGED
# -----------------------------------------------------------------------------
class Block:
    """Wooden platform block: normal, moving, crumbling, or spring."""

    def __init__(self, x, y, width, height, kind="normal", move_axis="y", move_range=45):
        self.rect = pygame.Rect(x, y, width, height)
        self.kind = kind  # "normal", "moving", "crumbling", "spring"
        self.move_axis = move_axis
        self.move_range = move_range
        self.move_phase = random.uniform(0, math.pi * 2)
        self.base_y = float(y)
        self.dx = 0
        self.dy = 0
        self.crumbling = False
        self.crumble_timer = 0.45
        self.broken = False
        self.spring_anim = 0.0

    def trigger_crumble(self):  # NEW
        if self.kind == "crumbling" and not self.crumbling:
            self.crumbling = True

    def trigger_spring(self):  # NEW
        self.spring_anim = 0.25

    def update(self, dt, scroll_speed, particles):  # CHANGED
        old_y = self.rect.y
        self.rect.x -= int(scroll_speed * dt)
        extra_dx = 0

        if self.kind == "moving":
            self.move_phase += 2.6 * dt
            if self.move_axis == "y":
                self.rect.y = int(self.base_y + math.sin(self.move_phase) * self.move_range)
            else:
                extra_dx = int(math.cos(self.move_phase) * 90 * dt)
                self.rect.x += extra_dx

        if self.crumbling and not self.broken:
            self.crumble_timer -= dt
            if self.crumble_timer <= 0:
                self.broken = True
                for _ in range(10):
                    particles.append(
                        Particle(self.rect.centerx, self.rect.centery, random.uniform(-120, 120), random.uniform(-140, 20), (175, 130, 80), 6, 0.45, 450)
                    )

        if self.spring_anim > 0:
            self.spring_anim = max(0.0, self.spring_anim - dt)

        self.dx = extra_dx
        self.dy = self.rect.y - old_y

    def draw(self, surface):
        """Draw wooden block with grain, nails, highlight, shadow, and special styles."""
        if self.broken:
            return
        r = self.rect.copy()
        if self.crumbling:
            r.x += random.randint(-2, 2)

        # Soft drop shadow
        pygame.draw.rect(surface, (20, 24, 36), (r.x + 4, r.y + 5, r.width, r.height), border_radius=3)

        if self.kind == "moving":
            base_col, edge_col, hi_col = (85, 130, 145), (45, 75, 90), (145, 200, 215)
        elif self.kind == "crumbling":
            base_col, edge_col, hi_col = (175, 135, 85), (115, 80, 45), (215, 180, 125)
        elif self.kind == "spring":
            base_col, edge_col, hi_col = (145, 92, 46), (85, 48, 20), (185, 130, 75)
        else:
            base_col, edge_col, hi_col = (145, 92, 46), (85, 48, 20), (185, 130, 75)

        pygame.draw.rect(surface, base_col, r)
        pygame.draw.line(surface, hi_col, (r.left + 2, r.top + 2), (r.right - 2, r.top + 2), 2)
        pygame.draw.line(surface, hi_col, (r.left + 2, r.top + 2), (r.left + 2, r.bottom - 2), 2)

        for gy in range(r.top + 14, r.bottom - 6, 16):
            pygame.draw.line(surface, edge_col, (r.left + 3, gy), (r.right - 3, gy), 2)

        pygame.draw.rect(surface, edge_col, r, 3)

        # Corner nails / bolts
        for nx, ny in [(r.left + 7, r.top + 7), (r.right - 7, r.top + 7), (r.left + 7, r.bottom - 7), (r.right - 7, r.bottom - 7)]:
            pygame.draw.circle(surface, (55, 58, 65), (nx, ny), 3)

        # Visual distinction for crumbling cracks & spring pad
        if self.kind == "crumbling":
            pygame.draw.line(surface, (85, 55, 30), (r.centerx - 8, r.top + 2), (r.centerx + 4, r.bottom - 2), 2)
        elif self.kind == "spring":
            pad_h = 10 if self.spring_anim > 0 else 6
            pygame.draw.rect(surface, (235, 55, 55), (r.left + 4, r.top - pad_h, r.width - 8, pad_h), border_radius=2)
            pygame.draw.rect(surface, (255, 220, 60), (r.left + 8, r.top - pad_h, r.width - 16, 3))


# REMOVED: Enemy class & Projectile class


# -----------------------------------------------------------------------------
# 6. COIN CLASS (SPINNING WIDTH ANIMATION)
# -----------------------------------------------------------------------------
class Coin:
    """Spinning 2D coin that guides the player along platform routes."""

    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 11, y - 11, 22, 22)
        self.spin_phase = random.uniform(0, math.pi * 2)

    def update(self, dt, scroll_speed):
        self.rect.x -= int(scroll_speed * dt)
        self.spin_phase += 6.5 * dt

    def draw(self, surface):
        cx, cy = self.rect.center
        w = max(4, int(abs(math.cos(self.spin_phase)) * 20))
        coin_rect = pygame.Rect(cx - w // 2, cy - 11, w, 22)
        pygame.draw.ellipse(surface, (255, 210, 40), coin_rect)
        pygame.draw.ellipse(surface, (185, 130, 15), coin_rect, 2)


# -----------------------------------------------------------------------------
# 7. GAME CLASS (PATTERN GENERATOR, PLATFORMER LOOP, HUD)  # CHANGED
# -----------------------------------------------------------------------------
class Game:
    """Manages 60 FPS delta-time loop, block patterns, stages, HUD, and overlays."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Mario Run 2D - Platformer Edition")
        self.clock = pygame.time.Clock()

        self.font_large = pygame.font.SysFont("arial", 46, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("arial", 18, bold=True)

        self.state = "MENU"
        self.stage = 1
        self.score = 0.0
        self.high_score = 0
        self.coins_collected = 0
        self.stage_coins = 0
        self.stage_timer = 120.0
        self.session_timer = SESSION_LIMIT_SECONDS  # NEW: 300s lock timer (not reset on Game Over)
        self.passcode_buffer = ""                   # NEW
        self.passcode_error = ""                    # NEW
        self.stage_complete_wait = 0.0
        self.shake_timer = 0.0
        self.fade_alpha = 0.0
        self.next_pattern_x = WIDTH + 120

        self.background = Background()
        self.player = Player(PLAYER_HOME_X, GROUND_Y)
        self.blocks = []
        self.pits = []
        self.coins = []
        self.particles = []

    def start_new_game(self):
        self.score = 0.0
        self.coins_collected = 0
        self.player.reset_for_run()
        self.load_stage(1)
        self.state = "PLAYING"

    def load_stage(self, stage_num):
        self.stage = stage_num
        settings = STAGE_SETTINGS[self.stage]
        self.stage_timer = float(settings["duration"])
        self.stage_coins = 0
        self.fade_alpha = 0.0
        self.next_pattern_x = WIDTH + 140
        self.blocks.clear()
        self.pits.clear()
        self.coins.clear()
        self.particles.clear()
        self.background.set_theme(settings["theme"])

    def pick_block_kind(self, settings, allow_special=True):  # NEW
        if not allow_special:
            return "normal"
        r = random.random()
        if r < settings["moving_chance"]:
            return "moving"
        if r < settings["moving_chance"] + settings["crumble_chance"]:
            return "crumbling"
        if r < settings["moving_chance"] + settings["crumble_chance"] + settings["spring_chance"]:
            return "spring"
        return "normal"

    def spawn_pattern(self, settings):  # NEW
        """Build completable hand-designed platform patterns ahead of the player."""
        pattern = random.choice(settings["patterns"])
        x = max(WIDTH + 60, self.next_pattern_x)
        gap = random.randint(settings["gap_min"], settings["gap_max"])
        scale = settings["platform_scale"]
        bw = lambda a, b: int(random.randint(a, b) * scale)

        if pattern == "staircase_up":
            for step in range(3):
                w = bw(180, 250)
                y = GROUND_Y - (step + 1) * 52
                self.blocks.append(Block(x, y, w, 28, "normal"))
                for cx in range(x + 30, x + w - 20, 50):
                    self.coins.append(Coin(cx, y - 24))
                x += w  # Continuous connected blocks

        elif pattern == "staircase_down":
            for step in range(3):
                w = bw(180, 250)
                y = GROUND_Y - (3 - step) * 52
                self.blocks.append(Block(x, y, w, 28, "normal"))
                for cx in range(x + 30, x + w - 20, 50):
                    self.coins.append(Coin(cx, y - 24))
                x += w

        elif pattern == "stepping_stones":
            for step in range(4):
                w = bw(62, 95)
                y = GROUND_Y - random.randint(65, 115)
                kind = self.pick_block_kind(settings)
                self.blocks.append(Block(x, y, w, 26, kind))
                self.coins.append(Coin(x + w // 2, y - 24))
                x += w + min(gap, 115)

        elif pattern == "high_low_split":
            w = bw(150, 210)
            y_high = GROUND_Y - 115
            self.blocks.append(Block(x, y_high, w, 28, "normal"))
            for cx in range(x + 25, x + w - 15, 38):
                self.coins.append(Coin(cx, y_high - 24))
            self.coins.append(Coin(x + w // 2, GROUND_Y - 24))
            x += w + gap

        elif pattern == "two_level_route":
            w = bw(135, 185)
            self.blocks.append(Block(x, GROUND_Y - 62, w, 26, "normal"))
            self.blocks.append(Block(x + 20, GROUND_Y - 145, w - 20, 26, self.pick_block_kind(settings)))
            for cx in range(x + 35, x + w - 10, 36):
                self.coins.append(Coin(cx, GROUND_Y - 170))
            x += w + gap

        elif pattern == "zigzag":
            heights = [GROUND_Y - 65, GROUND_Y - 130, GROUND_Y - 75, GROUND_Y - 140]
            for yh in heights:
                w = bw(68, 96)
                self.blocks.append(Block(x, yh, w, 26, self.pick_block_kind(settings)))
                self.coins.append(Coin(x + w // 2, yh - 24))
                x += w + min(gap, 110)

        elif pattern == "tunnel":
            w = bw(165, 230)
            # Leaves 50px clearance underneath so player can duck/slide under
            self.blocks.append(Block(x, GROUND_Y - 46 - 40, w, 40, "normal"))
            for cx in range(x + 24, x + w - 16, 40):
                self.coins.append(Coin(cx, GROUND_Y - 20))
            x += w + gap

        elif pattern == "pillars":
            for _ in range(3):
                w = bw(48, 72)
                h = random.randint(46, 92)
                self.blocks.append(Block(x, GROUND_Y - h, w, h, "normal"))
                self.coins.append(Coin(x + w // 2, GROUND_Y - h - 24))
                x += w + min(gap, 110)

        elif pattern == "pit_hops" and settings["pit_max"] > 0:
            pit_w = random.randint(settings["pit_min"], settings["pit_max"])
            self.pits.append(pygame.Rect(x, GROUND_Y, pit_w, HEIGHT - GROUND_Y))
            if pit_w > 130:
                fw = 68
                self.blocks.append(Block(x + pit_w // 2 - fw // 2, GROUND_Y - 58, fw, 26, self.pick_block_kind(settings)))
                self.coins.append(Coin(x + pit_w // 2, GROUND_Y - 84))
            x += pit_w + gap + 60

        else:  # "coin_arc"
            w = bw(56, 86)
            h = random.randint(52, 82)
            self.blocks.append(Block(x + 30, GROUND_Y - h, w, h, "normal"))
            for i in range(5):
                arc_x = x - 15 + i * 36
                arc_y = GROUND_Y - h - 26 - int(math.sin(i / 4 * math.pi) * 55)
                self.coins.append(Coin(arc_x, arc_y))
            x += w + gap + 40

        self.next_pattern_x = x + 40

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if self.state == "LOCKED":  # NEW: Passcode entry when locked
                    if event.key == pygame.K_BACKSPACE:
                        self.passcode_buffer = self.passcode_buffer[:-1]
                    elif event.key == pygame.K_RETURN:
                        if self.passcode_buffer == UNLOCK_PASSCODE:
                            self.passcode_buffer = ""
                            self.passcode_error = ""
                            self.session_timer = SESSION_LIMIT_SECONDS
                            self.start_new_game()
                        else:
                            self.passcode_error = "Incorrect passcode! Try again."
                            self.passcode_buffer = ""
                    elif event.unicode.isdigit() and len(self.passcode_buffer) < 4:
                        self.passcode_buffer += event.unicode
                elif self.state == "MENU" and event.key == pygame.K_RETURN:
                    self.start_new_game()
                elif self.state == "PLAYING":
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        self.player.start_jump()
                    elif event.key == pygame.K_p:
                        self.state = "PAUSED"
                elif self.state == "PAUSED" and event.key == pygame.K_p:
                    self.state = "PLAYING"
                elif self.state in ("GAME_OVER", "WIN") and event.key == pygame.K_r:
                    self.start_new_game()

    def trigger_life_lost(self):  # CHANGED
        self.player.lives -= 1
        self.shake_timer = 0.28
        if self.player.lives <= 0:
            self.high_score = max(self.high_score, int(self.score))
            self.state = "GAME_OVER"
        else:
            self.player.respawn_safe()

    def update(self, dt):
        if self.state == "LOCKED":
            return

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        if self.state in ("STAGE_COMPLETE", "GAME_OVER", "WIN"):
            self.fade_alpha = min(175.0, self.fade_alpha + 280.0 * dt)

        # Global 300-second timer (keeps counting across Game Over restarts)
        if self.state in ("PLAYING", "STAGE_COMPLETE"):
            self.session_timer -= dt
            if self.session_timer <= 0:
                self.session_timer = 0.0
                self.state = "LOCKED"
                return

        if self.state == "STAGE_COMPLETE":
            self.stage_complete_wait -= dt
            if self.stage_complete_wait <= 0:
                self.load_stage(self.stage + 1)
                self.state = "PLAYING"
            return

        if self.state != "PLAYING":
            return

        settings = STAGE_SETTINGS[self.stage]
        run_speed = settings["run_speed"]

        keys = pygame.key.get_pressed()
        jump_held = keys[pygame.K_SPACE] or keys[pygame.K_UP]
        want_duck = keys[pygame.K_s] or keys[pygame.K_DOWN]

        self.background.update(dt, run_speed)
        self.next_pattern_x -= run_speed * dt
        if self.next_pattern_x < WIDTH + 120:
            self.spawn_pattern(settings)

        self.stage_timer -= dt
        self.score += 10.0 * dt

        # Update blocks & pits
        for blk in self.blocks[:]:
            blk.update(dt, run_speed, self.particles)
            if blk.rect.right < -120 or blk.broken:
                if blk.rect.right < -120:
                    self.blocks.remove(blk)

        for pit in self.pits[:]:
            pit.x -= int(run_speed * dt)
            if pit.right < -120:
                self.pits.remove(pit)

        # Update player with platform collisions
        self.player.update(dt, run_speed, jump_held, want_duck, self.blocks, self.pits, self.particles)

        # Lose 1 life only if falling into a pit (touching blocks never costs a life)
        if self.player.rect.top > HEIGHT:
            self.trigger_life_lost()
            return

        # Particles & Coins
        self.particles = [p for p in self.particles if not p.update(dt, run_speed)]
        for coin in self.coins[:]:
            coin.update(dt, run_speed)
            if coin.rect.right < -40:
                self.coins.remove(coin)
                continue
            if self.player.rect.colliderect(coin.rect):
                for _ in range(7):
                    self.particles.append(
                        Particle(coin.rect.centerx, coin.rect.centery, random.uniform(-90, 90), random.uniform(-140, 20), (255, 240, 120), 5, 0.35, 220)
                    )
                self.coins_collected += 1
                self.stage_coins += 1
                self.score += 25
                self.coins.remove(coin)

        if self.stage_timer <= 0:
            if self.stage >= 10:
                self.high_score = max(self.high_score, int(self.score))
                self.state = "WIN"
            else:
                self.state = "STAGE_COMPLETE"
                self.stage_complete_wait = 3.5

    def draw_hud(self, surface):
        """Draw clean HUD with hearts, coin icon, score, stage, and 120s progress bar."""
        pygame.draw.rect(surface, (18, 22, 36), (0, 0, WIDTH, 48))

        for i in range(3):
            hx = 24 + i * 28
            col = (235, 55, 65) if i < self.player.lives else (65, 65, 80)
            pygame.draw.circle(surface, col, (hx - 4, 20), 6)
            pygame.draw.circle(surface, col, (hx + 4, 20), 6)
            pygame.draw.polygon(surface, col, [(hx - 10, 22), (hx + 10, 22), (hx, 33)])

        pygame.draw.circle(surface, (255, 210, 40), (145, 24), 9)
        surface.blit(self.font_small.render(f"{self.coins_collected}", True, (255, 225, 90)), (160, 14))
        surface.blit(self.font_small.render(f"Score: {int(self.score)}", True, (255, 255, 255)), (250, 14))
        surface.blit(self.font_small.render(f"Stage: {self.stage}/10", True, (255, 255, 255)), (430, 14))

        progress = max(0.0, min(1.0, (SESSION_LIMIT_SECONDS - self.session_timer) / SESSION_LIMIT_SECONDS))
        pygame.draw.rect(surface, (50, 55, 75), (560, 16, 230, 16), border_radius=4)
        bar_col = (255, 92, 92) if self.session_timer < 30 else (75, 215, 235)
        pygame.draw.rect(surface, bar_col, (560, 16, int(230 * progress), 16), border_radius=4)
        surface.blit(self.font_small.render(f"Lock: {max(0, int(self.session_timer))}s", True, (255, 255, 255)), (805, 14))

    def draw_overlay(self, surface, title, lines, title_color, alpha=170):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(alpha)))
        surface.blit(overlay, (0, 0))

        t_surf = self.font_large.render(title, True, title_color)
        surface.blit(t_surf, t_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 55)))
        for idx, line in enumerate(lines):
            l_surf = self.font_medium.render(line, True, (245, 248, 255))
            surface.blit(l_surf, l_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 12 + idx * 36)))

    def draw(self):
        world = pygame.Surface((WIDTH, HEIGHT))
        self.background.draw(world, self.pits)

        for blk in self.blocks:
            blk.draw(world)
        for coin in self.coins:
            coin.draw(world)
        for p in self.particles:
            p.draw(world)

        self.player.draw(world)
        self.draw_hud(world)

        if self.state == "MENU":
            self.draw_overlay(world, "MARIO RUN 2D", ["Press ENTER to start", "SPACE/UP: Jump | S/DOWN: Duck | P: Pause"], (255, 210, 40))
        elif self.state == "PAUSED":
            self.draw_overlay(world, "PAUSED", ["Press P to resume"], (255, 255, 255))
        elif self.state == "STAGE_COMPLETE":
            self.draw_overlay(
                world,
                f"Stage {self.stage} Complete!",
                [f"Score: {int(self.score)}  |  Coins: {self.stage_coins}  |  Lives Left: {self.player.lives}  |  Time: {STAGE_SETTINGS[self.stage]['duration']}s", f"Starting Stage {self.stage + 1}..."],
                (90, 235, 110),
                self.fade_alpha,
            )
        elif self.state == "GAME_OVER":
            self.draw_overlay(
                world,
                "GAME OVER",
                [f"Final Score: {int(self.score)}  |  High Score: {self.high_score}", "Press R to restart"],
                (235, 65, 65),
                self.fade_alpha,
            )
        elif self.state == "WIN":
            self.draw_overlay(
                world,
                "YOU WIN!",
                [f"Final Score: {int(self.score)}  |  High Score: {self.high_score}", "Press R to restart"],
                (255, 210, 40),
                self.fade_alpha,
            )
        elif self.state == "LOCKED":
            masked = "*" * len(self.passcode_buffer) + "_" * (4 - len(self.passcode_buffer))
            self.draw_overlay(
                world,
                "GAME LOCKED (300s Limit)",
                ["Enter passcode (4 digits) + ENTER to unlock:", masked, self.passcode_error],
                (235, 65, 65),
                225,
            )

        ox = random.randint(-6, 6) if self.shake_timer > 0 else 0
        oy = random.randint(-6, 6) if self.shake_timer > 0 else 0
        self.screen.fill((0, 0, 0))
        self.screen.blit(world, (ox, oy))
        pygame.display.flip()

    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()
