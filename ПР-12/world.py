"""World platform sprites — per-level layouts and brick colours."""

import pygame

from settings import BRICK, BRICK_DARK, BRICK_TILE, DIFFICULTY_SETTINGS


class Platform(pygame.sprite.Sprite):
    """A solid rectangle that the player can stand on."""

    def __init__(self, rect, brick_color=BRICK, brick_dark=BRICK_DARK):
        super().__init__()
        self.image = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        self.rect = pygame.Rect(rect)
        self._draw_bricks(brick_color, brick_dark)

    def _draw_bricks(self, color, dark):
        width, height = self.image.get_size()
        self.image.fill(color)
        for y in range(0, height, BRICK_TILE // 2):
            pygame.draw.line(self.image, dark, (0, y), (width, y), 2)
        for x in range(0, width, BRICK_TILE):
            offset = 0 if (x // BRICK_TILE) % 2 == 0 else BRICK_TILE // 2
            pygame.draw.line(self.image, dark, (x, offset), (x, height), 2)
        pygame.draw.rect(self.image, dark, self.image.get_rect(), 3)


def create_platforms(level=1):
    """Create platforms for the given level with matching brick colour."""
    diff = DIFFICULTY_SETTINGS.get(level, DIFFICULTY_SETTINGS[1])
    rects = diff["platform_rects"]
    bc = diff["brick_color"]
    bd = diff["brick_dark"]
    return pygame.sprite.Group(*(Platform(r, bc, bd) for r in rects))
