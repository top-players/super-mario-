"""
===============================================================================
MARIO RUN 3D - Endless Runner (Ursina Engine, Beginner-Friendly)
===============================================================================

HOW TO INSTALL URSINA & RUN THIS GAME:
1. Make sure you have Python 3.8+ installed.
2. Open your terminal / command prompt and install Ursina:
       pip install ursina
3. Run the game with:
       python mario_run_3d.py

CONTROLS:
- ENTER         : Start game
- A / D or ←/→  : Move left / right across the track
- SPACE         : Jump (hold longer for a higher jump!)
- S or ↓        : Duck / slide under floating blocks
- F or LeftClick: Shoot a glowing projectile forward
- P             : Pause / Resume
- R             : Restart after Game Over or Winning
===============================================================================
"""

import math
import random
from ursina import *

# -----------------------------------------------------------------------------
# 1. GLOBAL CONFIGURATION & DIFFICULTY SETTINGS (Easy to tweak!)
# -----------------------------------------------------------------------------
TRACK_HALF_WIDTH = 4.6       # Playable X range: -4.6 to +4.6
GRAVITY = 28.0               # Downward acceleration
RELEASE_GRAVITY_MULT = 2.3   # Extra gravity when SPACE is released early
JUMP_FORCE = 11.5            # Initial upward jump velocity
SHOT_COOLDOWN = 0.30         # Seconds between player shots
PLAYER_RANGE = 45.0          # Max distance a projectile travels
INVINCIBILITY_TIME = 1.5     # Seconds of blinking invincibility after a hit

# Min and max sizes (width_x, height_y, length_z) for random wooden blocks
BLOCK_SIZE_CONFIG = {
    "min_width": 1.2,
    "max_width": 3.4,
    "min_height": 1.0,
    "max_height": 2.4,
    "min_length": 1.2,
    "max_length": 5.5,
}

# Per-stage difficulty settings (Stages 1 to 10)
# Each stage lasts at least 120 seconds (2 minutes).
STAGE_SETTINGS = {
    1: {
        "duration": 120,
        "run_speed": 11.0,
        "spawn_interval": 1.55,
        "enemy_speed": 4.0,
        "tough_hp": 2,
        "floating_chance": 0.0,
        "enemy_shoot_chance": 0.0,
        "enemies": ["walker"],
        "sky_color": color.rgb(120, 195, 255),
        "ground_color": color.rgb(70, 175, 85),
    },
    2: {
        "duration": 120,
        "run_speed": 12.5,
        "spawn_interval": 1.40,
        "enemy_speed": 4.8,
        "tough_hp": 2,
        "floating_chance": 0.0,
        "enemy_shoot_chance": 0.0,
        "enemies": ["walker", "flyer"],
        "sky_color": color.rgb(100, 175, 245),
        "ground_color": color.rgb(95, 165, 70),
    },
    3: {
        "duration": 120,
        "run_speed": 14.0,
        "spawn_interval": 1.28,
        "enemy_speed": 5.5,
        "tough_hp": 2,
        "floating_chance": 0.45,
        "enemy_shoot_chance": 0.0,
        "enemies": ["walker", "flyer"],
        "sky_color": color.rgb(255, 190, 125),
        "ground_color": color.rgb(175, 145, 80),
    },
    4: {
        "duration": 120,
        "run_speed": 15.5,
        "spawn_interval": 1.18,
        "enemy_speed": 6.2,
        "tough_hp": 2,
        "floating_chance": 0.50,
        "enemy_shoot_chance": 0.0,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(235, 145, 145),
        "ground_color": color.rgb(145, 105, 85),
    },
    5: {
        "duration": 120,
        "run_speed": 17.0,
        "spawn_interval": 1.08,
        "enemy_speed": 7.0,
        "tough_hp": 3,
        "floating_chance": 0.55,
        "enemy_shoot_chance": 0.25,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(165, 145, 235),
        "ground_color": color.rgb(95, 115, 155),
    },
    6: {
        "duration": 120,
        "run_speed": 18.5,
        "spawn_interval": 0.98,
        "enemy_speed": 7.8,
        "tough_hp": 3,
        "floating_chance": 0.60,
        "enemy_shoot_chance": 0.35,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(110, 125, 200),
        "ground_color": color.rgb(75, 95, 125),
    },
    7: {
        "duration": 120,
        "run_speed": 20.0,
        "spawn_interval": 0.90,
        "enemy_speed": 8.5,
        "tough_hp": 3,
        "floating_chance": 0.65,
        "enemy_shoot_chance": 0.45,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(200, 110, 155),
        "ground_color": color.rgb(115, 75, 95),
    },
    8: {
        "duration": 120,
        "run_speed": 21.5,
        "spawn_interval": 0.82,
        "enemy_speed": 9.2,
        "tough_hp": 3,
        "floating_chance": 0.70,
        "enemy_shoot_chance": 0.55,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(90, 95, 150),
        "ground_color": color.rgb(70, 75, 95),
    },
    9: {
        "duration": 120,
        "run_speed": 23.0,
        "spawn_interval": 0.75,
        "enemy_speed": 10.0,
        "tough_hp": 4,
        "floating_chance": 0.75,
        "enemy_shoot_chance": 0.65,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(185, 85, 75),
        "ground_color": color.rgb(85, 55, 55),
    },
    10: {
        "duration": 120,
        "run_speed": 24.5,
        "spawn_interval": 0.68,
        "enemy_speed": 11.0,
        "tough_hp": 4,
        "floating_chance": 0.80,
        "enemy_shoot_chance": 0.75,
        "enemies": ["walker", "flyer", "tough"],
        "sky_color": color.rgb(45, 45, 75),
        "ground_color": color.rgb(65, 65, 85),
    },
}


