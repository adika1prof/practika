"""Projectile sprites for Batman and Joker."""

import math

import pygame

from settings import (
    BATARANG_ROTATION_STEP,
    BATARANG_SPEED,
    BULLET_COLOR,
    BULLET_OUTLINE,
    BULLET_SIZE,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)

HUD_TOP = 62   # don't let bullets fly into the HUD bar


class Batarang(pygame.sprite.Sprite):
    """Batman's batarang — flies straight, rotates, travels full screen width."""

    def __init__(self, image, x, y, direction=1):
        super().__init__()
        self.base_image = image
        self.direction  = direction        # 1 = right, -1 = left
        if direction == -1:
            self.base_image = pygame.transform.flip(image, True, False)
        self.image    = self.base_image
        self.rotation = 0

        # Spawn at the correct edge of Batman's hand
        if direction == 1:
            self.rect = self.image.get_rect(midleft=(x, y))
        else:
            self.rect = self.image.get_rect(midright=(x, y))
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        # Keep logical center for rotation
        cx, cy = self.rect.centerx, self.rect.centery
        cx    += BATARANG_SPEED * self.direction   # advance BEFORE rotate

        self.rotation  = (self.rotation + BATARANG_ROTATION_STEP) % 360
        self.image     = pygame.transform.rotate(self.base_image, self.rotation)
        self.rect      = self.image.get_rect(center=(cx, cy))
        self.mask      = pygame.mask.from_surface(self.image)

        # Kill only when fully off the sides — never kill because of Y
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()


class JokerBullet(pygame.sprite.Sprite):
    """Joker bullet with optional ricochet and sine wobble."""

    def __init__(self, x, y, speed, direction=-1,
                 ricochet=False, sine=False, aim_vy=0.0):
        super().__init__()
        self.image     = pygame.Surface(BULLET_SIZE, pygame.SRCALPHA)
        self.speed     = speed
        self.direction = direction
        self.ricochet  = ricochet
        self.sine      = sine
        self.aim_vy    = float(aim_vy)
        self.was_dodged = False
        self._sine_t   = 0.0
        self._base_y   = float(y)

        self._draw_bullet(direction)

        # Spawn bullet at muzzle — left-going from left edge, right-going from right edge
        if direction == -1:
            self.rect = self.image.get_rect(midright=(x, y))
        else:
            self.rect = self.image.get_rect(midleft=(x, y))

    def _draw_bullet(self, direction):
        pygame.draw.rect(self.image, BULLET_OUTLINE, self.image.get_rect())
        inner = self.image.get_rect().inflate(-4, -4)
        pygame.draw.rect(self.image, BULLET_COLOR, inner)
        if direction == 1:
            self.image = pygame.transform.flip(self.image, True, False)

    def update(self):
        # Horizontal movement — always integer pixels for smooth feel
        self.rect.x += int(self.speed * self.direction)

        # Vertical movement
        if self.sine:
            self._sine_t += 0.12
            self._base_y += self.aim_vy * 0.3
            self.rect.y   = int(self._base_y + math.sin(self._sine_t) * 38)
        else:
            self._base_y += self.aim_vy
            self.rect.y   = int(self._base_y)

        # Ricochet off top/bottom
        if self.ricochet:
            if self.rect.top < HUD_TOP:
                self.rect.top = HUD_TOP
                self._base_y  = float(self.rect.y)
                self.aim_vy   = abs(self.aim_vy) + 1.5
            elif self.rect.bottom > SCREEN_HEIGHT - 20:
                self.rect.bottom = SCREEN_HEIGHT - 20
                self._base_y     = float(self.rect.y)
                self.aim_vy      = -(abs(self.aim_vy) + 1.5)
        else:
            # Non-ricochet: clamp to visible area
            if self.rect.top < HUD_TOP:
                self.rect.top = HUD_TOP
                self._base_y  = float(self.rect.y)
                self.aim_vy   = abs(self.aim_vy)
            if self.rect.bottom > SCREEN_HEIGHT + 20:
                self.kill()
                return

        # Off left/right edge
        if self.rect.right < -10 or self.rect.left > SCREEN_WIDTH + 10:
            self.kill()
