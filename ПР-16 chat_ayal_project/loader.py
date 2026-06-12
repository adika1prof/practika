"""
loader.py — загрузка и парсинг WhatsApp TXT-экспорта.
WhatsApp экспортирует чат в формате:
[ДД.ММ.ГГГГ, ЧЧ:ММ:СС] Имя: Текст
"""
import re
import pandas as pd
from config import DATA_PATH, SENDER_ALIASES

# Паттерн WhatsApp: [14.09.2022, 07:53:01] Имя: текст
WA_PATTERN = re.compile(
    r'\[(\d{2}\.\d{2}\.\d{4}), (\d{2}:\d{2}:\d{2})\] ([^:]+): (.*)'
)

# Системные сообщения, которые нужно пропустить
SYSTEM_PATTERNS = [
    'Сообщения и звонки защищены',
    'изображение отсутствует',
    'стикер не добавлен',
    'аудио не добавлено',
    'видео не добавлено',
    'файл не добавлен',
    'GIF не добавлен',
    'контакт не добавлен',
    'отключили расширенную',
    'включили расширенную',
    '<Медиафайл не добавлен>',
    'null',
]


def is_system(text: str) -> bool:
    """Проверить, является ли сообщение системным уведомлением."""
    return any(p.lower() in text.lower() for p in SYSTEM_PATTERNS)


def load_chat(path: str = DATA_PATH, anonymize: bool = True) -> pd.DataFrame:
    """
    Загрузить WhatsApp TXT-экспорт и вернуть pandas DataFrame.

    Параметры:
        path (str): путь к _chat.txt
        anonymize (bool): заменить имена на псевдонимы

    Возвращает:
        pd.DataFrame с колонками: id, date, sender, text + производные
    """
    rows = []
    current_msg = None

    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # Убрать невидимые Unicode-символы (WhatsApp добавляет \u200e и др.)
            line = re.sub(r'[\u200e\u200f\u202a-\u202e]', '', line)

            match = WA_PATTERN.match(line)
            if match:
                # Сохранить предыдущее сообщение
                if current_msg:
                    rows.append(current_msg)
                date_str, time_str, sender, text = match.groups()
                current_msg = {
                    'date_str': f"{date_str} {time_str}",
                    'sender': sender.strip(),
                    'text': text.strip(),
                }
            elif current_msg:
                # Многострочное сообщение — продолжение предыдущей строки
                current_msg['text'] += ' ' + line

    if current_msg:
        rows.append(current_msg)

    df = pd.DataFrame(rows)
    print(f'[i] Всего строк разобрано: {len(df)}')

    # Фильтровать системные сообщения и пустые
    df = df[~df['text'].apply(is_system)].copy()
    df = df[df['text'].str.strip() != ''].copy()
    df = df.reset_index(drop=True)
    df['id'] = df.index + 1

    print(f'[i] После фильтрации: {len(df)} сообщений')

    # Приведение типов
    df['date'] = pd.to_datetime(df['date_str'], format='%d.%m.%Y %H:%M:%S')
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.date
    df['hour'] = df['date'].dt.hour
    df['weekday'] = df['date'].dt.day_name()
    df['weekday_num'] = df['date'].dt.weekday
    df['text_len'] = df['text'].str.len()
    df['word_count'] = df['text'].str.split().str.len().fillna(0).astype(int)

    # Тип медиа (WhatsApp помечает медиа особым образом)
    df['media_type'] = 'text'

    # Анонимизация
    if anonymize:
        df['sender'] = df['sender'].replace(SENDER_ALIASES)

    print(f'[i] Период: {df["date"].min().date()} → {df["date"].max().date()}')
    print(f'[i] Участников: {df["sender"].nunique()}')
    print(f'[i] Уникальные участники: {df["sender"].unique().tolist()}')

    return df


def print_sample(df: pd.DataFrame, n: int = 5) -> None:
    """Напечатать первые n строк для проверки парсинга."""
    print('\n=== Первые сообщения (после анонимизации) ===')
    for _, row in df.head(n).iterrows():
        print(f"  [{row['date']}] {row['sender']}: {row['text'][:60]}")