# -----------------------------------------------------------------------------
# 2. EXPLOSION PARTICLE HELPER
# -----------------------------------------------------------------------------
class ExplosionParticle(Entity):
    """Small shrinking cube spawned when an enemy is destroyed."""

    def __init__(self, pos, particle_color):
        super().__init__(
            model="cube",
            color=particle_color,
            scale=0.35,
            position=pos,
        )
        self.vel = Vec3(
            random.uniform(-4, 4),
            random.uniform(2, 6),
            random.uniform(-4, 4),
        )
        self.life = 0.45

    def update(self):
        self.position += self.vel * time.dt
        self.vel.y -= 14 * time.dt
        self.scale -= Vec3(0.75, 0.75, 0.75) * time.dt
        self.life -= time.dt
        if self.life <= 0 or self.scale_x <= 0.02:
            destroy(self)


def spawn_explosion(pos, particle_color=color.orange, count=8):
    """Create a burst of shrinking cubes at the given 3D position."""
    for _ in range(count):
        ExplosionParticle(pos, particle_color)


# -----------------------------------------------------------------------------
# 3. PLAYER CLASS  # CHANGED
# -----------------------------------------------------------------------------
class Player(Entity):
    """3D runner character with lane/sideways movement, jump, duck, and lives."""

    def __init__(self):
        # Keep the same collision box (hitbox) size as before; visuals live under visual_root
        super().__init__(
            model=None,
            scale=(0.9, 1.6, 0.9),
            position=(0, 0.8, 0),
            collider="box",
        )
        self.vel_y = 0.0
        self.on_ground = True
        self.ducking = False
        self.lives = 3
        self.invincible_timer = 0.0
        self.shot_timer = 0.0
        self.rapid_fire_timer = 0.0
        self.has_shield = False
        self.run_anim_time = 0.0  # NEW
        self.shoot_anim_timer = 0.0  # NEW
        self.build_model()  # NEW

    def build_model(self):  # NEW
        """Build a human-like 3D character from primitive shapes under one parent."""
        self.visual_root = Entity(parent=self)

        # Torso (blue overalls) and contrasting gold scarf
        self.torso = Entity(
            parent=self.visual_root,
            model="cube",
            color=color.rgb(45, 95, 210),
            scale=(0.55, 0.60, 0.32),
            position=(0, 0.08, 0),
        )
        self.scarf = Entity(
            parent=self.torso,
            model="cube",
            color=color.gold,
            scale=(1.10, 0.22, 1.15),
            position=(0, 0.48, 0),
        )

        # Spherical head, simple eyes, and red cap
        self.head = Entity(
            parent=self.torso,
            model="sphere",
            color=color.rgb(255, 210, 165),
            scale=(0.82, 0.75, 1.40),
            position=(0, 0.92, 0),
        )
        Entity(parent=self.head, model="sphere", color=color.black, scale=0.14, position=(-0.20, 0.08, 0.44))
        Entity(parent=self.head, model="sphere", color=color.black, scale=0.14, position=(0.20, 0.08, 0.44))
        Entity(parent=self.head, model="cube", color=color.rgb(220, 35, 35), scale=(1.05, 0.35, 1.05), position=(0, 0.38, 0))
        Entity(parent=self.head, model="cube", color=color.rgb(220, 35, 35), scale=(0.95, 0.14, 0.55), position=(0, 0.24, 0.42))

        # Left and right arms (pivoted at shoulders) + small weapon on right arm
        self.left_arm_pivot = Entity(parent=self.torso, position=(-0.68, 0.38, 0))
        Entity(parent=self.left_arm_pivot, model="cube", color=color.rgb(220, 45, 45), scale=(0.30, 0.75, 0.55), position=(0, -0.35, 0))

        self.right_arm_pivot = Entity(parent=self.torso, position=(0.68, 0.38, 0))
        Entity(parent=self.right_arm_pivot, model="cube", color=color.rgb(220, 45, 45), scale=(0.30, 0.75, 0.55), position=(0, -0.35, 0))
        self.weapon = Entity(
            parent=self.right_arm_pivot,
            model="cube",
            color=color.dark_gray,
            scale=(0.22, 0.22, 0.85),
            position=(0, -0.72, 0.35),
        )

        # Left and right legs (pivoted at hips) + contrasting brown shoes
        self.left_leg_pivot = Entity(parent=self.visual_root, position=(-0.15, -0.22, 0))
        Entity(parent=self.left_leg_pivot, model="cube", color=color.rgb(35, 70, 165), scale=(0.22, 0.48, 0.24), position=(0, -0.24, 0))
        Entity(parent=self.left_leg_pivot, model="cube", color=color.rgb(110, 60, 25), scale=(0.24, 0.14, 0.34), position=(0, -0.48, 0.05))

        self.right_leg_pivot = Entity(parent=self.visual_root, position=(0.15, -0.22, 0))
        Entity(parent=self.right_leg_pivot, model="cube", color=color.rgb(35, 70, 165), scale=(0.22, 0.48, 0.24), position=(0, -0.24, 0))
        Entity(parent=self.right_leg_pivot, model="cube", color=color.rgb(110, 60, 25), scale=(0.24, 0.14, 0.34), position=(0, -0.48, 0.05))

    def animate(self, run_speed):  # NEW
        """Animate running, jumping, ducking, and shooting poses."""
        # Counter-scale visual_root so hitbox scale changes do not squash the model
        self.visual_root.scale = Vec3(1.0 / self.scale_x, 1.0 / self.scale_y, 1.0 / self.scale_z)
        self.run_anim_time += time.dt * run_speed * 1.1
        if self.shoot_anim_timer > 0:
            self.shoot_anim_timer = max(0.0, self.shoot_anim_timer - time.dt)

        if self.ducking:
            # Ducking / sliding pose
            self.torso.rotation_x = 35
            self.left_leg_pivot.rotation_x = 55
            self.right_leg_pivot.rotation_x = 55
            self.left_arm_pivot.rotation_x = 40
            self.right_arm_pivot.rotation_x = 40
            self.visual_root.y = -0.10
        elif not self.on_ground:
            # Tucked jumping pose
            self.torso.rotation_x = 10
            self.left_leg_pivot.rotation_x = -45
            self.right_leg_pivot.rotation_x = -45
            self.left_arm_pivot.rotation_x = -35
            self.right_arm_pivot.rotation_x = -35
            self.visual_root.y = 0.0
        else:
            # Running arm and leg swing
            swing = math.sin(self.run_anim_time) * 42
            self.torso.rotation_x = 8
            self.left_leg_pivot.rotation_x = swing
            self.right_leg_pivot.rotation_x = -swing
            self.left_arm_pivot.rotation_x = -swing
            self.right_arm_pivot.rotation_x = swing
            self.visual_root.y = abs(math.cos(self.run_anim_time)) * 0.05

        # Raise right arm holding the weapon while shooting
        if self.shoot_anim_timer > 0:
            self.right_arm_pivot.rotation_x = -85

    def reset_for_run(self):
        self.position = Vec3(0, 0.8, 0)
        self.scale = Vec3(0.9, 1.6, 0.9)
        self.vel_y = 0.0
        self.on_ground = True
        self.ducking = False
        self.lives = 3
        self.invincible_timer = 0.0
        self.shot_timer = 0.0
        self.rapid_fire_timer = 0.0
        self.has_shield = False
        self.run_anim_time = 0.0  # NEW
        self.shoot_anim_timer = 0.0  # NEW
        self.visible = True

    def start_jump(self):
        if self.on_ground and not self.ducking:
            self.vel_y = JUMP_FORCE
            self.on_ground = False

    def take_damage(self):
        """Handle getting hit; shield absorbs 1 hit, otherwise lose 1 life."""
        if self.invincible_timer > 0:
            return False
        if self.has_shield:
            self.has_shield = False
            self.invincible_timer = INVINCIBILITY_TIME * 0.6
            return False
        self.lives -= 1
        self.invincible_timer = INVINCIBILITY_TIME
        return True

    def update_player(self, run_speed):
        """Move forward, handle sideways input, jump/gravity, ducking, and timers."""
        # Timers
        if self.shot_timer > 0:
            self.shot_timer = max(0.0, self.shot_timer - time.dt)
        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer = max(0.0, self.rapid_fire_timer - time.dt)

        if self.invincible_timer > 0:
            self.invincible_timer -= time.dt
            # Blink effect during invincibility
            self.visible = int(self.invincible_timer * 14) % 2 == 0
        else:
            self.visible = True

        # Automatic forward running along +Z
        self.z += run_speed * time.dt

        # Sideways movement (A/D or Left/Right arrows)
        side_move = (
            (held_keys["d"] or held_keys["right arrow"])
            - (held_keys["a"] or held_keys["left arrow"])
        )
        self.x += side_move * 9.5 * time.dt
        self.x = clamp(self.x, -TRACK_HALF_WIDTH, TRACK_HALF_WIDTH)

        # Duck / slide (S or Down arrow) when on ground
        want_duck = bool(held_keys["s"] or held_keys["down arrow"])
        if want_duck and self.on_ground:
            if not self.ducking:
                self.ducking = True
                self.scale_y = 0.8
                self.y = 0.4
        else:
            if self.ducking:
                self.ducking = False
                self.scale_y = 1.6
                self.y = 0.8

        # Variable jump height & gravity
        if not self.on_ground:
            if self.vel_y > 0 and not held_keys["space"]:
                self.vel_y -= GRAVITY * RELEASE_GRAVITY_MULT * time.dt
            else:
                self.vel_y -= GRAVITY * time.dt

            self.y += self.vel_y * time.dt
            half_h = self.scale_y / 2
            if self.y <= half_h:
                self.y = half_h
                self.vel_y = 0.0
                self.on_ground = True

        self.animate(run_speed)  # NEW


