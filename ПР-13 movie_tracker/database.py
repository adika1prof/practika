# database.py
import sqlite3
from config import DB_PATH


def get_connection():
    """Вернуть соединение с БД. Row factory даёт доступ к полям по имени."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # позволяет row['field_name']
    return conn


def init_db():
    """Создать таблицу если её нет. Вызывается при первом запуске."""
    conn = get_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT    NOT NULL,
            genre        TEXT    NOT NULL DEFAULT 'other',
            status       TEXT    NOT NULL DEFAULT 'queue',
            rating       INTEGER,
            watched_date TEXT,
            note         TEXT,
            created_at   TEXT    DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    conn.commit()
    conn.close()


# ── CRUD-функции ────────────────────────────────────────────

def get_all_movies():
    """Получить все фильмы, сортировка: сначала смотрю, потом очередь, потом просмотрено."""
    conn = get_connection()
    movies = conn.execute('''
        SELECT * FROM movies
        ORDER BY
            CASE status
                WHEN 'watching' THEN 1
                WHEN 'queue'    THEN 2
                WHEN 'watched'  THEN 3
            END,
            created_at DESC
    ''').fetchall()
    conn.close()
    return movies


def get_movie_by_id(movie_id):
    """Получить один фильм по ID."""
    conn = get_connection()
    movie = conn.execute('SELECT * FROM movies WHERE id = ?', (movie_id,)).fetchone()
    conn.close()
    return movie


def add_movie(title, genre, status, rating, watched_date, note):
    """Добавить новый фильм. Параметризованный запрос — защита от SQL-инъекций."""
    conn = get_connection()
    conn.execute(
        '''INSERT INTO movies (title, genre, status, rating, watched_date, note)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (title, genre, status, rating or None, watched_date or None, note or None)
    )
    conn.commit()
    conn.close()


def update_movie(movie_id, title, genre, status, rating, watched_date, note):
    """Обновить данные фильма."""
    conn = get_connection()
    conn.execute(
        '''UPDATE movies
           SET title=?, genre=?, status=?, rating=?, watched_date=?, note=?
           WHERE id=?''',
        (title, genre, status, rating or None, watched_date or None, note or None, movie_id)
    )
    conn.commit()
    conn.close()


def delete_movie(movie_id):
    """Удалить фильм по ID."""
    conn = get_connection()
    conn.execute('DELETE FROM movies WHERE id = ?', (movie_id,))
    conn.commit()
    conn.close()


def toggle_status(movie_id):
    """Переключить статус: queue → watching → watched → queue."""
    conn = get_connection()
    current = conn.execute('SELECT status FROM movies WHERE id = ?', (movie_id,)).fetchone()
    if current:
        cycle = {'queue': 'watching', 'watching': 'watched', 'watched': 'queue'}
        new_status = cycle.get(current['status'], 'queue')
        conn.execute('UPDATE movies SET status = ? WHERE id = ?', (new_status, movie_id))
        conn.commit()
    conn.close()


def get_stats():
    """Вернуть агрегированную статистику для страницы /stats."""
    conn = get_connection()

    total    = conn.execute('SELECT COUNT(*) FROM movies').fetchone()[0]
    watched  = conn.execute("SELECT COUNT(*) FROM movies WHERE status='watched'").fetchone()[0]
    watching = conn.execute("SELECT COUNT(*) FROM movies WHERE status='watching'").fetchone()[0]
    queue    = conn.execute("SELECT COUNT(*) FROM movies WHERE status='queue'").fetchone()[0]

    avg_rating = conn.execute(
        "SELECT ROUND(AVG(rating), 1) FROM movies WHERE rating IS NOT NULL"
    ).fetchone()[0]

    by_genre = conn.execute('''
        SELECT genre, COUNT(*) as cnt
        FROM movies
        GROUP BY genre
        ORDER BY cnt DESC
    ''').fetchall()

    top_rated = conn.execute('''
        SELECT title, rating, genre
        FROM movies
        WHERE rating IS NOT NULL
        ORDER BY rating DESC
        LIMIT 5
    ''').fetchall()

    conn.close()
    return {
        'total':      total,
        'watched':    watched,
        'watching':   watching,
        'queue':      queue,
        'avg_rating': avg_rating,
        'by_genre':   by_genre,
        'top_rated':  top_rated,
    }
