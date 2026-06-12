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
