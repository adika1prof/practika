# Полный листинг исходного кода

## main.py
```python
"""Entry point for Adio game."""

from game import Game


if __name__ == "__main__":
    Game().run()

```

## settings.py
```python
"""Game constants for Adio game."""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
IMAGE_DIR = ASSETS_DIR / "images"
DOCS_DIR = BASE_DIR / "docs"
SCREENSHOT_DIR = DOCS_DIR / "screenshots"
DIAGRAM_DIR = DOCS_DIR / "diagrams"

# Window
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
TITLE = "Adio game"
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (82, 88, 94)
DARK_GRAY = (26, 29, 32)
BATMAN_YELLOW = (248, 201, 24)
JOKER_GREEN = (75, 205, 45)
JOKER_PURPLE = (118, 53, 161)
RED = (225, 55, 55)
CYAN = (85, 210, 255)
ORANGE = (242, 123, 46)
BRICK = (186, 83, 45)
BRICK_DARK = (92, 46, 35)
SKY_DARK = (8, 14, 28)
HUD_BG = (13, 17, 24)

# Platform physics
GRAVITY = 0.78
JUMP_FORCE = -16.5
MAX_FALL_SPEED = 18
GROUND_Y = 500

# Player
PLAYER_SIZE = (82, 110)
PLAYER_START = (140, GROUND_Y)
PLAYER_SPEED = 5.6
PLAYER_MAX_HP = 5
PLAYER_INVINCIBLE_MS = 950
PLAYER_FLASH_MS = 110

# Joker
JOKER_SIZE = (94, 118)
JOKER_START = (800, GROUND_Y)
JOKER_MAX_HP = 5
JOKER_HIT_FLASH_MS = 180
JOKER_SHOOT_BASE_COOLDOWN = 1400
JOKER_SHOOT_MIN_COOLDOWN = 560
JOKER_SHOOT_STEP = 170
JOKER_AIM_RANDOM_Y = 95
JOKER_GUN_POSE_MS = 260

# Projectiles
BATARANG_SIZE = (52, 40)
BATARANG_SPEED = 12
BATARANG_COOLDOWN_MS = 430
BATARANG_ROTATION_STEP = 22
BULLET_SIZE = (24, 9)
BULLET_SPEED_BASE = 6.2
BULLET_SPEED_STEP = 0.65
BULLET_COLOR = (230, 230, 82)
BULLET_OUTLINE = (80, 58, 16)

# World and platform geometry
GROUND_RECT = (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y)
LEFT_PLATFORM_RECT = (90, 392, 220, 28)
MIDDLE_PLATFORM_RECT = (374, 334, 215, 28)
RIGHT_PLATFORM_RECT = (640, 286, 210, 28)
PLATFORM_RECTS = (GROUND_RECT, LEFT_PLATFORM_RECT, MIDDLE_PLATFORM_RECT, RIGHT_PLATFORM_RECT)
BRICK_TILE = 24
BACKGROUND_SCROLL_SPEED = 0.35

# UI
FONT_NAME = "Arial"
TITLE_FONT_SIZE = 54
MENU_FONT_SIZE = 28
HUD_FONT_SIZE = 24
SMALL_FONT_SIZE = 18
HP_BLOCK_SIZE = 22
HP_BLOCK_GAP = 6
HUD_PADDING = 14

# Scoring
SCORE_HIT_JOKER = 100
SCORE_DESTROY_BULLET = 20
SCORE_DODGE_BULLET = 10
SCORE_SURVIVE_TICK_MS = 1000
SCORE_SURVIVE = 5

# Effects
PARTICLE_MIN_SIZE = 3
PARTICLE_MAX_SIZE = 8
PARTICLE_LIFETIME = 26
PARTICLE_COUNT_HIT = 18
PARTICLE_COUNT_DAMAGE = 14
```

