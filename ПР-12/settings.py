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
# Level 2 — dark night bricks
BRICK_L2 = (60, 80, 50)
BRICK_L2_DARK = (30, 50, 25)
# Level 3 — hellfire bricks
BRICK_L3 = (160, 55, 20)
BRICK_L3_DARK = (80, 20, 5)
SKY_DARK = (8, 14, 28)
HUD_BG = (13, 17, 24)
LEVEL_YELLOW = (255, 220, 0)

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

# Joker  (single gun sprite — always in attack pose)
JOKER_SIZE = (94, 118)
JOKER_START = (800, GROUND_Y)
JOKER_HIT_FLASH_MS = 180
JOKER_SHOOT_BASE_COOLDOWN = 1400
JOKER_SHOOT_MIN_COOLDOWN = 560
JOKER_SHOOT_STEP = 170
JOKER_AIM_RANDOM_Y = 95
JOKER_GUN_POSE_MS = 260

# Projectiles
BATARANG_SIZE = (52, 40)
BATARANG_SPEED = 18        # fast enough to cross full screen
BATARANG_COOLDOWN_MS = 430
BATARANG_ROTATION_STEP = 22
BULLET_SIZE = (24, 9)
BULLET_SPEED_BASE = 6.2
BULLET_SPEED_STEP = 0.65
BULLET_COLOR = (230, 230, 82)
BULLET_OUTLINE = (80, 58, 16)

# ── Level 1 platform layout (original Gotham night)
# Each tuple: (x, y, width, height)
GROUND_Y_PX = GROUND_Y
PLATFORM_RECTS_L1 = (
    (0,   GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y),  # ground
    (90,  392, 220, 28),   # left low
    (374, 334, 215, 28),   # middle mid
    (640, 286, 210, 28),   # right high
)

# ── Level 2 platform layout (starry Gotham night — pipes & towers)
# Wider gaps, two floating islands + a tall right tower shelf
PLATFORM_RECTS_L2 = (
    (0,   GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y),  # ground
    (60,  420, 180, 26),   # left low  (under the pipe section)
    (310, 350, 170, 26),   # centre-left mid
    (530, 290, 155, 26),   # centre-right high
    (730, 370, 170, 26),   # right low shelf
)

# ── Level 3 platform layout (burning factory — lava below, danger high)
# Asymmetric: one very high left ledge, a middle cliff, right ground shelf
PLATFORM_RECTS_L3 = (
    (0,   GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y),  # ground
    (40,  340, 160, 26),   # far left high
    (280, 420, 130, 26),   # left-centre low
    (460, 300, 180, 26),   # centre high
    (700, 390, 200, 26),   # right mid
    (820, 260, 120, 26),   # far right top
)

PLATFORM_RECTS = PLATFORM_RECTS_L1   # default (used as fallback)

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

# ── Difficulty / level settings
DIFFICULTY_SETTINGS = {
    1: {
        "joker_hp": 5,
        "player_hp": 5,
        "bullet_speed_base": 6.2,
        "bullet_speed_step": 0.65,
        "shoot_base_cooldown": 1400,
        "shoot_min_cooldown": 560,
        "joker_move_speed": 2.8,
        "ricochet": False,
        "sine_bullets": False,
        "smart_aim": False,
        "platform_rects": PLATFORM_RECTS_L1,
        "brick_color": BRICK,
        "brick_dark": BRICK_DARK,
    },
    2: {
        "joker_hp": 7,
        "player_hp": 4,
        "bullet_speed_base": 8.1,
        "bullet_speed_step": 0.85,
        "shoot_base_cooldown": 1000,
        "shoot_min_cooldown": 400,
        "joker_move_speed": 3.8,
        "ricochet": True,
        "sine_bullets": False,
        "smart_aim": False,
        "platform_rects": PLATFORM_RECTS_L2,
        "brick_color": BRICK_L2,
        "brick_dark": BRICK_L2_DARK,
    },
    3: {
        "joker_hp": 10,
        "player_hp": 3,
        "bullet_speed_base": 10.0,
        "bullet_speed_step": 1.0,
        "shoot_base_cooldown": 700,
        "shoot_min_cooldown": 280,
        "joker_move_speed": 5.0,
        "ricochet": True,
        "sine_bullets": True,
        "smart_aim": True,
        "platform_rects": PLATFORM_RECTS_L3,
        "brick_color": BRICK_L3,
        "brick_dark": BRICK_L3_DARK,
    },
}
