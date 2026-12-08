"""
===============================================================================
MARIO RUN - 2D Endless-Runner Platformer (Beginner-Friendly Pygame Edition)
===============================================================================

HOW TO INSTALL PYGAME & RUN THIS GAME:
1. Make sure you have Python 3 installed.
2. Open your terminal / command prompt and install Pygame:
       pip install pygame
3. Run the game with:
       python mario_run.py

CONTROLS:
- ENTER       : Start the game / Continue to next stage
- SPACE / UP  : Jump (hold longer for a higher jump!)
- P           : Pause / Resume
- R           : Restart after Game Over or Winning
- ESC         : Quit the game
===============================================================================
"""

import math
import random
import sys
import pygame

# -----------------------------------------------------------------------------
# 1. WINDOW & GAMEPLAY CONSTANTS
# -----------------------------------------------------------------------------
WIDTH = 800
HEIGHT = 400
FPS = 60
GROUND_Y = 330  # Y-coordinate where the ground surface begins

# Physics constants
GRAVITY = 0.65
RELEASE_GRAVITY_MULTIPLIER = 2.4  # Extra gravity when jump key is released early
JUMP_STRENGTH = -13.0
INVINCIBILITY_FRAMES = 90  # 1.5 seconds at 60 FPS

# Colors (R, G, B)
SKY_BLUE = (115, 195, 255)
CLOUD_WHITE = (245, 250, 255)
HILL_GREEN = (90, 175, 95)
GROUND_GREEN = (60, 180, 75)
GROUND_BROWN = (135, 85, 45)
PIT_DARK = (30, 35, 50)

PLAYER_RED = (220, 45, 45)
PLAYER_BLUE = (45, 95, 210)
PLAYER_SKIN = (255, 210, 165)

BLOCK_COLOR = (175, 95, 50)
BLOCK_LINE = (120, 60, 30)
SPIKE_COLOR = (195, 205, 215)
SPIKE_OUTLINE = (90, 95, 105)

WALK_ENEMY_COLOR = (145, 75, 40)
FLY_ENEMY_COLOR = (155, 55, 185)
COIN_GOLD = (255, 210, 40)
COIN_SHINE = (255, 245, 160)

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
HUD_BG = (20, 25, 40)