## game.py
```python
"""Main game controller for Adio game."""

import pygame

from assets import load_background, load_sprite
from effects import spawn_particles
from joker import Joker
from player import Player
from settings import (
    BATARANG_SIZE,
    BATMAN_YELLOW,
    BACKGROUND_SCROLL_SPEED,
    CYAN,
    FPS,
    IMAGE_DIR,
    JOKER_MAX_HP,
    JOKER_SIZE,
    JOKER_START,
    ORANGE,
    PARTICLE_COUNT_DAMAGE,
    PARTICLE_COUNT_HIT,
    PLAYER_MAX_HP,
    PLAYER_SIZE,
    PLAYER_START,
    SCORE_DESTROY_BULLET,
    SCORE_DODGE_BULLET,
    SCORE_HIT_JOKER,
    SCORE_SURVIVE,
    SCORE_SURVIVE_TICK_MS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TITLE,
)
from ui import UI
from world import create_platforms


class Game:
    """Owns the Pygame window, state machine, sprites, and game loop."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.running = True
        self.state = "menu"
        self.background_x = 0
        self.load_assets()
        self.new_game()

    def load_assets(self):
        """Load all image assets before a round starts."""
        self.background = load_background(IMAGE_DIR / "background.png", (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.batman_image = load_sprite(IMAGE_DIR / "batman.jpeg", PLAYER_SIZE)
        self.joker_idle = load_sprite(IMAGE_DIR / "joker_idle.jpg", JOKER_SIZE)
        self.joker_gun = load_sprite(IMAGE_DIR / "joker_gun.jpg", JOKER_SIZE)
        self.batarang_image = load_sprite(IMAGE_DIR / "batarang.png", BATARANG_SIZE)

    def new_game(self):
        """Reset all mutable state for a fresh battle."""
        self.platforms = create_platforms()
        self.batarangs = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        self.player = Player(self.batman_image, self.batarang_image, PLAYER_START)
        self.joker = Joker(self.joker_idle, self.joker_gun, JOKER_START)
        self.score = 0
        self.started_at = pygame.time.get_ticks()
        self.last_survival_score = self.started_at

    def handle_events(self):
        """Route keyboard and quit events based on the current state."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key):
        """Handle key presses for menus, jumping, shooting, and exit."""
        if key == pygame.K_ESCAPE:
            self.running = False
        elif self.state == "menu" and key == pygame.K_RETURN:
            self.state = "playing"
            self.new_game()
        elif self.state in ("game_over", "victory") and key == pygame.K_RETURN:
            self.state = "playing"
            self.new_game()
        elif self.state == "playing" and key == pygame.K_SPACE:
            self.player.jump()
        elif self.state == "playing" and key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
            shot = self.player.shoot(pygame.time.get_ticks())
            if shot:
                self.batarangs.add(shot)

    def update(self):
        """Update gameplay objects only during the active battle."""
        if self.state != "playing":
            return
        now = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.platforms)
        self.joker.update(now)
        self._joker_attack(now)
        self.batarangs.update()
        self.bullets.update()
        self.particles.update()
        self._check_collisions(now)
        self._update_survival_score(now)

    def _joker_attack(self, now):
        """Ask Joker to spawn bullets with difficulty based on missing HP."""
        bullet = self.joker.maybe_shoot(now, self.player.rect)
        if bullet:
            self.bullets.add(bullet)

    def _check_collisions(self, now):
        """Resolve projectile hits and victory/defeat state transitions."""
        self._batarang_vs_bullets()
        self._batarang_vs_joker(now)
        self._bullets_vs_player(now)
        if self.joker.hp <= 0:
            self.state = "victory"
        elif self.player.hp <= 0:
            self.state = "game_over"

    def _batarang_vs_bullets(self):
        """Let Batman destroy Joker bullets with a batarang."""
        hits = pygame.sprite.groupcollide(self.batarangs, self.bullets, True, True)
        for batarang in hits:
            self.score += SCORE_DESTROY_BULLET
            spawn_particles(self.particles, batarang.rect.center, CYAN, PARTICLE_COUNT_DAMAGE)

    def _batarang_vs_joker(self, now):
        """Damage Joker when a batarang mask touches his sprite mask."""
        hits = pygame.sprite.spritecollide(self.joker, self.batarangs, True, pygame.sprite.collide_mask)
        for hit in hits:
            self.joker.take_damage(now)
            self.score += SCORE_HIT_JOKER
            spawn_particles(self.particles, hit.rect.center, BATMAN_YELLOW, PARTICLE_COUNT_HIT)

    def _bullets_vs_player(self, now):
        """Damage Batman on bullet collision and reward clean dodges."""
        for bullet in list(self.bullets):
            if bullet.rect.right < self.player.rect.left and not bullet.was_dodged:
                bullet.was_dodged = True
                self.score += SCORE_DODGE_BULLET
            if bullet.rect.colliderect(self.player.rect):
                bullet.kill()
                if self.player.take_damage(now):
                    spawn_particles(self.particles, self.player.rect.center, ORANGE, PARTICLE_COUNT_DAMAGE)

    def _update_survival_score(self, now):
        """Add small points every second so long fights still progress."""
        if now - self.last_survival_score >= SCORE_SURVIVE_TICK_MS:
            self.last_survival_score = now
            self.score += SCORE_SURVIVE

    def draw(self):
        """Render background, sprites, UI, and state overlays."""
        self._draw_background()
        self.platforms.draw(self.screen)
        self.batarangs.draw(self.screen)
        self.bullets.draw(self.screen)
        self.joker.draw(self.screen, pygame.time.get_ticks())
        self.player.draw(self.screen, pygame.time.get_ticks())
        self.particles.draw(self.screen)
        self._draw_overlay()
        pygame.display.flip()

    def _draw_background(self):
        """Draw a slow scrolling background for visual polish."""
        self.background_x = (self.background_x - BACKGROUND_SCROLL_SPEED) % SCREEN_WIDTH
        x = int(self.background_x)
        self.screen.blit(self.background, (x - SCREEN_WIDTH, 0))
        self.screen.blit(self.background, (x, 0))

    def _draw_overlay(self):
        """Draw menu, HUD, victory, or Game Over overlay."""
        seconds = (pygame.time.get_ticks() - self.started_at) // 1000
        if self.state == "playing":
            self.ui.draw_hud(self.screen, self.player.hp, self.joker.hp, self.score, seconds)
        elif self.state == "menu":
            self.ui.draw_menu(self.screen)
        elif self.state == "game_over":
            self.ui.draw_hud(self.screen, 0, self.joker.hp, self.score, seconds)
            self.ui.draw_end(self.screen, False, self.score)
        elif self.state == "victory":
            self.ui.draw_hud(self.screen, self.player.hp, 0, self.score, seconds)
            self.ui.draw_end(self.screen, True, self.score)

    def run(self):
        """Run the Events -> Update -> Draw loop until the window closes."""
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
        pygame.quit()

```

