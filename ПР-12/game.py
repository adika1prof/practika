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
    DIFFICULTY_SETTINGS,
    FPS,
    IMAGE_DIR,
    JOKER_SIZE,
    JOKER_START,
    ORANGE,
    PARTICLE_COUNT_DAMAGE,
    PARTICLE_COUNT_HIT,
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

TRANSITION_DURATION = 2400   # ms the LEVEL X banner is shown
TRANSITION_FADE_START = 1300 # ms before fading begins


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
        self.current_level = 1
        self.selected_difficulty = 1
        self.total_score = 0
        self.background_x = 0
        self.transition_start = 0
        self._next_level = 1
        self._backgrounds = {}
        self.load_assets()
        self.new_game(level=1, reset_score=True)

    # ------------------------------------------------------------------ assets

    def load_assets(self):
        self._backgrounds[1] = load_background(IMAGE_DIR / "background.png",    (SCREEN_WIDTH, SCREEN_HEIGHT))
        self._backgrounds[2] = load_background(IMAGE_DIR / "bg_level2.png",     (SCREEN_WIDTH, SCREEN_HEIGHT))
        self._backgrounds[3] = load_background(IMAGE_DIR / "bg_level3.png",     (SCREEN_WIDTH, SCREEN_HEIGHT))

        self.batman_image = load_sprite(IMAGE_DIR / "batman.jpeg", PLAYER_SIZE)

        # Single Joker sprite: prefer new PNG, fall back to old JPG
        try:
            self.joker_gun_img = load_sprite(IMAGE_DIR / "joker_gun_new.png", JOKER_SIZE)
        except Exception:
            self.joker_gun_img = load_sprite(IMAGE_DIR / "joker_gun.jpg", JOKER_SIZE)

        self.batarang_image = load_sprite(IMAGE_DIR / "batarang.png", BATARANG_SIZE)

    # ------------------------------------------------------------------ setup

    def new_game(self, level=1, reset_score=False):
        self.current_level = level
        diff = DIFFICULTY_SETTINGS[level]
        self.platforms = create_platforms(level)
        self.batarangs = pygame.sprite.Group()
        self.bullets   = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        self.player = Player(self.batman_image, self.batarang_image,
                             PLAYER_START, player_hp=diff["player_hp"])
        self.joker  = Joker(self.joker_gun_img, JOKER_START, diff)
        if reset_score:
            self.total_score = 0
        self.score = 0
        self.started_at = pygame.time.get_ticks()
        self.last_survival_score = self.started_at

    def _start_transition(self, level):
        self.state = "transition"
        self.transition_start = pygame.time.get_ticks()
        self._next_level = level
        self.new_game(level=level, reset_score=False)

    # ------------------------------------------------------------------ events

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key):
        if key == pygame.K_ESCAPE:
            self.running = False

        elif self.state == "menu":
            if   key == pygame.K_1: self.selected_difficulty = 1
            elif key == pygame.K_2: self.selected_difficulty = 2
            elif key == pygame.K_3: self.selected_difficulty = 3
            elif key == pygame.K_RETURN:
                self.total_score = 0
                self._start_transition(self.selected_difficulty)

        elif self.state == "game_over" and key == pygame.K_RETURN:
            self._start_transition(self.current_level)

        elif self.state == "victory" and key == pygame.K_RETURN:
            next_lvl = self.current_level + 1
            if next_lvl <= 3:
                self.total_score += self.score
                self._start_transition(next_lvl)
            else:
                self.total_score += self.score
                self.state = "final_win"

        elif self.state == "final_win" and key == pygame.K_RETURN:
            self.state = "menu"
            self.new_game(level=1, reset_score=True)

        elif self.state == "playing":
            if key == pygame.K_SPACE:
                self.player.jump()
            elif key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                shot = self.player.shoot(pygame.time.get_ticks())
                if shot:
                    self.batarangs.add(shot)

    # ------------------------------------------------------------------ update

    def update(self):
        if self.state == "transition":
            self._update_transition()
            return
        if self.state != "playing":
            return
        now  = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.platforms)
        self.joker.update(now, self.player.rect, self.platforms)
        self._joker_attack(now)
        self.batarangs.update()
        self.bullets.update()
        self.particles.update()
        self._check_collisions(now)
        self._update_survival_score(now)

    def _update_transition(self):
        if pygame.time.get_ticks() - self.transition_start >= TRANSITION_DURATION:
            self.state = "playing"

    def _joker_attack(self, now):
        bullet = self.joker.maybe_shoot(now, self.player.rect)
        if bullet:
            self.bullets.add(bullet)

    def _check_collisions(self, now):
        self._batarang_vs_bullets()
        self._batarang_vs_joker(now)
        self._bullets_vs_player(now)
        if self.joker.hp <= 0:
            if self.current_level < 3:
                self.state = "victory"
            else:
                self.total_score += self.score
                self.state = "final_win"
        elif self.player.hp <= 0:
            self.state = "game_over"

    def _batarang_vs_bullets(self):
        hits = pygame.sprite.groupcollide(self.batarangs, self.bullets, True, True)
        for b in hits:
            self.score += SCORE_DESTROY_BULLET
            spawn_particles(self.particles, b.rect.center, CYAN, PARTICLE_COUNT_DAMAGE)

    def _batarang_vs_joker(self, now):
        hits = pygame.sprite.spritecollide(self.joker, self.batarangs, True, pygame.sprite.collide_mask)
        for h in hits:
            self.joker.take_damage(now)
            self.score += SCORE_HIT_JOKER
            spawn_particles(self.particles, h.rect.center, BATMAN_YELLOW, PARTICLE_COUNT_HIT)

    def _bullets_vs_player(self, now):
        for bullet in list(self.bullets):
            if bullet.rect.right < self.player.rect.left and not bullet.was_dodged:
                bullet.was_dodged = True
                self.score += SCORE_DODGE_BULLET
            if bullet.rect.colliderect(self.player.rect):
                bullet.kill()
                if self.player.take_damage(now):
                    spawn_particles(self.particles, self.player.rect.center, ORANGE, PARTICLE_COUNT_DAMAGE)

    def _update_survival_score(self, now):
        if now - self.last_survival_score >= SCORE_SURVIVE_TICK_MS:
            self.last_survival_score = now
            self.score += SCORE_SURVIVE

    # ------------------------------------------------------------------ draw

    def draw(self):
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
        bg = self._backgrounds.get(self.current_level, self._backgrounds[1])
        self.background_x = (self.background_x - BACKGROUND_SCROLL_SPEED) % SCREEN_WIDTH
        x = int(self.background_x)
        self.screen.blit(bg, (x - SCREEN_WIDTH, 0))
        self.screen.blit(bg, (x, 0))

    def _draw_overlay(self):
        now     = pygame.time.get_ticks()
        seconds = (now - self.started_at) // 1000
        diff    = DIFFICULTY_SETTINGS[self.current_level]

        if self.state == "transition":
            elapsed = now - self.transition_start
            if elapsed < TRANSITION_FADE_START:
                alpha = 255
            else:
                fade = (elapsed - TRANSITION_FADE_START) / (TRANSITION_DURATION - TRANSITION_FADE_START)
                alpha = int(255 * max(0.0, 1.0 - fade))
            self.ui.draw_level_transition(self.screen, self._next_level, alpha)

        elif self.state == "playing":
            self.ui.draw_hud(self.screen, self.player.hp, self.joker.hp,
                             self.score, seconds,
                             level=self.current_level,
                             max_joker_hp=diff["joker_hp"])

        elif self.state == "menu":
            self.ui.draw_menu_with_difficulty(self.screen, self.selected_difficulty)

        elif self.state == "game_over":
            self.ui.draw_hud(self.screen, 0, self.joker.hp, self.score, seconds,
                             level=self.current_level, max_joker_hp=diff["joker_hp"])
            self.ui.draw_end(self.screen, False, self.score)

        elif self.state == "victory":
            self.ui.draw_hud(self.screen, self.player.hp, 0, self.score, seconds,
                             level=self.current_level, max_joker_hp=diff["joker_hp"])
            self.ui.draw_end(self.screen, True, self.score)

        elif self.state == "final_win":
            self.ui.draw_final_win(self.screen, self.total_score)

    # ------------------------------------------------------------------ loop

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
        pygame.quit()