# -----------------------------------------------------------------------------
# 4. BLOCK CLASS (Wooden Obstacles)
# -----------------------------------------------------------------------------
class Block(Entity):
    """Brown wooden obstacle block that cannot be destroyed by shooting."""

    def __init__(self, x, y, z, size_x, size_y, size_z):
        super().__init__(
            model="cube",
            color=color.rgb(139, 90, 43),
            scale=(size_x, size_y, size_z),
            position=(x, y, z),
            collider="box",
        )


# -----------------------------------------------------------------------------
# 5. ENEMY CLASS
# -----------------------------------------------------------------------------
class Enemy(Entity):
    """Enemies that can be shot for points or avoided."""

    def __init__(self, kind, x, z, speed, hp=1):
        self.kind = kind
        self.speed = speed
        self.hp = hp
        self.max_hp = hp
        self.bob_phase = random.uniform(0, math.pi * 2)
        self.shoot_cooldown = random.uniform(1.2, 2.5)

        if kind == "walker":
            y = 0.65
            col = color.rgb(165, 65, 45)
            scl = (1.1, 1.3, 1.1)
        elif kind == "flyer":
            y = random.uniform(1.8, 3.2)
            col = color.rgb(170, 60, 210)
            scl = (1.2, 0.9, 1.2)
        else:  # "tough"
            y = 0.9
            col = color.rgb(55, 55, 70)
            scl = (1.5, 1.8, 1.5)

        super().__init__(
            model="cube",
            color=col,
            scale=scl,
            position=(x, y, z),
            collider="box",
        )
        self.base_x = x
        self.base_y = y

        # Small health bar above multi-HP enemies
        self.hp_bg = None
        self.hp_bar = None
        if self.max_hp > 1:
            self.hp_bg = Entity(
                parent=self,
                model="cube",
                color=color.dark_gray,
                scale=(1.2, 0.14, 0.14),
                position=(0, 0.85, 0),
            )
            self.hp_bar = Entity(
                parent=self,
                model="cube",
                color=color.lime,
                scale=(1.15, 0.12, 0.16),
                position=(0, 0.85, 0),
            )

    def take_hit(self):
        """Reduce HP by 1 and update health bar. Returns True if destroyed."""
        self.hp -= 1
        if self.hp_bar is not None:
            ratio = max(0.0, self.hp / self.max_hp)
            self.hp_bar.scale_x = 1.15 * ratio
            self.hp_bar.color = color.red if ratio <= 0.4 else color.lime
        return self.hp <= 0

    def update_enemy(self):
        """Move toward the player; flyers also weave side-to-side."""
        self.z -= self.speed * time.dt
        if self.kind == "flyer":
            self.bob_phase += 2.6 * time.dt
            self.x = clamp(self.base_x + math.sin(self.bob_phase) * 2.0, -TRACK_HALF_WIDTH, TRACK_HALF_WIDTH)
            self.y = self.base_y + math.sin(self.bob_phase * 1.4) * 0.35