## player.py
```python
"""Batman player sprite."""

import pygame

from projectiles import Batarang
from settings import (
    BATARANG_COOLDOWN_MS,
    GRAVITY,
    JUMP_FORCE,
    MAX_FALL_SPEED,
    PLAYER_FLASH_MS,
    PLAYER_INVINCIBLE_MS,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
)


class Player(pygame.sprite.Sprite):
    """Controllable Batman with movement, jump, HP, and batarang attack."""

    def __init__(self, image, batarang_image, start_pos):
        super().__init__()
        self.image = image
        self.base_image = image
        self.rect = self.image.get_rect(midbottom=start_pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.batarang_image = batarang_image
        self.velocity_y = 0
        self.on_ground = False
        self.hp = PLAYER_MAX_HP
        self.last_shot_time = -BATARANG_COOLDOWN_MS
        self.last_damage_time = -PLAYER_INVINCIBLE_MS

    def handle_input(self, keys):
        """Move horizontally with A/D while staying inside the screen."""
        dx = 0
        if keys[pygame.K_a]:
            dx -= PLAYER_SPEED
        if keys[pygame.K_d]:
            dx += PLAYER_SPEED
        self.rect.x += dx

    def jump(self):
        """Start a jump when Batman is standing on a platform."""
        if self.on_ground:
            self.velocity_y = JUMP_FORCE
            self.on_ground = False

    def shoot(self, now):
        """Return a new batarang if the attack cooldown is ready."""
        if now - self.last_shot_time < BATARANG_COOLDOWN_MS:
            return None
        self.last_shot_time = now
        return Batarang(self.batarang_image, self.rect.right - 8, self.rect.centery - 10)

    def take_damage(self, now):
        """Apply damage only when invincibility frames are over."""
        if now - self.last_damage_time < PLAYER_INVINCIBLE_MS:
            return False
        self.last_damage_time = now
        self.hp = max(0, self.hp - 1)
        return True

    def update(self, keys, platforms):
        """Apply input, gravity, and platform collision."""
        self.handle_input(keys)
        self._keep_in_bounds()
        self._apply_gravity()
        self._resolve_platforms(platforms)

    def _keep_in_bounds(self):
        """Prevent Batman from leaving the playable window."""
        screen = pygame.display.get_surface().get_rect()
        if self.rect.left < screen.left:
            self.rect.left = screen.left
        if self.rect.right > screen.right:
            self.rect.right = screen.right

    def _apply_gravity(self):
        """Advance vertical velocity with a falling speed cap."""
        self.velocity_y = min(MAX_FALL_SPEED, self.velocity_y + GRAVITY)
        self.rect.y += self.velocity_y
        self.on_ground = False

    def _resolve_platforms(self, platforms):
        """Land on platform tops when falling from above."""
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for platform in hits:
            falling = self.velocity_y >= 0
            previous_bottom = self.rect.bottom - self.velocity_y
            landed_from_above = previous_bottom <= platform.rect.top + abs(self.velocity_y)
            if falling and landed_from_above:
                self.rect.bottom = platform.rect.top
                self.velocity_y = 0
                self.on_ground = True

    def draw(self, surface, now):
        """Draw Batman with a blink effect after taking damage."""
        invincible = now - self.last_damage_time < PLAYER_INVINCIBLE_MS
        flashing = invincible and (now // PLAYER_FLASH_MS) % 2 == 0
        if not flashing:
            surface.blit(self.image, self.rect)

```

