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
    LEVEL_YELLOW,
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
        # Big pixel-style font for level transitions
        self.level_font = pygame.font.SysFont("Courier New", 80, bold=True)

    def text(self, surface, message, font, color, center):
        image = font.render(message, True, color)
        surface.blit(image, image.get_rect(center=center))

    def draw_menu(self, surface):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        surface.blit(shade, (0, 0))
        self.text(surface, TITLE, self.title_font, BATMAN_YELLOW, (SCREEN_WIDTH // 2, 125))
        self.text(surface, "BATMAN VS JOKER", self.menu_font, WHITE, (SCREEN_WIDTH // 2, 190))
        self.text(surface, "ENTER - START", self.menu_font, JOKER_GREEN, (SCREEN_WIDTH // 2, 275))
        self.text(surface, "A/D move   SPACE jump/dodge   SHIFT batarang", self.small_font, WHITE, (SCREEN_WIDTH // 2, 324))
        self.text(surface, "Hit Joker 5 times. Dodge Joker shots.", self.small_font, CYAN, (SCREEN_WIDTH // 2, 354))
        # Difficulty hint
        self.text(surface, "Choose difficulty: 1  2  3", self.small_font, BATMAN_YELLOW, (SCREEN_WIDTH // 2, 390))

    def draw_menu_with_difficulty(self, surface, selected_difficulty):
        """Draw menu with highlighted difficulty buttons."""
        self.draw_menu(surface)
        # Show selected difficulty
        diff_labels = {1: "LEVEL 1 - EASY", 2: "LEVEL 2 - NORMAL", 3: "LEVEL 3 - INSANE"}
        color = JOKER_GREEN if selected_difficulty == 1 else (BATMAN_YELLOW if selected_difficulty == 2 else RED)
        self.text(surface, f"Selected: {diff_labels[selected_difficulty]}", self.menu_font, color, (SCREEN_WIDTH // 2, 435))

    def draw_hud(self, surface, player_hp, joker_hp, score, seconds, level=1, max_joker_hp=5):
        pygame.draw.rect(surface, HUD_BG, (0, 0, SCREEN_WIDTH, 58))
        self._hp_blocks(surface, "BATMAN", player_hp, 18, BATMAN_YELLOW, max_hp=5)
        self._hp_blocks(surface, "JOKER", joker_hp, SCREEN_WIDTH - 210, JOKER_PURPLE, max_hp=max_joker_hp)
        score_text = self.hud_font.render(f"SCORE {score}", True, WHITE)
        time_text = self.small_font.render(f"TIME {seconds:03}  LVL {level}", True, CYAN)
        surface.blit(score_text, score_text.get_rect(center=(SCREEN_WIDTH // 2, 20)))
        surface.blit(time_text, time_text.get_rect(center=(SCREEN_WIDTH // 2, 44)))

    def _hp_blocks(self, surface, label, hp, x, color, max_hp=5):
        label_img = self.small_font.render(label, True, WHITE)
        surface.blit(label_img, (x, HUD_PADDING))
        start_x = x
        y = HUD_PADDING + 22
        for i in range(max_hp):
            rect = pygame.Rect(start_x + i * (HP_BLOCK_SIZE + HP_BLOCK_GAP), y, HP_BLOCK_SIZE, HP_BLOCK_SIZE)
            pygame.draw.rect(surface, DARK_GRAY, rect)
            if i < hp:
                pygame.draw.rect(surface, color, rect.inflate(-4, -4))
            pygame.draw.rect(surface, BLACK, rect, 2)

    def draw_end(self, surface, won, score):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 145))
        surface.blit(shade, (0, 0))
        title = "VICTORY" if won else "GAME OVER"
        color = JOKER_GREEN if won else RED
        self.text(surface, title, self.title_font, color, (SCREEN_WIDTH // 2, 188))
        self.text(surface, f"FINAL SCORE: {score}", self.menu_font, WHITE, (SCREEN_WIDTH // 2, 258))
        self.text(surface, "ENTER - NEXT LEVEL    ESC - QUIT", self.small_font, WHITE, (SCREEN_WIDTH // 2, 322))

    def draw_final_win(self, surface, score):
        """YOU WIN screen after completing all 3 levels."""
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 160))
        surface.blit(shade, (0, 0))
        self.text(surface, "YOU WIN!", self.title_font, BATMAN_YELLOW, (SCREEN_WIDTH // 2, 160))
        self.text(surface, "Gotham is saved!", self.menu_font, JOKER_GREEN, (SCREEN_WIDTH // 2, 230))
        self.text(surface, f"FINAL SCORE: {score}", self.menu_font, WHITE, (SCREEN_WIDTH // 2, 285))
        self.text(surface, "ENTER - PLAY AGAIN    ESC - QUIT", self.small_font, CYAN, (SCREEN_WIDTH // 2, 345))

    def draw_level_transition(self, surface, level_number, alpha):
        """Draw a big pixel LEVEL X announcement in the center.
        alpha goes from 255 -> 0 as the transition fades out."""
        if alpha <= 0:
            return
        # Semi-transparent black shade
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, min(180, alpha)))
        surface.blit(shade, (0, 0))

        # Pixel-style text with outline
        msg = f"LEVEL  {level_number}"
        # Shadow / outline
        for ox, oy in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
            shadow = self.level_font.render(msg, True, BLACK)
            shadow.set_alpha(alpha)
            r = shadow.get_rect(center=(SCREEN_WIDTH // 2 + ox, SCREEN_HEIGHT // 2 + oy))
            surface.blit(shadow, r)
        # Main text
        text_surf = self.level_font.render(msg, True, LEVEL_YELLOW)
        text_surf.set_alpha(alpha)
        surface.blit(text_surf, text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