# -----------------------------------------------------------------------------
# 6. PROJECTILE CLASS
# -----------------------------------------------------------------------------
class Projectile(Entity):
    """Glowing sphere fired by the player (forward) or enemies (backward)."""

    def __init__(self, pos, direction_z, speed, from_enemy=False):
        self.from_enemy = from_enemy
        self.speed = speed
        self.direction_z = direction_z
        self.distance_traveled = 0.0

        super().__init__(
            model="sphere",
            color=color.red if from_enemy else color.yellow,
            scale=0.35 if from_enemy else 0.4,
            position=pos,
            collider="box",
        )

    def update_projectile(self):
        step = self.speed * time.dt
        self.z += self.direction_z * step
        self.distance_traveled += step


# -----------------------------------------------------------------------------
# 7. COIN & POWER-UP CLASS
# -----------------------------------------------------------------------------
class Coin(Entity):
    """Spinning golden coin or temporary power-up orb."""

    def __init__(self, x, y, z, powerup=None):
        self.powerup = powerup  # None, "shield", or "rapid_fire"
        if powerup == "shield":
            col = color.cyan
            mdl = "sphere"
            scl = (0.65, 0.65, 0.65)
        elif powerup == "rapid_fire":
            col = color.orange
            mdl = "sphere"
            scl = (0.65, 0.65, 0.65)
        else:
            col = color.gold
            mdl = "cylinder"
            scl = (0.6, 0.15, 0.6)

        super().__init__(
            model=mdl,
            color=col,
            scale=scl,
            position=(x, y, z),
            rotation=(90, 0, 0) if powerup is None else (0, 0, 0),
            collider="box",
        )

    def update_coin(self):
        self.rotation_y += 160 * time.dt


