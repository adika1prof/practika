"""
analyzer.py — статистический анализ переписки.
Все функции принимают DataFrame из loader.py и возвращают
pandas Series/DataFrame с результатами.
"""
import pandas as pd


def messages_per_sender(df: pd.DataFrame) -> pd.Series:
    """
    Топ участников по количеству сообщений.

    Возвращает:
        pd.Series: количество сообщений на участника (по убыванию)
    """
    counts = df['sender'].value_counts()
    pct = (counts / len(df) * 100).round(1)
    result = pd.DataFrame({'Сообщений': counts, 'Доля, %': pct})
    print('\n=== Топ участников ===')
    print(result.to_string())
    return counts


def activity_by_hour(df: pd.DataFrame) -> pd.Series:
    """
    Распределение сообщений по часу суток (0–23).

    Возвращает:
        pd.Series: количество сообщений по каждому часу
    """
    by_hour = df.groupby('hour').size()
    by_hour = by_hour.reindex(range(24), fill_value=0)
    peak_hour = by_hour.idxmax()
    print(f'\n[i] Пик активности: {peak_hour}:00–{peak_hour + 1}:00 '
          f'({by_hour[peak_hour]} сообщений)')
    print(f'[i] Самое тихое время: {by_hour.idxmin()}:00')
    return by_hour


def activity_last_30_days(df: pd.DataFrame) -> pd.Series:
    """
    Активность по дням за последние 30 дней.

    Возвращает:
        pd.Series: количество сообщений по каждому дню
    """
    last_date = df['date'].max().date()
    cutoff = pd.Timestamp(last_date) - pd.Timedelta(days=29)
    recent = df[df['date'] >= cutoff]
    by_day = recent.groupby('day').size()
    print(f'\n[i] Последние 30 дней: {len(by_day)} дней с сообщениями')
    print(f'[i] Среднее сообщений/день: {by_day.mean():.1f}')
    print(f'[i] Максимум за день: {by_day.max()} ({by_day.idxmax()})')
    return by_day


def avg_message_length(df: pd.DataFrame) -> pd.DataFrame:
    """
    Средняя длина сообщения по участнику (символов и слов).

    Возвращает:
        pd.DataFrame: статистика avg_chars, avg_words, total_msgs по участнику
    """
    text_only = df[df['text'].str.len() > 0]
    stats = text_only.groupby('sender').agg(
        avg_chars=('text_len', 'mean'),
        avg_words=('word_count', 'mean'),
        total_msgs=('id', 'count')
    ).round(1).sort_values('total_msgs', ascending=False)
    print('\n=== Длина сообщений по участнику ===')
    print(stats.to_string())
    return stats


def media_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """
    Разбивка типов сообщений.

    Возвращает:
        pd.DataFrame: количество по типу медиа
    """
    breakdown = df['media_type'].value_counts()
    print('\n=== Типы сообщений ===')
    print(breakdown.to_string())
    return breakdown


def general_stats(df: pd.DataFrame) -> dict:
    """
    Общая сводка переписки — ключевые числа для таблицы в отчёте.

    Возвращает:
        dict: словарь с агрегированными метриками
    """
    total_words = df['word_count'].sum()
    by_hour = df.groupby('hour').size()
    stats = {
        'total_messages': len(df),
        'total_words': int(total_words),
        'unique_senders': df['sender'].nunique(),
        'date_from': df['date'].min().strftime('%d.%m.%Y'),
        'date_to': df['date'].max().strftime('%d.%m.%Y'),
        'avg_per_day': round(len(df) / df['day'].nunique(), 1),
        'most_active': df['sender'].value_counts().idxmax(),
        'peak_hour': int(by_hour.idxmax()),
        'total_days': df['day'].nunique(),
        'most_active_count': int(df['sender'].value_counts().iloc[0]),
    }
    print('\n=== Общая статистика ===')
    for k, v in stats.items():
        print(f'  {k}: {v}')
    return stats
