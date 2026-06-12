# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from markupsafe import escape  # для демонстрации XSS-защиты (Часть 3)
from config import APP_NAME, SECRET_KEY, DEBUG
from database import (
    init_db, get_all_movies, get_movie_by_id,
    add_movie, update_movie, delete_movie,
    toggle_status, get_stats
)

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Словари для читаемых названий
GENRE_LABELS = {
    'action':    'Боевик',
    'comedy':    'Комедия',
    'drama':     'Драма',
    'horror':    'Ужасы',
    'sci-fi':    'Фантастика',
    'thriller':  'Триллер',
    'animation': 'Анимация',
    'documentary': 'Документальный',
    'romance':   'Романтика',
    'other':     'Другое',
}

STATUS_LABELS = {
    'queue':    '📋 В очереди',
    'watching': '▶️ Смотрю',
    'watched':  '✅ Просмотрено',
}


# ── Главная страница ─────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
def index():
    """Главная: список фильмов + форма добавления."""
    if request.method == 'POST':
        title        = request.form.get('title', '').strip()
        genre        = request.form.get('genre', 'other')
        status       = request.form.get('status', 'queue')
        rating_raw   = request.form.get('rating', '').strip()
        watched_date = request.form.get('watched_date', '').strip()
        note         = request.form.get('note', '').strip()

        errors = []
        if not title:
            errors.append('Поле «Название» обязательно.')
        if len(title) > 200:
            errors.append('Название не должно превышать 200 символов.')
        if genre not in GENRE_LABELS:
            errors.append('Недопустимый жанр.')
        if status not in STATUS_LABELS:
            errors.append('Недопустимый статус.')

        rating = None
        if rating_raw:
            try:
                rating = int(rating_raw)
                if not (1 <= rating <= 10):
                    errors.append('Рейтинг должен быть от 1 до 10.')
            except ValueError:
                errors.append('Рейтинг должен быть числом.')

        if errors:
            for err in errors:
                flash(err, 'error')
        else:
            add_movie(title, genre, status, rating, watched_date, note)
            flash(f'Фильм «{title}» добавлен!', 'success')

        return redirect(url_for('index'))  # POST → Redirect → GET

    movies = get_all_movies()
    return render_template('index.html',
                           movies=movies,
                           app_name=APP_NAME,
                           genre_labels=GENRE_LABELS,
                           status_labels=STATUS_LABELS)


# ── Редактирование фильма ────────────────────────────────────
@app.route('/edit/<int:movie_id>', methods=['GET', 'POST'])
def edit(movie_id):
    """GET: форма редактирования. POST: сохранить изменения."""
    movie = get_movie_by_id(movie_id)
    if not movie:
        flash('Фильм не найден.', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        title        = request.form.get('title', '').strip()
        genre        = request.form.get('genre', 'other')
        status       = request.form.get('status', 'queue')
        rating_raw   = request.form.get('rating', '').strip()
        watched_date = request.form.get('watched_date', '').strip()
        note         = request.form.get('note', '').strip()

        errors = []
        if not title:
            errors.append('Поле «Название» обязательно.')
        if genre not in GENRE_LABELS:
            errors.append('Недопустимый жанр.')
        if status not in STATUS_LABELS:
            errors.append('Недопустимый статус.')

        rating = None
        if rating_raw:
            try:
                rating = int(rating_raw)
                if not (1 <= rating <= 10):
                    errors.append('Рейтинг должен быть от 1 до 10.')
            except ValueError:
                errors.append('Рейтинг должен быть числом.')

        if errors:
            for err in errors:
                flash(err, 'error')
            return render_template('edit.html',
                                   movie=movie,
                                   app_name=APP_NAME,
                                   genre_labels=GENRE_LABELS,
                                   status_labels=STATUS_LABELS)
        else:
            update_movie(movie_id, title, genre, status, rating, watched_date, note)
            flash(f'Фильм «{title}» обновлён!', 'success')
            return redirect(url_for('index'))

    return render_template('edit.html',
                           movie=movie,
                           app_name=APP_NAME,
                           genre_labels=GENRE_LABELS,
                           status_labels=STATUS_LABELS)


# ── Статистика ───────────────────────────────────────────────
@app.route('/stats')
def stats():
    """Страница /stats: агрегированные данные из БД."""
    data = get_stats()
    return render_template('stats.html',
                           data=data,
                           app_name=APP_NAME,
                           genre_labels=GENRE_LABELS)


# ── Удаление (с подтверждением) ──────────────────────────────
@app.route('/delete/<int:movie_id>', methods=['GET', 'POST'])
def delete(movie_id):
    """GET: страница подтверждения. POST: выполнить удаление."""
    movie = get_movie_by_id(movie_id)
    if not movie:
        flash('Фильм не найден.', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        title = movie['title']
        delete_movie(movie_id)
        flash(f'Фильм «{title}» удалён.', 'info')
        return redirect(url_for('index'))

    return render_template('confirm_delete.html',
                           movie=movie,
                           app_name=APP_NAME)


# ── Переключение статуса ─────────────────────────────────────
@app.route('/toggle/<int:movie_id>')
def toggle(movie_id):
    """Переключить статус фильма по кругу."""
    toggle_status(movie_id)
    return redirect(url_for('index'))


# ── XSS Демонстрация ─────────────────────────────────────────
@app.route('/xss-demo')
def xss_demo():
    """Демонстрация работы escape() из markupsafe."""
    payload = "<script>alert('XSS атака!')</script>"
    unsafe = payload
    safe_escaped = escape(payload)
    return render_template('xss_demo.html',
                           unsafe=unsafe,
                           safe_escaped=safe_escaped,
                           app_name=APP_NAME)


if __name__ == '__main__':
    init_db()       # создать таблицу при первом запуске
    app.run(debug=DEBUG)
