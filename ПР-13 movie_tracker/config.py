# config.py
import os

# Название приложения
APP_NAME = 'Трекер фильмов 🎬'

# База данных
DB_NAME = 'movies.db'
DB_PATH = os.path.join(os.path.dirname(__file__), DB_NAME)

# Flask
SECRET_KEY = 'kino-tracker-super-secret-key-2024'
DEBUG = True
