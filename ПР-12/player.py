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
    PLAYER_SPEED,
)


class Player(pygame.sprite.Sprite):
    """Controllable Batman with movement, jump, HP, and batarang attack."""

    def __init__(self, image, batarang_image, start_pos, player_hp=5):
        super().__init__()
        self._base_right = image
        self._base_left = pygame.transform.flip(image, True, False)
        self.image = self._base_right
        self.facing_right = True
        self.rect = self.image.get_rect(midbottom=start_pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.batarang_image = batarang_image
        self.velocity_y = 0
        self.on_ground = False
        self.hp = player_hp
        self.last_shot_time = -BATARANG_COOLDOWN_MS
        self.last_damage_time = -PLAYER_INVINCIBLE_MS

    def handle_input(self, keys):
        """Move horizontally with A/D while staying inside the screen."""
        dx = 0
        if keys[pygame.K_a]:
            dx -= PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_d]:
            dx += PLAYER_SPEED
            self.facing_right = True
        self.rect.x += dx
        self.image = self._base_right if self.facing_right else self._base_left
        self.mask = pygame.mask.from_surface(self.image)

    def jump(self):
        if self.on_ground:
            self.velocity_y = JUMP_FORCE
            self.on_ground = False

    def shoot(self, now):
        if now - self.last_shot_time < BATARANG_COOLDOWN_MS:
            return None
        self.last_shot_time = now
        direction = 1 if self.facing_right else -1
        x = self.rect.right - 8 if self.facing_right else self.rect.left + 8
        return Batarang(self.batarang_image, x, self.rect.centery - 10, direction=direction)

    def take_damage(self, now):
        if now - self.last_damage_time < PLAYER_INVINCIBLE_MS:
            return False
        self.last_damage_time = now
        self.hp = max(0, self.hp - 1)
        return True

    def update(self, keys, platforms):
        self.handle_input(keys)
        self._keep_in_bounds()
        self._apply_gravity()
        self._resolve_platforms(platforms)

    def _keep_in_bounds(self):
        screen = pygame.display.get_surface().get_rect()
        if self.rect.left < screen.left:
            self.rect.left = screen.left
        if self.rect.right > screen.right:
            self.rect.right = screen.right

    def _apply_gravity(self):
        self.velocity_y = min(MAX_FALL_SPEED, self.velocity_y + GRAVITY)
        self.rect.y += self.velocity_y
        self.on_ground = False

    def _resolve_platforms(self, platforms):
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
        invincible = now - self.last_damage_time < PLAYER_INVINCIBLE_MS
        flashing = invincible and (now // PLAYER_FLASH_MS) % 2 == 0
        if not flashing:
            surface.blit(self.image, self.rect)