## joker.py
```python
"""Joker enemy sprite."""

import random

import pygame

from projectiles import JokerBullet
from settings import (
    BULLET_SPEED_BASE,
    BULLET_SPEED_STEP,
    JOKER_AIM_RANDOM_Y,
    JOKER_GUN_POSE_MS,
    JOKER_HIT_FLASH_MS,
    JOKER_MAX_HP,
    JOKER_SHOOT_BASE_COOLDOWN,
    JOKER_SHOOT_MIN_COOLDOWN,
    JOKER_SHOOT_STEP,
)


class Joker(pygame.sprite.Sprite):
    """Boss enemy that shoots at Batman and loses HP from batarangs."""

    def __init__(self, idle_image, gun_image, start_pos):
        super().__init__()
        self.idle_image = idle_image
        self.gun_image = gun_image
        self.image = idle_image
        self.rect = self.image.get_rect(midbottom=start_pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.hp = JOKER_MAX_HP
        self.last_shot_time = 0
        self.last_hit_time = -JOKER_HIT_FLASH_MS
        self.gun_pose_until = 0

    def take_damage(self, now):
        """Remove one HP and remember the hit time for a flash effect."""
        self.hp = max(0, self.hp - 1)
        self.last_hit_time = now

    def maybe_shoot(self, now, target_rect):
        """Create a bullet when Joker's current cooldown has passed."""
        cooldown = self.current_cooldown()
        if now - self.last_shot_time < cooldown:
            return None
        self.last_shot_time = now
        self.gun_pose_until = now + JOKER_GUN_POSE_MS
        y = target_rect.centery + random.randint(-JOKER_AIM_RANDOM_Y, JOKER_AIM_RANDOM_Y)
        speed = BULLET_SPEED_BASE + self.damage_taken() * BULLET_SPEED_STEP
        return JokerBullet(self.rect.left + 10, y, speed)

    def current_cooldown(self):
        """Shorten the firing delay as Joker loses HP."""
        cooldown = JOKER_SHOOT_BASE_COOLDOWN - self.damage_taken() * JOKER_SHOOT_STEP
        return max(JOKER_SHOOT_MIN_COOLDOWN, cooldown)

    def damage_taken(self):
        """Return how many successful hits Batman has landed."""
        return JOKER_MAX_HP - self.hp

    def update(self, now):
        """Swap between idle and gun images."""
        self.image = self.gun_image if now < self.gun_pose_until else self.idle_image
        self.mask = pygame.mask.from_surface(self.image)

    def draw(self, surface, now):
        """Draw Joker with a short colored flash after damage."""
        surface.blit(self.image, self.rect)
        if now - self.last_hit_time < JOKER_HIT_FLASH_MS:
            overlay = self.image.copy()
            overlay.fill((255, 255, 255, 90), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(overlay, self.rect)

```