# -----------------------------------------------------------------------------
# 2. DIFFICULTY SETTINGS (Easy to tweak!)
# -----------------------------------------------------------------------------
# Each entry defines the settings for stages 1 through 10:
# - scroll_speed    : Pixels per frame the world scrolls left
# - enemy_speed     : Extra speed for enemies moving toward the player
# - min_spawn_dist  : Minimum pixel distance between spawned obstacles
# - max_spawn_dist  : Maximum pixel distance between spawned obstacles
# - target_distance : Distance (in pixels) to complete the stage
# - target_coins    : OR coins collected in this stage to complete it
# - obstacles       : List of obstacle/enemy types allowed in this stage
STAGE_SETTINGS = {
    1: {
        "scroll_speed": 5.0,
        "enemy_speed": 1.5,
        "min_spawn_dist": 280,
        "max_spawn_dist": 420,
        "target_distance": 2000,
        "target_coins": 12,
        "obstacles": ["block", "spike"],
    },
    2: {
        "scroll_speed": 5.6,
        "enemy_speed": 1.8,
        "min_spawn_dist": 260,
        "max_spawn_dist": 390,
        "target_distance": 2200,
        "target_coins": 14,
        "obstacles": ["block", "spike", "walking_enemy"],
    },
    3: {
        "scroll_speed": 6.2,
        "enemy_speed": 2.1,
        "min_spawn_dist": 240,
        "max_spawn_dist": 360,
        "target_distance": 2400,
        "target_coins": 15,
        "obstacles": ["block", "spike", "walking_enemy", "gap"],
    },
    4: {
        "scroll_speed": 6.8,
        "enemy_speed": 2.4,
        "min_spawn_dist": 225,
        "max_spawn_dist": 335,
        "target_distance": 2600,
        "target_coins": 16,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
    5: {
        "scroll_speed": 7.4,
        "enemy_speed": 2.7,
        "min_spawn_dist": 210,
        "max_spawn_dist": 315,
        "target_distance": 2800,
        "target_coins": 18,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
    6: {
        "scroll_speed": 8.0,
        "enemy_speed": 3.0,
        "min_spawn_dist": 195,
        "max_spawn_dist": 295,
        "target_distance": 3000,
        "target_coins": 20,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
    7: {
        "scroll_speed": 8.6,
        "enemy_speed": 3.3,
        "min_spawn_dist": 185,
        "max_spawn_dist": 275,
        "target_distance": 3200,
        "target_coins": 22,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
    8: {
        "scroll_speed": 9.2,
        "enemy_speed": 3.6,
        "min_spawn_dist": 175,
        "max_spawn_dist": 260,
        "target_distance": 3400,
        "target_coins": 24,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
    9: {
        "scroll_speed": 9.8,
        "enemy_speed": 3.9,
        "min_spawn_dist": 165,
        "max_spawn_dist": 245,
        "target_distance": 3600,
        "target_coins": 26,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
    10: {
        "scroll_speed": 10.5,
        "enemy_speed": 4.2,
        "min_spawn_dist": 155,
        "max_spawn_dist": 230,
        "target_distance": 4000,
        "target_coins": 28,
        "obstacles": ["block", "spike", "walking_enemy", "gap", "flying_enemy"],
    },
}


# -----------------------------------------------------------------------------
# 3. PLAYER CLASS
# -----------------------------------------------------------------------------
class Player:
    """Represents the runner character controlled by the player."""

    def __init__(self, x, y):
        self.width = 34
        self.height = 48
        self.rect = pygame.Rect(x, y - self.height, self.width, self.height)
        self.vel_y = 0.0
        self.on_ground = True
        self.lives = 3
        self.invincible_timer = 0
        self.anim_tick = 0

    def start_jump(self):
        """Initiate a jump if the player is standing on the ground."""
        if self.on_ground:
            self.vel_y = JUMP_STRENGTH
            self.on_ground = False

    def is_over_gap(self, gaps):
        """Return True if the player's feet are currently over any ground gap."""
        foot_left = self.rect.left + 6
        foot_right = self.rect.right - 6
        for gap in gaps:
            # Player falls if both feet are inside the gap
            if foot_left >= gap.rect.left and foot_right <= gap.rect.right:
                return True
        return False

    def update(self, jump_held, gaps):
        """Apply gravity, variable jump height, ground collision, and timers."""
        self.anim_tick += 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        # Apply stronger gravity if the player releases the jump key while rising
        if self.vel_y < 0 and not jump_held:
            self.vel_y += GRAVITY * RELEASE_GRAVITY_MULTIPLIER
        else:
            self.vel_y += GRAVITY

        self.rect.y += int(self.vel_y)

        # Check ground collision only if not over a gap
        over_gap = self.is_over_gap(gaps)
        if not over_gap and self.rect.bottom >= GROUND_Y and self.vel_y >= 0:
            # Prevent snapping back up if we already fell deep into a pit
            if self.rect.bottom <= GROUND_Y + 24:
                self.rect.bottom = GROUND_Y
                self.vel_y = 0.0
                self.on_ground = True
        else:
            self.on_ground = False

    def take_damage(self):
        """Reduce lives by 1 and start invincibility frames. Returns True if hit."""
        if self.invincible_timer > 0:
            return False
        self.lives -= 1
        self.invincible_timer = INVINCIBILITY_FRAMES
        return True

    def rescue_from_pit(self):
        """Bounce the player back up after falling into a pit."""
        self.rect.bottom = GROUND_Y
        self.vel_y = -11.0
        self.on_ground = False

    def draw(self, surface):
        """Draw the player using simple rectangles and circles."""
        # Blink during invincibility
        if self.invincible_timer > 0 and (self.invincible_timer // 5) % 2 == 0:
            return

        x, y, w, h = self.rect.x, self.rect.y, self.rect.width, self.rect.height

        # Overalls (body)
        pygame.draw.rect(surface, PLAYER_BLUE, (x + 4, y + 20, w - 8, 20), border_radius=3)
        # Head
        pygame.draw.rect(surface, PLAYER_SKIN, (x + 5, y + 6, w - 10, 16), border_radius=4)
        # Red cap
        pygame.draw.rect(surface, PLAYER_RED, (x + 3, y, w - 4, 9), border_radius=3)
        pygame.draw.rect(surface, PLAYER_RED, (x + 14, y + 4, w - 8, 5))
        # Eye
        pygame.draw.circle(surface, BLACK, (x + w - 10, y + 13), 2)

        # Animated running legs
        leg_offset = 4 if (self.anim_tick // 6) % 2 == 0 and self.on_ground else -2
        pygame.draw.rect(surface, PLAYER_RED, (x + 6, y + 38, 9, 10 + (leg_offset if self.on_ground else 0)))
        pygame.draw.rect(surface, PLAYER_RED, (x + w - 15, y + 38, 9, 10 - (leg_offset if self.on_ground else 0)))


# -----------------------------------------------------------------------------
# 4. OBSTACLE CLASS (Blocks, Spikes, and Ground Gaps)
# -----------------------------------------------------------------------------
class Obstacle:
    """Static world hazards that scroll from right to left."""

    def __init__(self, kind, x):
        self.kind = kind
        if kind == "block":
            height = random.choice([36, 48])
            self.rect = pygame.Rect(x, GROUND_Y - height, 36, height)
        elif kind == "spike":
            self.rect = pygame.Rect(x, GROUND_Y - 32, 32, 32)
        elif kind == "gap":
            gap_width = random.randint(85, 125)
            self.rect = pygame.Rect(x, GROUND_Y, gap_width, HEIGHT - GROUND_Y)

    def update(self, scroll_speed):
        """Scroll the obstacle to the left."""
        self.rect.x -= int(scroll_speed)

    def draw(self, surface):
        """Draw the obstacle with simple geometric shapes."""
        if self.kind == "block":
            pygame.draw.rect(surface, BLOCK_COLOR, self.rect)
            pygame.draw.rect(surface, BLOCK_LINE, self.rect, 2)
            mid_y = self.rect.y + self.rect.height // 2
            pygame.draw.line(surface, BLOCK_LINE, (self.rect.left, mid_y), (self.rect.right, mid_y), 2)

        elif self.kind == "spike":
            points = [
                (self.rect.left, self.rect.bottom),
                (self.rect.centerx, self.rect.top),
                (self.rect.right, self.rect.bottom),
            ]
            pygame.draw.polygon(surface, SPIKE_COLOR, points)
            pygame.draw.polygon(surface, SPIKE_OUTLINE, points, 2)

        elif self.kind == "gap":
            # Draw sky/pit over the ground to show a gap
            pygame.draw.rect(surface, PIT_DARK, self.rect)
            pygame.draw.rect(surface, SKY_BLUE, (self.rect.x, self.rect.y, self.rect.width, 10))


# -----------------------------------------------------------------------------
# 5. ENEMY CLASS (Walking and Flying Enemies)
# -----------------------------------------------------------------------------
class Enemy:
    """Moving enemies that travel toward the player."""

    def __init__(self, kind, x, enemy_speed):
        self.kind = kind
        self.enemy_speed = enemy_speed
        self.bob_phase = random.uniform(0, math.pi * 2)

        if kind == "walking_enemy":
            self.rect = pygame.Rect(x, GROUND_Y - 32, 32, 32)
            self.base_y = self.rect.y
        elif kind == "flying_enemy":
            # Positioned at head height so the player must jump over it
            self.base_y = GROUND_Y - 62
            self.rect = pygame.Rect(x, self.base_y, 34, 26)

    def update(self, scroll_speed):
        """Move toward the player faster than the world scroll speed."""
        if self.kind == "walking_enemy":
            self.rect.x -= int(scroll_speed + self.enemy_speed)
        elif self.kind == "flying_enemy":
            self.rect.x -= int(scroll_speed + self.enemy_speed * 1.15)
            self.bob_phase += 0.12
            self.rect.y = int(self.base_y + math.sin(self.bob_phase) * 8)

    def draw(self, surface):
        """Draw the enemy using simple shapes."""
        if self.kind == "walking_enemy":
            pygame.draw.rect(surface, WALK_ENEMY_COLOR, self.rect, border_radius=6)
            # Angry eyes
            pygame.draw.circle(surface, WHITE, (self.rect.x + 9, self.rect.y + 12), 4)
            pygame.draw.circle(surface, WHITE, (self.rect.x + 21, self.rect.y + 12), 4)
            pygame.draw.circle(surface, BLACK, (self.rect.x + 8, self.rect.y + 12), 2)
            pygame.draw.circle(surface, BLACK, (self.rect.x + 20, self.rect.y + 12), 2)

        elif self.kind == "flying_enemy":
            pygame.draw.ellipse(surface, FLY_ENEMY_COLOR, self.rect)
            # Flapping wing triangle
            wing_offset = -6 if math.sin(self.bob_phase * 2) > 0 else 4
            wing = [
                (self.rect.centerx - 4, self.rect.centery),
                (self.rect.centerx + 8, self.rect.centery),
                (self.rect.centerx + 2, self.rect.top + wing_offset),
            ]
            pygame.draw.polygon(surface, WHITE, wing)
            pygame.draw.circle(surface, WHITE, (self.rect.x + 8, self.rect.y + 11), 3)
            pygame.draw.circle(surface, BLACK, (self.rect.x + 7, self.rect.y + 11), 1)


# -----------------------------------------------------------------------------
# 6. COIN CLASS
# -----------------------------------------------------------------------------
class Coin:
    """Collectible coin that increases the player's score."""

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.collected = False

    def update(self, scroll_speed):
        """Scroll the coin to the left."""
        self.rect.x -= int(scroll_speed)

    def draw(self, surface):
        """Draw a golden coin using circles and a shine highlight."""
        if self.collected:
            return
        pygame.draw.circle(surface, COIN_GOLD, self.rect.center, 10)
        pygame.draw.circle(surface, BLACK, self.rect.center, 10, 1)
        pygame.draw.rect(surface, COIN_SHINE, (self.rect.centerx - 2, self.rect.centery - 5, 4, 10))


# -----------------------------------------------------------------------------
# 7. GAME CLASS (Main Loop, Stages, Screens, and Collision Handling)
# -----------------------------------------------------------------------------
class Game:
    """Manages the game state, stages, spawning, rendering, and input."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Mario Run - Pygame Endless Runner")
        self.clock = pygame.time.Clock()

        self.font_large = pygame.font.SysFont("arial", 42, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("arial", 18, bold=True)

        self.state = "MENU"  # MENU, PLAYING, PAUSED, STAGE_COMPLETE, GAME_OVER, WIN
        self.high_score = 0
        self.bg_scroll = 0
        self.reset_game()

    def reset_game(self):
        """Reset all progress for a fresh run starting at Stage 1."""
        self.stage = 1
        self.score = 0
        self.total_coins = 0
        self.player = Player(110, GROUND_Y)
        self.setup_stage(self.stage)

    def setup_stage(self, stage_num):
        """Clear entities and load difficulty settings for the given stage."""
        self.stage = stage_num
        self.stage_distance = 0
        self.stage_coins = 0
        self.obstacles = []
        self.enemies = []
        self.coins = []
        self.next_spawn_dist = 220

        # Place player safely on the ground at the start of each stage
        self.player.rect.bottom = GROUND_Y
        self.player.vel_y = 0.0
        self.player.on_ground = True

    def spawn_wave(self, settings):
        """Spawn the next obstacle/enemy and optional coins."""
        kind = random.choice(settings["obstacles"])
        spawn_x = WIDTH + 40

        if kind in ("block", "spike", "gap"):
            obs = Obstacle(kind, spawn_x)
            self.obstacles.append(obs)
            # Place a small arc of coins above blocks/spikes/gaps
            if random.random() < 0.75:
                coin_y = GROUND_Y - 95 if kind != "gap" else GROUND_Y - 75
                self.coins.append(Coin(obs.rect.centerx - 10, coin_y))
        else:
            enemy = Enemy(kind, spawn_x, settings["enemy_speed"])
            self.enemies.append(enemy)
            if random.random() < 0.6:
                self.coins.append(Coin(spawn_x + 5, GROUND_Y - 110))

        # Occasionally spawn a ground-level coin line ahead
        if random.random() < 0.35:
            for i in range(3):
                self.coins.append(Coin(spawn_x + 110 + i * 28, GROUND_Y - 35))

        self.next_spawn_dist = random.randint(
            settings["min_spawn_dist"], settings["max_spawn_dist"]
        )

    def handle_events(self):
        """Process keyboard and window close events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if self.state == "MENU":
                    if event.key == pygame.K_RETURN:
                        self.reset_game()
                        self.state = "PLAYING"

                elif self.state == "PLAYING":
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        self.player.start_jump()
                    elif event.key == pygame.K_p:
                        self.state = "PAUSED"

                elif self.state == "PAUSED":
                    if event.key == pygame.K_p:
                        self.state = "PLAYING"

                elif self.state == "STAGE_COMPLETE":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.setup_stage(self.stage + 1)
                        self.state = "PLAYING"

                elif self.state in ("GAME_OVER", "WIN"):
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state = "PLAYING"

    def update(self):
        """Update world scrolling, entities, collisions, and stage progression."""
        if self.state != "PLAYING":
            return

        settings = STAGE_SETTINGS[self.stage]
        scroll_speed = settings["scroll_speed"]

        # Track distance and score
        self.bg_scroll = (self.bg_scroll + scroll_speed * 0.4) % WIDTH
        self.stage_distance += scroll_speed
        self.score += 0.1

        # Spawn obstacles and enemies at stage-appropriate intervals
        self.next_spawn_dist -= scroll_speed
        if self.next_spawn_dist <= 0:
            self.spawn_wave(settings)

        # Check if jump key is currently held for variable jump height
        keys = pygame.key.get_pressed()
        jump_held = keys[pygame.K_SPACE] or keys[pygame.K_UP]

        gaps = [obs for obs in self.obstacles if obs.kind == "gap"]
        self.player.update(jump_held, gaps)

        # Pit fall check
        if self.player.rect.top > HEIGHT:
            self.player.lives -= 1
            self.player.invincible_timer = INVINCIBILITY_FRAMES
            if self.player.lives <= 0:
                self.trigger_game_over()
                return
            self.player.rescue_from_pit()

        # Update obstacles and check collisions (excluding gaps)
        for obs in self.obstacles[:]:
            obs.update(scroll_speed)
            if obs.kind != "gap" and self.player.rect.colliderect(obs.rect):
                if self.player.take_damage() and self.player.lives <= 0:
                    self.trigger_game_over()
                    return
            if obs.rect.right < -50:
                self.obstacles.remove(obs)

        # Update enemies and check collisions
        for enemy in self.enemies[:]:
            enemy.update(scroll_speed)
            if self.player.rect.colliderect(enemy.rect):
                if self.player.take_damage() and self.player.lives <= 0:
                    self.trigger_game_over()
                    return
            if enemy.rect.right < -50:
                self.enemies.remove(enemy)

        # Update coins and check collection
        for coin in self.coins[:]:
            coin.update(scroll_speed)
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.total_coins += 1
                self.stage_coins += 1
                self.score += 25
            if coin.collected or coin.rect.right < -30:
                self.coins.remove(coin)

        # Stage completion check (distance OR target coins)
        if (
            self.stage_distance >= settings["target_distance"]
            or self.stage_coins >= settings["target_coins"]
        ):
            if self.stage >= 10:
                self.high_score = max(self.high_score, int(self.score))
                self.state = "WIN"
            else:
                self.state = "STAGE_COMPLETE"

    def trigger_game_over(self):
        """Update high score and switch to the Game Over screen."""
        self.high_score = max(self.high_score, int(self.score))
        self.state = "GAME_OVER"

    def draw_background(self):
        """Draw scrolling clouds, hills, and the ground."""
        self.screen.fill(SKY_BLUE)

        # Parallax clouds
        for i in range(4):
            cx = int((i * 240 - self.bg_scroll * 0.5) % (WIDTH + 120)) - 60
            cy = 60 + (i % 2) * 35
            pygame.draw.circle(self.screen, CLOUD_WHITE, (cx, cy), 22)
            pygame.draw.circle(self.screen, CLOUD_WHITE, (cx + 22, cy - 6), 26)
            pygame.draw.circle(self.screen, CLOUD_WHITE, (cx + 44, cy), 20)

        # Parallax hills
        for i in range(4):
            hx = int((i * 280 - self.bg_scroll) % (WIDTH + 200)) - 100
            pygame.draw.ellipse(self.screen, HILL_GREEN, (hx, GROUND_Y - 55, 190, 110))

        # Ground base
        pygame.draw.rect(self.screen, GROUND_BROWN, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.rect(self.screen, GROUND_GREEN, (0, GROUND_Y, WIDTH, 10))

    def draw_hud(self):
        """Draw score, coins, lives, and stage number at the top."""
        pygame.draw.rect(self.screen, HUD_BG, (0, 0, WIDTH, 38))
        hud_items = [
            f"Score: {int(self.score)}",
            f"Coins: {self.total_coins}",
            f"Lives: {self.player.lives}",
            f"Stage: {self.stage}/10",
        ]
        x_positions = [20, 210, 410, 620]
        for text, x in zip(hud_items, x_positions):
            surf = self.font_small.render(text, True, WHITE)
            self.screen.blit(surf, (x, 9))

    def draw_overlay(self, title, lines, title_color=WHITE):
        """Draw a centered semi-transparent overlay for menus and end screens."""
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 155))
        self.screen.blit(overlay, (0, 0))

        title_surf = self.font_large.render(title, True, title_color)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 55))
        self.screen.blit(title_surf, title_rect)

        for idx, line in enumerate(lines):
            line_surf = self.font_medium.render(line, True, WHITE)
            line_rect = line_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10 + idx * 36))
            self.screen.blit(line_surf, line_rect)

    def draw(self):
        """Render the current frame."""
        self.draw_background()

        for obs in self.obstacles:
            obs.draw(self.screen)
        for coin in self.coins:
            coin.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)

        self.player.draw(self.screen)
        self.draw_hud()

        if self.state == "MENU":
            self.draw_overlay(
                "MARIO RUN",
                ["Press ENTER to start", "SPACE / UP: Jump   |   P: Pause"],
                COIN_GOLD,
            )
        elif self.state == "PAUSED":
            self.draw_overlay("PAUSED", ["Press P to resume"])
        elif self.state == "STAGE_COMPLETE":
            self.draw_overlay(
                f"Stage {self.stage} Complete!",
                [f"Score: {int(self.score)}   |   Coins: {self.total_coins}", "Press ENTER or SPACE for Next Stage"],
                GROUND_GREEN,
            )
        elif self.state == "GAME_OVER":
            self.draw_overlay(
                "GAME OVER",
                [f"Final Score: {int(self.score)}   |   High Score: {self.high_score}", "Press R to restart"],
                PLAYER_RED,
            )
        elif self.state == "WIN":
            self.draw_overlay(
                "YOU WIN!",
                [f"Final Score: {int(self.score)}   |   High Score: {self.high_score}", "Press R to restart"],
                COIN_GOLD,
            )

        pygame.display.flip()

    def run(self):
        """Main 60 FPS game loop."""
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)


# -----------------------------------------------------------------------------
# 8. ENTRY POINT
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    game = Game()
    game.run()
