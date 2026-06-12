"""
angle_analysis.py — углублённый анализ: «Хронобиолог» + «Аналитик роста».

Исследовательский вопрос:
    «Когда наиболее активна каждая сторона переписки и как изменялась
    интенсивность общения на протяжении всего периода?»
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
from config import OUTPUT_DIR

DAYS_RU = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
PALETTE = ['#1A56DB', '#E11D48', '#059669', '#D97706']


def plot_heatmap_per_sender(df) -> str:
    """
    Тепловая карта для каждого участника: день × час.

    Показывает хронобиологический профиль каждого собеседника —
    в какое время суток и дни недели каждый пишет больше всего.

    Параметры:
        df: DataFrame с колонками 'sender', 'weekday_num', 'hour'

    Возвращает:
        str: путь к сохранённому PNG
    """
    senders = df['sender'].value_counts().head(2).index.tolist()
    fig, axes = plt.subplots(1, len(senders), figsize=(16, 6))
    if len(senders) == 1:
        axes = [axes]

    for ax, sender in zip(axes, senders):
        sub = df[df['sender'] == sender]
        matrix = np.zeros((7, 24), dtype=int)
        for _, row in sub.iterrows():
            matrix[row['weekday_num'], row['hour']] += 1

        im = ax.imshow(matrix, cmap='YlOrRd', aspect='auto')
        ax.set_yticks(range(7))
        ax.set_yticklabels(DAYS_RU, fontsize=10)
        ax.set_xticks(range(0, 24, 2))
        ax.set_xticklabels([f'{h}:00' for h in range(0, 24, 2)],
                            rotation=45, fontsize=8)
        ax.set_title(f'{sender}', fontsize=12, fontweight='bold')
        plt.colorbar(im, ax=ax, label='Сообщений')

    fig.suptitle('Хронобиологический профиль участников\n(день × час)',
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'heatmap_per_sender.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def find_night_owls(df) -> None:
    """
    Кто пишет чаще в ночное время (0:00–5:00)?

    Параметры:
        df: DataFrame с колонками 'hour', 'sender'
    """
    night = df[df['hour'].between(0, 5)]
    if night.empty:
        print('[i] Ночных сообщений нет')
        return
    print('\n=== «Совы» чата (0:00–5:00) ===')
    print(night['sender'].value_counts().to_string())
    print(f'Всего ночных сообщений: {len(night)} '
          f'({len(night) / len(df) * 100:.1f}%)')


def find_early_birds(df) -> None:
    """
    Кто пишет чаще рано утром (5:00–8:00)?

    Параметры:
        df: DataFrame с колонками 'hour', 'sender'
    """
    early = df[df['hour'].between(5, 8)]
    if early.empty:
        print('[i] Ранних утренних сообщений нет')
        return
    print('\n=== «Жаворонки» чата (5:00–8:00) ===')
    print(early['sender'].value_counts().to_string())
    print(f'Всего ранних сообщений: {len(early)} '
          f'({len(early) / len(df) * 100:.1f}%)')


def plot_activity_pattern_comparison(df) -> str:
    """
    Сравнение часовых профилей активности двух участников на одном графике.

    Параметры:
        df: DataFrame с колонками 'sender', 'hour'

    Возвращает:
        str: путь к сохранённому PNG
    """
    senders = df['sender'].value_counts().head(2).index.tolist()
    fig, ax = plt.subplots(figsize=(13, 5))

    for i, sender in enumerate(senders):
        sub = df[df['sender'] == sender]
        by_hour = sub.groupby('hour').size().reindex(range(24), fill_value=0)
        # Нормализовать до процентов от собственных сообщений
        pct = by_hour / by_hour.sum() * 100
        ax.plot(range(24), pct.values, color=PALETTE[i], linewidth=2.5,
                marker='o', markersize=4, label=sender, alpha=0.9)
        ax.fill_between(range(24), pct.values, alpha=0.1, color=PALETTE[i])

    ax.set_xlabel('Час суток', fontsize=12)
    ax.set_ylabel('Доля сообщений участника, %', fontsize=12)
    ax.set_title('Сравнение хронопрофилей участников', fontsize=14,
                 fontweight='bold', pad=15)
    ax.set_xticks(range(24))
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, linestyle='--')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'chronoprofile_comparison.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def plot_yearly_heatmap(df) -> str:
    """
    Тепловая карта в стиле GitHub: день года × час активности (агрегировано по неделям).
    Показывает плотность переписки по всему периоду.

    Параметры:
        df: DataFrame с колонкой 'date', 'day'

    Возвращает:
        str: путь к сохранённому PNG
    """
    # Группировка по неделям
    df2 = df.copy()
    df2['week'] = df2['date'].dt.isocalendar().week.astype(int)
    df2['year'] = df2['date'].dt.year
    df2['dow'] = df2['date'].dt.dayofweek  # 0=пн

    by_day = df.groupby('day').size().reset_index()
    by_day.columns = ['day', 'count']
    by_day['day'] = pd.to_datetime(by_day['day'])
    by_day['dow'] = by_day['day'].dt.dayofweek
    by_day['week_num'] = (by_day['day'] - by_day['day'].min()).dt.days // 7

    total_weeks = by_day['week_num'].max() + 1
    matrix = np.zeros((7, total_weeks))
    for _, row in by_day.iterrows():
        matrix[int(row['dow']), int(row['week_num'])] = row['count']

    fig, ax = plt.subplots(figsize=(min(total_weeks // 4, 20), 4))
    im = ax.imshow(matrix, cmap='Greens', aspect='auto', interpolation='nearest')
    ax.set_yticks(range(7))
    ax.set_yticklabels(DAYS_RU, fontsize=9)
    ax.set_xlabel('Номер недели от начала переписки', fontsize=10)
    ax.set_title('Интенсивность переписки по неделям', fontsize=13,
                 fontweight='bold', pad=12)
    plt.colorbar(im, ax=ax, label='Сообщений')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'yearly_heatmap.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path