## projectiles.py
```python
"""Projectile sprites for Batman and Joker."""

import pygame

from settings import (
    BATARANG_ROTATION_STEP,
    BATARANG_SPEED,
    BULLET_COLOR,
    BULLET_OUTLINE,
    BULLET_SIZE,
    SCREEN_WIDTH,
)


class Batarang(pygame.sprite.Sprite):
    """Batman projectile that flies to the right and can hit Joker."""

    def __init__(self, image, x, y):
        super().__init__()
        self.base_image = image
        self.image = image
        self.rect = self.image.get_rect(midleft=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.rotation = 0

    def update(self):
        """Move forward and rotate for a simple throwing animation."""
        center = self.rect.center
        self.rect.x += BATARANG_SPEED
        self.rotation = (self.rotation + BATARANG_ROTATION_STEP) % 360
        self.image = pygame.transform.rotate(self.base_image, self.rotation)
        self.rect = self.image.get_rect(center=center)
        self.mask = pygame.mask.from_surface(self.image)
        if self.rect.left > SCREEN_WIDTH:
            self.kill()


class JokerBullet(pygame.sprite.Sprite):
    """Joker bullet that Batman must dodge."""

    def __init__(self, x, y, speed):
        super().__init__()
        self.image = pygame.Surface(BULLET_SIZE, pygame.SRCALPHA)
        self.rect = self.image.get_rect(midright=(x, y))
        self.speed = speed
        self.was_dodged = False
        self._draw_bullet()

    def _draw_bullet(self):
        """Draw the bullet as a small pixel-art capsule."""
        pygame.draw.rect(self.image, BULLET_OUTLINE, self.image.get_rect())
        inner = self.image.get_rect().inflate(-4, -4)
        pygame.draw.rect(self.image, BULLET_COLOR, inner)

    def update(self):
        """Move left until the bullet leaves the screen."""
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.kill()

```

## world.py
```python
"""World platform sprites and drawing helpers."""

import pygame

from settings import BRICK, BRICK_DARK, BRICK_TILE, PLATFORM_RECTS


class Platform(pygame.sprite.Sprite):
    """A solid rectangle that the player can stand on."""

    def __init__(self, rect):
        super().__init__()
        self.image = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        self.rect = pygame.Rect(rect)
        self._draw_bricks()

    def _draw_bricks(self):
        """Draw a brick pattern so platforms match the pixel-art background."""
        width, height = self.image.get_size()
        self.image.fill(BRICK)
        for y in range(0, height, BRICK_TILE // 2):
            pygame.draw.line(self.image, BRICK_DARK, (0, y), (width, y), 2)
        for x in range(0, width, BRICK_TILE):
            offset = 0 if (x // BRICK_TILE) % 2 == 0 else BRICK_TILE // 2
            pygame.draw.line(self.image, BRICK_DARK, (x, offset), (x, height), 2)
        pygame.draw.rect(self.image, BRICK_DARK, self.image.get_rect(), 3)


def create_platforms():
    """Create all solid world platforms."""
    return pygame.sprite.Group(*(Platform(rect) for rect in PLATFORM_RECTS))

```

