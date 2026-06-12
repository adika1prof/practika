"""Helpers for loading pixel-art assets."""

from collections import deque
from pathlib import Path

import pygame


def _is_close(pixel, target, tolerance):
    return all(abs(int(pixel[i]) - target[i]) <= tolerance for i in range(3))


def clear_edge_color(surface, target=(255, 255, 255), tolerance=18):
    """Remove the white background connected to image edges."""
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
    image = pygame.image.load(str(path)).convert_alpha()
    image = pygame.transform.scale(image, size)
    if remove_edge:
        image = clear_edge_color(image)
    return image


def load_background(path, size):
    p = Path(path)
    if not p.exists():
        # Return a plain dark surface if file is missing
        surf = pygame.Surface(size)
        surf.fill((20, 10, 30))
        return surf
    image = pygame.image.load(str(p)).convert()
    return pygame.transform.scale(image, size)