# -----------------------------------------------------------------------------
# 8. GAME MANAGER CLASS
# -----------------------------------------------------------------------------
class Game:
    """Controls the game loop, track recycling, spawning, HUD, and screens."""

    def __init__(self):
        self.state = "MENU"  # MENU, PLAYING, PAUSED, STAGE_COMPLETE, GAME_OVER, WIN
        self.stage = 1
        self.score = 0
        self.high_score = 0
        self.coins_collected = 0
        self.stage_coins = 0
        self.stage_kills = 0
        self.stage_timer = 120.0
        self.stage_complete_wait = 0.0
        self.spawn_timer = 0.0

        self.sky = Sky(color=STAGE_SETTINGS[1]["sky_color"])
        window.color = STAGE_SETTINGS[1]["sky_color"]

        self.player = Player()
        self.blocks = []
        self.enemies = []
        self.projectiles = []
        self.coins = []

        # Repeating track segments so the road never runs out
        self.track_segments = []
        for i in range(6):
            seg = Entity(
                model="cube",
                color=STAGE_SETTINGS[1]["ground_color"],
                scale=(12, 0.4, 30),
                position=(0, -0.2, i * 30 - 15),
            )
            self.track_segments.append(seg)

        self.create_hud()
        self.create_overlays()
        self.show_menu()

    def create_hud(self):
        self.hud_score = Text(text="Score: 0", position=(-0.85, 0.46), scale=1.2, color=color.white)
        self.hud_coins = Text(text="Coins: 0", position=(-0.55, 0.46), scale=1.2, color=color.gold)
        self.hud_lives = Text(text="Lives: 3", position=(-0.25, 0.46), scale=1.2, color=color.red)
        self.hud_stage = Text(text="Stage: 1/10", position=(0.05, 0.46), scale=1.2, color=color.white)
        self.hud_timer = Text(text="Time: 120s", position=(0.35, 0.46), scale=1.2, color=color.cyan)
        self.hud_ammo = Text(text="Shot: READY", position=(0.62, 0.46), scale=1.1, color=color.lime)

    def create_overlays(self):
        self.overlay_bg = Entity(
            parent=camera.ui,
            model="quad",
            color=color.rgba(0, 0, 0, 175),
            scale=(2, 2),
            z=0.1,
        )
        self.overlay_title = Text(
            text="", position=(0, 0.16), origin=(0, 0), scale=2.5, color=color.gold, z=-0.1
        )
        self.overlay_body = Text(
            text="", position=(0, -0.05), origin=(0, 0), scale=1.3, color=color.white, z=-0.1
        )

    def set_overlay(self, visible, title="", body="", title_color=color.gold):
        self.overlay_bg.enabled = visible
        self.overlay_title.enabled = visible
        self.overlay_body.enabled = visible
        self.overlay_title.text = title
        self.overlay_title.color = title_color
        self.overlay_body.text = body

    def show_menu(self):
        self.state = "MENU"
        self.set_overlay(
            True,
            "MARIO RUN 3D",
            "Press ENTER to start\n\nA/D or Arrows: Move  |  SPACE: Jump  |  S/Down: Duck\nF or Left Click: Shoot  |  P: Pause",
            color.gold,
        )

    def start_new_game(self):
        self.score = 0
        self.coins_collected = 0
        self.player.reset_for_run()
        self.load_stage(1)
        self.state = "PLAYING"
        self.set_overlay(False)

    def clear_world_objects(self):
        for group in (self.blocks, self.enemies, self.projectiles, self.coins):
            for obj in group:
                destroy(obj)
            group.clear()

    def load_stage(self, stage_num):
        self.stage = stage_num
        settings = STAGE_SETTINGS[self.stage]
        self.stage_timer = float(settings["duration"])
        self.stage_coins = 0
        self.stage_kills = 0
        self.spawn_timer = 1.0
        self.clear_world_objects()

        self.sky.color = settings["sky_color"]
        window.color = settings["sky_color"]
        for seg in self.track_segments:
            seg.color = settings["ground_color"]

    def spawn_wave(self, settings):
        """Spawn wooden blocks, enemies, and coin lines ahead of the player."""
        spawn_z = self.player.z + 65.0

        # 1. Spawn 1 or 2 wooden blocks while leaving at least one open path
        num_blocks = 1 if self.stage < 4 else random.choice([1, 2])
        used_x = []
        for _ in range(num_blocks):
            w = random.uniform(BLOCK_SIZE_CONFIG["min_width"], BLOCK_SIZE_CONFIG["max_width"])
            h = random.uniform(BLOCK_SIZE_CONFIG["min_height"], BLOCK_SIZE_CONFIG["max_height"])
            d = random.uniform(BLOCK_SIZE_CONFIG["min_length"], BLOCK_SIZE_CONFIG["max_length"])

            # Floating blocks appear starting in Stage 3
            if random.random() < settings["floating_chance"]:
                y = random.choice([1.65, 2.55])  # Mid-height (duckable) or high
            else:
                y = h / 2.0  # Sitting on the ground

            # Pick an X position that doesn't completely wall off the track
            x = random.uniform(-TRACK_HALF_WIDTH + w / 2, TRACK_HALF_WIDTH - w / 2)
            if used_x and abs(x - used_x[0]) < 2.2:
                continue
            used_x.append(x)
            self.blocks.append(Block(x, y, spawn_z, w, h, d))

        # 2. Spawn an enemy
        enemy_kind = random.choice(settings["enemies"])
        ex = random.uniform(-TRACK_HALF_WIDTH + 0.8, TRACK_HALF_WIDTH - 0.8)
        hp = settings["tough_hp"] if enemy_kind == "tough" else 1
        self.enemies.append(Enemy(enemy_kind, ex, spawn_z + 6.0, settings["enemy_speed"], hp=hp))

        # 3. Spawn a line or arc of coins (or occasional power-up)
        if random.random() < 0.75:
            coin_x = random.uniform(-TRACK_HALF_WIDTH + 1.0, TRACK_HALF_WIDTH - 1.0)
            arc = random.random() < 0.4
            for i in range(4):
                cy = 0.7 + (math.sin(i / 3 * math.pi) * 1.5 if arc else 0.0)
                self.coins.append(Coin(coin_x, cy, spawn_z + 10.0 + i * 2.2))
        elif random.random() < 0.2:
            pwr = random.choice(["shield", "rapid_fire"])
            self.coins.append(Coin(random.uniform(-3, 3), 0.9, spawn_z + 12.0, powerup=pwr))

    def handle_input(self, key):
        if key == "enter" and self.state == "MENU":
            self.start_new_game()
        elif key == "p" and self.state == "PLAYING":
            self.state = "PAUSED"
            self.set_overlay(True, "PAUSED", "Press P to resume", color.white)
        elif key == "p" and self.state == "PAUSED":
            self.state = "PLAYING"
            self.set_overlay(False)
        elif key == "r" and self.state in ("GAME_OVER", "WIN"):
            self.start_new_game()
        elif self.state == "PLAYING":
            if key == "space":
                self.player.start_jump()
            elif key in ("f", "left mouse down"):
                self.try_shoot()

    def try_shoot(self):
        cooldown = 0.12 if self.player.rapid_fire_timer > 0 else SHOT_COOLDOWN
        if self.player.shot_timer <= 0:
            self.player.shot_timer = cooldown
            self.player.shoot_anim_timer = 0.25  # NEW
            proj_pos = self.player.position + Vec3(0, 0.15, 0.9)
            self.projectiles.append(Projectile(proj_pos, direction_z=1, speed=36.0, from_enemy=False))

    def update_camera(self):
        camera.position = Vec3(self.player.x * 0.45, 5.2, self.player.z - 13.5)
        camera.look_at(Vec3(self.player.x * 0.45, 1.4, self.player.z + 12.0))

    def update_track(self):
        for seg in self.track_segments:
            if seg.z < self.player.z - 30:
                seg.z += 30 * len(self.track_segments)

    def update(self):
        if self.state == "STAGE_COMPLETE":
            self.stage_complete_wait -= time.dt
            if self.stage_complete_wait <= 0:
                self.load_stage(self.stage + 1)
                self.state = "PLAYING"
                self.set_overlay(False)
            return

        if self.state != "PLAYING":
            return

        settings = STAGE_SETTINGS[self.stage]
        self.player.update_player(settings["run_speed"])
        self.update_camera()
        self.update_track()

        # Stage timer & passive score
        self.stage_timer -= time.dt
        self.score += 10 * time.dt

        # Spawning waves
        self.spawn_timer -= time.dt
        if self.spawn_timer <= 0:
            self.spawn_wave(settings)
            self.spawn_timer = settings["spawn_interval"]

        # Update projectiles & check hits
        for proj in self.projectiles[:]:
            proj.update_projectile()
            if proj.distance_traveled > PLAYER_RANGE or proj.z < self.player.z - 15:
                self.projectiles.remove(proj)
                destroy(proj)
                continue

            if proj.from_enemy:
                if proj.intersects(self.player).hit:
                    self.projectiles.remove(proj)
                    destroy(proj)
                    if self.player.take_damage() and self.player.lives <= 0:
                        self.trigger_game_over()
                        return
            else:
                hit_something = False
                for blk in self.blocks:
                    if proj.intersects(blk).hit:
                        hit_something = True
                        break
                if not hit_something:
                    for enemy in self.enemies[:]:
                        if proj.intersects(enemy).hit:
                            hit_something = True
                            if enemy.take_hit():
                                spawn_explosion(enemy.position, enemy.color)
                                self.enemies.remove(enemy)
                                destroy(enemy)
                                self.score += 50 * enemy.max_hp
                                self.stage_kills += 1
                            break
                if hit_something:
                    self.projectiles.remove(proj)
                    destroy(proj)

        # Update blocks & player collision
        for blk in self.blocks[:]:
            if blk.z + blk.scale_z / 2 < self.player.z - 12:
                self.blocks.remove(blk)
                destroy(blk)
                continue
            if self.player.intersects(blk).hit:
                if self.player.take_damage() and self.player.lives <= 0:
                    self.trigger_game_over()
                    return

        # Update enemies, enemy shooting, and player collision
        for enemy in self.enemies[:]:
            enemy.update_enemy()
            if enemy.z < self.player.z - 12:
                self.enemies.remove(enemy)
                destroy(enemy)
                continue

            # Later stages: enemies shoot slow red projectiles back
            if settings["enemy_shoot_chance"] > 0 and enemy.z > self.player.z + 8:
                enemy.shoot_cooldown -= time.dt
                if enemy.shoot_cooldown <= 0:
                    enemy.shoot_cooldown = random.uniform(1.8, 3.2)
                    if random.random() < settings["enemy_shoot_chance"]:
                        epos = enemy.position + Vec3(0, 0, -1.0)
                        self.projectiles.append(Projectile(epos, direction_z=-1, speed=12.0, from_enemy=True))

            if self.player.intersects(enemy).hit:
                if self.player.take_damage() and self.player.lives <= 0:
                    self.trigger_game_over()
                    return

        # Update coins & collection
        for coin in self.coins[:]:
            coin.update_coin()
            if coin.z < self.player.z - 12:
                self.coins.remove(coin)
                destroy(coin)
                continue
            if self.player.intersects(coin).hit:
                if coin.powerup == "shield":
                    self.player.has_shield = True
                elif coin.powerup == "rapid_fire":
                    self.player.rapid_fire_timer = 6.0
                else:
                    self.coins_collected += 1
                    self.stage_coins += 1
                    self.score += 25
                self.coins.remove(coin)
                destroy(coin)

        # Update HUD
        self.hud_score.text = f"Score: {int(self.score)}"
        self.hud_coins.text = f"Coins: {self.coins_collected}"
        shield_tag = " [SHIELD]" if self.player.has_shield else ""
        self.hud_lives.text = f"Lives: {self.player.lives}{shield_tag}"
        self.hud_stage.text = f"Stage: {self.stage}/10"
        self.hud_timer.text = f"Time: {max(0, int(self.stage_timer))}s"
        if self.player.shot_timer <= 0:
            self.hud_ammo.text = "Shot: RAPID!" if self.player.rapid_fire_timer > 0 else "Shot: READY"
            self.hud_ammo.color = color.orange if self.player.rapid_fire_timer > 0 else color.lime
        else:
            self.hud_ammo.text = f"Shot: {self.player.shot_timer:.1f}s"
            self.hud_ammo.color = color.yellow

        # Check stage completion
        if self.stage_timer <= 0:
            if self.stage >= 10:
                self.high_score = max(self.high_score, int(self.score))
                self.state = "WIN"
                self.set_overlay(
                    True,
                    "YOU WIN!",
                    f"Final Score: {int(self.score)}  |  High Score: {self.high_score}\nPress R to restart",
                    color.gold,
                )
            else:
                self.state = "STAGE_COMPLETE"
                self.stage_complete_wait = 3.5
                self.set_overlay(
                    True,
                    f"Stage {self.stage} Complete!",
                    f"Score: {int(self.score)}  |  Stage Coins: {self.stage_coins}  |  Enemies Shot: {self.stage_kills}\nStarting Stage {self.stage + 1}...",
                    color.lime,
                )

    def trigger_game_over(self):
        self.high_score = max(self.high_score, int(self.score))
        self.state = "GAME_OVER"
        self.set_overlay(
            True,
            "GAME OVER",
            f"Final Score: {int(self.score)}  |  High Score: {self.high_score}\nPress R to restart",
            color.red,
        )


# -----------------------------------------------------------------------------
# 9. URSINA APP ENTRY POINT
# -----------------------------------------------------------------------------
app = Ursina(title="Mario Run 3D - Ursina")
game = Game()


def update():
    game.update()


def input(key):
    game.handle_input(key)


app.run()