## ui.py
```python
"""User interface drawing functions."""

import pygame

from settings import (
    BATMAN_YELLOW,
    BLACK,
    CYAN,
    DARK_GRAY,
    FONT_NAME,
    HP_BLOCK_GAP,
    HP_BLOCK_SIZE,
    HUD_BG,
    HUD_FONT_SIZE,
    HUD_PADDING,
    JOKER_GREEN,
    JOKER_PURPLE,
    MENU_FONT_SIZE,
    RED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SMALL_FONT_SIZE,
    TITLE,
    TITLE_FONT_SIZE,
    WHITE,
)


class UI:
    """Draws text, menus, HP blocks, score, and end screens."""

    def __init__(self):
        pygame.font.init()
        self.title_font = pygame.font.SysFont(FONT_NAME, TITLE_FONT_SIZE, bold=True)
        self.menu_font = pygame.font.SysFont(FONT_NAME, MENU_FONT_SIZE, bold=True)
        self.hud_font = pygame.font.SysFont(FONT_NAME, HUD_FONT_SIZE, bold=True)
        self.small_font = pygame.font.SysFont(FONT_NAME, SMALL_FONT_SIZE)

    def text(self, surface, message, font, color, center):
        """Render centered text on the given surface."""
        image = font.render(message, True, color)
        surface.blit(image, image.get_rect(center=center))

    def draw_menu(self, surface):
        """Draw the main menu screen."""
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        surface.blit(shade, (0, 0))
        self.text(surface, TITLE, self.title_font, BATMAN_YELLOW, (SCREEN_WIDTH // 2, 125))
        self.text(surface, "BATMAN VS JOKER", self.menu_font, WHITE, (SCREEN_WIDTH // 2, 190))
        self.text(surface, "ENTER - START", self.menu_font, JOKER_GREEN, (SCREEN_WIDTH // 2, 275))
        self.text(surface, "A/D move   SPACE jump/dodge   SHIFT batarang", self.small_font, WHITE, (SCREEN_WIDTH // 2, 324))
        self.text(surface, "Hit Joker 5 times. Dodge 5 Joker shots.", self.small_font, CYAN, (SCREEN_WIDTH // 2, 354))

    def draw_hud(self, surface, player_hp, joker_hp, score, seconds):
        """Draw HP bars, score, and timer at the top of the game."""
        pygame.draw.rect(surface, HUD_BG, (0, 0, SCREEN_WIDTH, 58))
        self._hp_blocks(surface, "BATMAN", player_hp, 18, BATMAN_YELLOW)
        self._hp_blocks(surface, "JOKER", joker_hp, SCREEN_WIDTH - 210, JOKER_PURPLE)
        score_text = self.hud_font.render(f"SCORE {score}", True, WHITE)
        time_text = self.small_font.render(f"TIME {seconds:03}", True, CYAN)
        surface.blit(score_text, score_text.get_rect(center=(SCREEN_WIDTH // 2, 20)))
        surface.blit(time_text, time_text.get_rect(center=(SCREEN_WIDTH // 2, 44)))

    def _hp_blocks(self, surface, label, hp, x, color):
        """Draw pixel-style HP blocks."""
        label_img = self.small_font.render(label, True, WHITE)
        surface.blit(label_img, (x, HUD_PADDING))
        start_x = x
        y = HUD_PADDING + 22
        for i in range(5):
            rect = pygame.Rect(start_x + i * (HP_BLOCK_SIZE + HP_BLOCK_GAP), y, HP_BLOCK_SIZE, HP_BLOCK_SIZE)
            pygame.draw.rect(surface, DARK_GRAY, rect)
            if i < hp:
                pygame.draw.rect(surface, color, rect.inflate(-4, -4))
            pygame.draw.rect(surface, BLACK, rect, 2)

    def draw_end(self, surface, won, score):
        """Draw the victory or Game Over screen."""
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 145))
        surface.blit(shade, (0, 0))
        title = "VICTORY" if won else "GAME OVER"
        color = JOKER_GREEN if won else RED
        self.text(surface, title, self.title_font, color, (SCREEN_WIDTH // 2, 188))
        self.text(surface, f"FINAL SCORE: {score}", self.menu_font, WHITE, (SCREEN_WIDTH // 2, 258))
        self.text(surface, "ENTER - RESTART    ESC - QUIT", self.small_font, WHITE, (SCREEN_WIDTH // 2, 322))

```

## effects.py
```python
"""Small visual effects for hits and damage."""

import random

import pygame

from settings import (
    PARTICLE_LIFETIME,
    PARTICLE_MAX_SIZE,
    PARTICLE_MIN_SIZE,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)


class Particle(pygame.sprite.Sprite):
    """A fading square particle used for impact effects."""

    def __init__(self, x, y, color):
        super().__init__()
        size = random.randint(PARTICLE_MIN_SIZE, PARTICLE_MAX_SIZE)
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.velocity = pygame.Vector2(random.uniform(-3, 3), random.uniform(-4, 1.5))
        self.lifetime = PARTICLE_LIFETIME

    def update(self):
        """Move, fade, and delete the particle when its lifetime ends."""
        self.rect.x += self.velocity.x
        self.rect.y += self.velocity.y
        self.velocity.y += 0.18
        self.lifetime -= 1
        alpha = max(0, int(255 * self.lifetime / PARTICLE_LIFETIME))
        self.image.set_alpha(alpha)
        out_of_bounds = not self.rect.colliderect((0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        if self.lifetime <= 0 or out_of_bounds:
            self.kill()


def spawn_particles(group, center, color, count):
    """Create a small burst of particles at a hit position."""
    for _ in range(count):
        group.add(Particle(center[0], center[1], color))

```

