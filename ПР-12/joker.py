"""Joker enemy — platform AI, jumps toward Batman, shoots from muzzle."""

import math
import random

import pygame

from projectiles import JokerBullet
from settings import (
    GRAVITY,
    JOKER_HIT_FLASH_MS,
    MAX_FALL_SPEED,
    SCREEN_WIDTH,
    GROUND_Y,
)

DESIRED_GAP      = 200    # px — how close Joker tries to get
JUMP_IMPULSE     = -17.0  # strong enough for tallest platform
JUMP_COOLDOWN_MS = 700    # ms between jumps
MUZZLE_Y_FRAC    = 0.38   # muzzle is at 38% from top of sprite (gun hand height)


class Joker(pygame.sprite.Sprite):

    def __init__(self, gun_image, start_pos, diff_settings):
        super().__init__()
        self.diff   = diff_settings
        self.max_hp = diff_settings["joker_hp"]
        self.hp     = self.max_hp

        self._img_right = gun_image
        self._img_left  = pygame.transform.flip(gun_image, True, False)

        self.facing_left = True
        self.image = self._img_left
        self.rect  = self.image.get_rect(midbottom=start_pos)
        self.mask  = pygame.mask.from_surface(self.image)

        self.velocity_y      = 0.0
        self.on_ground       = False
        self._jump_cd_until  = 0
        self.last_shot_time  = 0
        self.last_hit_time   = -JOKER_HIT_FLASH_MS
        self._move_speed     = diff_settings["joker_move_speed"]

    # ── HP ────────────────────────────────────────────────────────────────────

    def take_damage(self, now):
        self.hp = max(0, self.hp - 1)
        self.last_hit_time = now

    def damage_taken(self):
        return self.max_hp - self.hp

    def current_cooldown(self):
        steps     = max(1, self.max_hp - 1)
        rng       = self.diff["shoot_base_cooldown"] - self.diff["shoot_min_cooldown"]
        cd        = self.diff["shoot_base_cooldown"] - self.damage_taken() * (rng / steps)
        return max(self.diff["shoot_min_cooldown"], cd)

    # ── Shoot ─────────────────────────────────────────────────────────────────

    def _muzzle(self):
        """Gun muzzle world position."""
        my = self.rect.top + int(self.rect.height * MUZZLE_Y_FRAC)
        mx = self.rect.left + 6 if self.facing_left else self.rect.right - 6
        return mx, my

    def maybe_shoot(self, now, target_rect):
        if now - self.last_shot_time < self.current_cooldown():
            return None
        self.last_shot_time = now

        mx, my   = self._muzzle()
        direction = -1 if target_rect.centerx < self.rect.centerx else 1
        speed     = (self.diff["bullet_speed_base"]
                     + self.damage_taken() * self.diff["bullet_speed_step"])

        # Angle toward Batman's center
        dx   = target_rect.centerx - mx
        dy   = target_rect.centery - my
        dist = math.hypot(dx, dy) or 1

        if self.diff["smart_aim"]:
            aim_vy = (dy / dist) * speed * 0.7
        else:
            bias   = (dy / dist) * speed * 0.45
            aim_vy = bias + random.uniform(-1.2, 1.2)

        aim_vy = max(-speed * 0.8, min(speed * 0.8, aim_vy))

        return JokerBullet(
            mx, my, speed,
            direction=direction,
            ricochet=self.diff["ricochet"],
            sine=self.diff["sine_bullets"],
            aim_vy=aim_vy,
        )

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, now, target_rect, platforms):
        self._apply_gravity()
        self._resolve_platforms(platforms)
        self._navigate(now, target_rect, platforms)
        self._update_image()

    def _apply_gravity(self):
        self.velocity_y = min(MAX_FALL_SPEED, self.velocity_y + GRAVITY)
        self.rect.y    += int(self.velocity_y)
        self.on_ground  = False

    def _resolve_platforms(self, platforms):
        for plat in platforms:
            if not self.rect.colliderect(plat.rect):
                continue
            if self.velocity_y >= 0:
                prev_bot = self.rect.bottom - self.velocity_y
                if prev_bot <= plat.rect.top + abs(self.velocity_y) + 4:
                    self.rect.bottom = plat.rect.top
                    self.velocity_y  = 0
                    self.on_ground   = True

    def _navigate(self, now, target_rect, platforms):
        """
        Smart navigation:
        1. Find which platform Batman stands on (or ground).
        2. Find which platform Joker stands on.
        3. If Batman is HIGHER — find the nearest intermediate platform
           between Joker and Batman and jump toward it.
        4. If Batman is LOWER or same — just walk toward him.
        """
        dx = target_rect.centerx - self.rect.centerx
        self.facing_left = dx < 0

        joker_floor  = self._current_floor(platforms)
        batman_floor = self._floor_of(target_rect, platforms)

        # Need to go UP
        if batman_floor < joker_floor - 10:            # Batman is on a higher surface
            next_plat = self._best_stepping_stone(joker_floor, batman_floor,
                                                  target_rect, platforms)
            if next_plat is not None:
                # Walk toward the center of that platform
                pdx = next_plat.rect.centerx - self.rect.centerx
                if abs(pdx) > 20:
                    move = self._move_speed if pdx > 0 else -self._move_speed
                    self.rect.x += int(move)
                # Jump when we're roughly under it and on the ground
                under_it = abs(self.rect.centerx - next_plat.rect.centerx) < next_plat.rect.width * 0.7
                if under_it and self.on_ground and now >= self._jump_cd_until:
                    self.velocity_y    = JUMP_IMPULSE
                    self.on_ground     = False
                    self._jump_cd_until = now + JUMP_COOLDOWN_MS
                return  # skip normal walk this frame

        # Normal horizontal chase
        if abs(dx) > DESIRED_GAP:
            move = self._move_speed if dx > 0 else -self._move_speed
            self.rect.x += int(move)

        # Jump over Batman if on same floor and too close (avoids getting stuck)
        if abs(dx) < DESIRED_GAP * 0.6 and self.on_ground and now >= self._jump_cd_until:
            pass  # keep desired gap, no need to jump

        self.rect.x = max(0, min(SCREEN_WIDTH - self.rect.width, self.rect.x))

    def _current_floor(self, platforms):
        """Y coordinate of the surface Joker is standing on."""
        for plat in platforms:
            if abs(self.rect.bottom - plat.rect.top) <= 6:
                return plat.rect.top
        return GROUND_Y

    def _floor_of(self, target_rect, platforms):
        """Y coordinate of the surface the target is standing on."""
        for plat in platforms:
            if (abs(target_rect.bottom - plat.rect.top) <= 12
                    and plat.rect.left - 20 <= target_rect.centerx <= plat.rect.right + 20):
                return plat.rect.top
        return GROUND_Y

    def _best_stepping_stone(self, joker_floor, batman_floor, target_rect, platforms):
        """
        Return the platform closest in height ABOVE Joker's floor
        that is between Joker's x and Batman's x.
        That is the next step Joker should jump to.
        """
        candidates = []
        for plat in platforms:
            top = plat.rect.top
            # Must be above joker's floor but not above batman's floor
            if not (batman_floor - 5 <= top < joker_floor - 10):
                continue
            # Reachable horizontally: platform overlaps the corridor between them
            left  = min(self.rect.centerx, target_rect.centerx) - 80
            right = max(self.rect.centerx, target_rect.centerx) + 80
            if plat.rect.right < left or plat.rect.left > right:
                continue
            candidates.append(plat)

        if not candidates:
            # Fallback: any platform above Joker's floor
            candidates = [p for p in platforms
                          if batman_floor - 5 <= p.rect.top < joker_floor - 10]

        if not candidates:
            return None

        # Pick the one with the HIGHEST y (lowest elevation above us — easiest step)
        return max(candidates, key=lambda p: p.rect.top)

    def _update_image(self):
        self.image = self._img_left if self.facing_left else self._img_right
        self.mask  = pygame.mask.from_surface(self.image)

    # ── Draw ──────────────────────────────────────────────────────────────────

    def draw(self, surface, now):
        surface.blit(self.image, self.rect)
        if now - self.last_hit_time < JOKER_HIT_FLASH_MS:
            overlay = self.image.copy()
            overlay.fill((255, 255, 255, 90), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(overlay, self.rect)
