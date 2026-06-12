import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'data', '_chat.txt')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

# Анонимизация: реальные имена → псевдонимы
SENDER_ALIASES = {
    'Аялушка': 'Участник А',
    'Адиюша':  'Участник Б',
}

os.makedirs(OUTPUT_DIR, exist_ok=True)