## assets.py
```python
"""Helpers for loading pixel-art assets."""

from collections import deque

import pygame


def _is_close(pixel, target, tolerance):
    return all(abs(int(pixel[i]) - target[i]) <= tolerance for i in range(3))


def clear_edge_color(surface, target=(255, 255, 255), tolerance=18):
    """Remove the white background connected to image edges.

    The flood-fill keeps inner white details, such as Batman's eyes, because
    only edge-connected pixels are made transparent.
    """
    surface = surface.convert_alpha()
    width, height = surface.get_size()
    visited = set()
    queue = deque()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in visited or not (0 <= x < width and 0 <= y < height):
            continue
        visited.add((x, y))
        color = surface.get_at((x, y))
        if not _is_close(color, target, tolerance):
            continue
        surface.set_at((x, y), (color.r, color.g, color.b, 0))
        queue.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))

    return surface


def load_sprite(path, size, remove_edge=True):
    """Load an image, scale it with pixel edges, and optionally clear white."""
    image = pygame.image.load(str(path)).convert_alpha()
    image = pygame.transform.scale(image, size)
    if remove_edge:
        image = clear_edge_color(image)
    return image


def load_background(path, size):
    """Load and scale the background to the window size."""
    image = pygame.image.load(str(path)).convert()
    return pygame.transform.scale(image, size)

```

