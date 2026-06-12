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

