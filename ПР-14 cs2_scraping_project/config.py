# config.py — настройки под источник HLTV CS2 World Ranking
import os

# ── Источник ─────────────────────────────────────────────────────────────────
SOURCE_NAME = 'HLTV CS2 World Ranking'
BASE_URL    = 'https://egamersworld.com/counterstrike/teams/ranking/hltv'

# ── Пути к файлам ─────────────────────────────────────────────────────────────
DATA_DIR   = os.path.join(os.path.dirname(__file__), 'data')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
SNAPSHOT_1 = os.path.join(DATA_DIR, 'snapshot_1.csv')   # Европа / СНГ
SNAPSHOT_2 = os.path.join(DATA_DIR, 'snapshot_2.csv')   # Америка

# ── HTTP-настройки ────────────────────────────────────────────────────────────
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/124.0.0.0 Safari/537.36'
    ),
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}
REQUEST_DELAY = 1.5   # секунд между запросами (уважение к серверу)
TIMEOUT       = 15    # таймаут одного запроса в секундах

# ── Поля CSV ──────────────────────────────────────────────────────────────────
CSV_FIELDS = ['world_rank', 'team_name', 'points', 'region', 'rank_tier', 'scraped_at']

# ── Создать папки, если не существуют ────────────────────────────────────────
os.makedirs(DATA_DIR,   exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