## generate_screenshots.py
```python
"""Generate screenshots and simple diagrams for the report."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from game import Game
from projectiles import Batarang, JokerBullet
from settings import (
    BATMAN_YELLOW,
    BLACK,
    CYAN,
    DIAGRAM_DIR,
    DOCS_DIR,
    JOKER_GREEN,
    ORANGE,
    RED,
    SCREEN_HEIGHT,
    SCREENSHOT_DIR,
    SCREEN_WIDTH,
    WHITE,
)


def save_current_screen(game, name):
    """Draw the current game state and save it as PNG."""
    game.draw()
    pygame.image.save(game.screen, str(SCREENSHOT_DIR / name))


def make_game_screenshots():
    """Create menu, active gameplay, Game Over, and victory screenshots."""
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    game = Game()

    save_current_screen(game, "01_menu.png")

    game.state = "playing"
    game.new_game()
    game.player.hp = 4
    game.joker.hp = 3
    game.score = 240
    batarang = Batarang(game.batarang_image, game.player.rect.right - 8, game.player.rect.centery - 10)
    bullet = JokerBullet(game.joker.rect.left - 70, game.player.rect.centery + 8, 6)
    game.batarangs.add(batarang)
    game.bullets.add(bullet)
    save_current_screen(game, "02_gameplay.png")

    game.state = "game_over"
    game.player.hp = 0
    game.joker.hp = 2
    game.score = 360
    save_current_screen(game, "03_game_over.png")

    game.state = "victory"
    game.player.hp = 2
    game.joker.hp = 0
    game.score = 540
    save_current_screen(game, "04_victory.png")

    pygame.quit()


def draw_centered(surface, text, center, font, color=WHITE):
    """Draw centered text."""
    image = font.render(text, True, color)
    surface.blit(image, image.get_rect(center=center))


def draw_box(surface, rect, text, font, color):
    """Draw a labeled diagram box."""
    pygame.draw.rect(surface, color, rect)
    pygame.draw.rect(surface, BLACK, rect, 3)
    draw_centered(surface, text, rect.center, font)


def draw_arrow(surface, start, end, color=WHITE):
    """Draw a line arrow between diagram boxes."""
    pygame.draw.line(surface, color, start, end, 4)
    direction = pygame.Vector2(end) - pygame.Vector2(start)
    if direction.length() == 0:
        return
    direction = direction.normalize()
    normal = pygame.Vector2(-direction.y, direction.x)
    tip = pygame.Vector2(end)
    p1 = tip - direction * 18 + normal * 8
    p2 = tip - direction * 18 - normal * 8
    pygame.draw.polygon(surface, color, (tip, p1, p2))


def make_diagram_surface(title):
    """Create a common diagram canvas."""
    surface = pygame.Surface((960, 540))
    surface.fill((20, 24, 34))
    title_font = pygame.font.SysFont("Arial", 34, bold=True)
    draw_centered(surface, title, (480, 42), title_font, BATMAN_YELLOW)
    return surface


def make_architecture_diagram():
    """Draw a file/class architecture diagram."""
    surface = make_diagram_surface("Adio game architecture")
    font = pygame.font.SysFont("Arial", 22, bold=True)
    boxes = {
        "main.py": pygame.Rect(40, 110, 150, 72),
        "Game": pygame.Rect(265, 110, 160, 72),
        "Player": pygame.Rect(90, 275, 155, 72),
        "Joker": pygame.Rect(310, 275, 155, 72),
        "Projectiles": pygame.Rect(530, 275, 165, 72),
        "UI": pygame.Rect(760, 110, 130, 72),
        "Assets/World": pygame.Rect(705, 275, 185, 72),
    }
    colors = (CYAN, ORANGE, BATMAN_YELLOW, JOKER_GREEN, RED, (150, 92, 210), (105, 150, 95))
    for (label, rect), color in zip(boxes.items(), colors):
        draw_box(surface, rect, label, font, color)
    draw_arrow(surface, boxes["main.py"].midright, boxes["Game"].midleft)
    for label in ("Player", "Joker", "Projectiles", "UI", "Assets/World"):
        draw_arrow(surface, boxes["Game"].center, boxes[label].midtop)
    pygame.image.save(surface, str(DIAGRAM_DIR / "architecture.png"))


def make_loop_diagram():
    """Draw the Events -> Update -> Draw loop diagram."""
    surface = make_diagram_surface("Game loop")
    font = pygame.font.SysFont("Arial", 24, bold=True)
    small = pygame.font.SysFont("Arial", 18)
    events = pygame.Rect(80, 180, 200, 90)
    update = pygame.Rect(380, 180, 200, 90)
    draw = pygame.Rect(680, 180, 200, 90)
    draw_box(surface, events, "EVENTS", font, CYAN)
    draw_box(surface, update, "UPDATE", font, ORANGE)
    draw_box(surface, draw, "DRAW", font, JOKER_GREEN)
    draw_arrow(surface, events.midright, update.midleft)
    draw_arrow(surface, update.midright, draw.midleft)
    draw_arrow(surface, draw.midbottom, (180, 405))
    draw_arrow(surface, (180, 405), events.midbottom)
    draw_centered(surface, "keyboard, quit, attack", (180, 295), small)
    draw_centered(surface, "physics, bullets, collisions", (480, 295), small)
    draw_centered(surface, "background, sprites, HUD", (780, 295), small)
    draw_centered(surface, "clock.tick(FPS) keeps stable speed", (480, 430), small, BATMAN_YELLOW)
    pygame.image.save(surface, str(DIAGRAM_DIR / "game_loop.png"))


def make_jump_diagram():
    """Draw the jump and gravity algorithm diagram."""
    surface = make_diagram_surface("Jump and dodge algorithm")
    font = pygame.font.SysFont("Arial", 20, bold=True)
    boxes = [
        pygame.Rect(60, 110, 190, 72),
        pygame.Rect(320, 110, 190, 72),
        pygame.Rect(580, 110, 260, 72),
        pygame.Rect(320, 250, 190, 72),
        pygame.Rect(580, 250, 260, 72),
        pygame.Rect(320, 390, 190, 72),
    ]
    labels = [
        "SPACE pressed",
        "on_ground?",
        "velocity_y = JUMP_FORCE",
        "gravity each frame",
        "platform collision",
        "land / dodge shot",
    ]
    colors = (CYAN, ORANGE, BATMAN_YELLOW, RED, JOKER_GREEN, (150, 92, 210))
    for rect, label, color in zip(boxes, labels, colors):
        draw_box(surface, rect, label, font, color)
    draw_arrow(surface, boxes[0].midright, boxes[1].midleft)
    draw_arrow(surface, boxes[1].midright, boxes[2].midleft)
    draw_arrow(surface, boxes[2].midbottom, boxes[3].midtop)
    draw_arrow(surface, boxes[3].midright, boxes[4].midleft)
    draw_arrow(surface, boxes[4].midbottom, boxes[5].midright)
    pygame.image.save(surface, str(DIAGRAM_DIR / "jump_algorithm.png"))


def make_diagrams():
    """Generate every report diagram."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DIAGRAM_DIR.mkdir(parents=True, exist_ok=True)
    pygame.font.init()
    make_architecture_diagram()
    make_loop_diagram()
    make_jump_diagram()


if __name__ == "__main__":
    make_game_screenshots()
    pygame.init()
    make_diagrams()
    pygame.quit()
    print("Generated screenshots and diagrams.")
```

