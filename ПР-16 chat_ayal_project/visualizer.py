"""
visualizer.py — построение всех обязательных графиков.
Каждая функция сохраняет PNG в OUTPUT_DIR и возвращает путь.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pandas as pd
import numpy as np
import os
from config import OUTPUT_DIR

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'figure.dpi': 120,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linestyle': '--',
})

PALETTE = ['#1A56DB', '#0891B2', '#7C3AED', '#D97706', '#059669', '#E11D48']
DAYS_RU = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']


def plot_hourly_activity(by_hour: pd.Series) -> str:
    """
    График активности по часам суток (0–23).

    Параметры:
        by_hour (pd.Series): индекс — час (0-23), значения — кол-во сообщений

    Возвращает:
        str: путь к сохранённому PNG
    """
    fig, ax = plt.subplots(figsize=(12, 5))
    bars = ax.bar(by_hour.index, by_hour.values,
                  color=PALETTE[0], alpha=0.85, edgecolor='white')
    peak = by_hour.idxmax()
    bars[peak].set_color('#E11D48')
    bars[peak].set_alpha(1.0)

    ax.set_xlabel('Час суток', fontsize=12)
    ax.set_ylabel('Количество сообщений', fontsize=12)
    ax.set_title('Активность по часам суток', fontsize=14,
                 fontweight='bold', pad=15)
    ax.set_xticks(range(24))
    ax.annotate(f'Пик: {peak}:00\n({int(by_hour[peak])} сообщений)',
                xy=(peak, by_hour[peak]),
                xytext=(peak + 1.5, by_hour[peak] * 0.85),
                arrowprops=dict(arrowstyle='->', color='black'),
                fontsize=9, ha='left')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'activity_hours.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def plot_daily_activity(by_day: pd.Series) -> str:
    """
    График активности по дням за последние 30 дней со скользящим средним.

    Параметры:
        by_day (pd.Series): индекс — дата, значения — кол-во сообщений

    Возвращает:
        str: путь к сохранённому PNG
    """
    fig, ax = plt.subplots(figsize=(14, 5))
    dates = [pd.Timestamp(d) for d in by_day.index]
    ax.fill_between(dates, by_day.values, alpha=0.25, color=PALETTE[1])
    ax.plot(dates, by_day.values, color=PALETTE[1], linewidth=1.5,
            marker='o', markersize=3, label='Сообщений в день')
    rolling = by_day.rolling(7, min_periods=1).mean()
    ax.plot(dates, rolling.values, color=PALETTE[5], linewidth=2.5,
            linestyle='--', label='Скользящее среднее (7 дней)')
    ax.set_xlabel('Дата', fontsize=12)
    ax.set_ylabel('Сообщений', fontsize=12)
    ax.set_title('Активность по дням (последние 30 дней)', fontsize=14,
                 fontweight='bold', pad=15)
    ax.legend(fontsize=10)
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'activity_days.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def plot_top_emoji(emoji_counter, n: int = 10) -> str:
    """
    Горизонтальный bar chart топ-N эмодзи с отрисовкой цветных символов.

    Параметры:
        emoji_counter (Counter): эмодзи → частота
        n (int): сколько показать

    Возвращает:
        str: путь к сохранённому PNG или '' если эмодзи нет
    """
    top = emoji_counter.most_common(n)
    if not top:
        print('[!] Эмодзи не найдены')
        return ''
    emojis, counts = zip(*top)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.Set2(np.linspace(0, 1, len(top)))
    
    y_pos = np.arange(len(top))
    bars = ax.barh(y_pos, list(counts), color=colors, edgecolor='white', height=0.65)
    
    for bar in bars:
        ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height() / 2,
                str(int(bar.get_width())), va='center', ha='left', fontsize=10)
                
    ax.set_xlabel('Количество использований', fontsize=12)
    ax.set_title(f'Топ-{n} эмодзи в переписке', fontsize=14, fontweight='bold', pad=15)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(['' for _ in emojis])  # Оставляем метки пустыми для Pillow
    ax.invert_yaxis()
    
    # Регулируем отступ слева, чтобы избежать обрезки эмодзи
    plt.tight_layout()
    fig.subplots_adjust(left=0.15) 

    path = os.path.join(OUTPUT_DIR, 'top_emoji.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)

    # --- Отрисовка цветных эмодзи поверх готового PNG ---
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        sys_emoji_font = "C:\\Windows\\Fonts\\seguiemj.ttf"
        if not os.path.exists(sys_emoji_font):
            print("[!] Шрифт Segoe UI Emoji не найден, эмодзи могут не отобразиться")
            return path
            
        img = Image.open(path).convert('RGBA')
        draw = ImageDraw.Draw(img)
        
        scale = 130 / fig.dpi 
        emoji_font = ImageFont.truetype(sys_emoji_font, int(22 * scale))
        
        for i, em in enumerate(emojis):
            y_coord = y_pos[i]
            
            # Конвертируем координаты Matplotlib в пиксели изображения
            display_y = fig.bbox.ymax - ax.transData.transform((0, y_coord))[1]
            pixel_y = int(display_y * scale) - int(11 * scale)
            pixel_x = int(ax.bbox.xmin * scale) - int(45 * scale)
            
            # Рисуем эмодзи во внутреннем формате с цветом
            draw.text((pixel_x, pixel_y), em, font=emoji_font, embedded_color=True)

        img.save(path)
        print(f'[✓] Цветные эмодзи успешно нанесены на график')
    except Exception as e:
        print(f'[!] Ошибка отрисовки эмодзи через Pillow: {e}')

    return path


def plot_sender_share(sender_counts: pd.Series, top_n: int = 6) -> str:
    """
    Комбинированный график (bar + pie) доли сообщений по участникам.

    Параметры:
        sender_counts (pd.Series): участник → кол-во сообщений
        top_n (int): сколько участников отобразить

    Возвращает:
        str: путь к сохранённому PNG
    """
    data = sender_counts.head(top_n)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    colors = PALETTE[:len(data)]

    axes[0].barh(data.index, data.values, color=colors, height=0.6)
    axes[0].set_xlabel('Сообщений', fontsize=11)
    axes[0].set_title('Количество сообщений по участнику', fontweight='bold')
    axes[0].invert_yaxis()
    for i, (idx, val) in enumerate(data.items()):
        axes[0].text(val + 10, i, str(val), va='center', fontsize=9)

    axes[1].pie(data.values, labels=data.index, autopct='%1.1f%%',
                colors=colors, startangle=140,
                wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    axes[1].set_title('Доля сообщений', fontweight='bold')

    plt.suptitle('Actивность участников переписки', fontsize=14,
                 fontweight='bold', y=1.02)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'sender_activity.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def plot_heatmap(df) -> str:
    """
    Тепловая карта активности: день недели × час суток.

    Параметры:
        df: DataFrame с колонками 'weekday_num', 'hour'

    Возвращает:
        str: путь к сохранённому PNG
    """
    matrix = np.zeros((7, 24), dtype=int)
    for _, row in df.iterrows():
        matrix[row['weekday_num'], row['hour']] += 1

    fig, ax = plt.subplots(figsize=(15, 6))
    im = ax.imshow(matrix, cmap='YlOrRd', aspect='auto')
    ax.set_yticks(range(7))
    ax.set_yticklabels(DAYS_RU, fontsize=12)
    ax.set_xticks(range(24))
    ax.set_xticklabels([f'{h}:00' for h in range(24)],
                       rotation=45, fontsize=8)
    ax.set_title('Тепловая карта активности: день недели × час суток',
                 fontsize=14, fontweight='bold', pad=15)
    plt.colorbar(im, ax=ax, label='Кол-во сообщений')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'heatmap.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def plot_cumulative(df) -> str:
    """
    Кумулятивный рост числа сообщений и скользящее среднее.

    Параметры:
        df: DataFrame с колонкой 'day'

    Возвращает:
        str: путь к сохранённому PNG
    """
    by_day = df.groupby('day').size()
    cumulative = by_day.cumsum()
    rolling_7 = by_day.rolling(7, min_periods=1).mean()
    dates = [pd.Timestamp(d) for d in by_day.index]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True)

    ax1.fill_between(dates, cumulative.values, alpha=0.35, color='#1A56DB')
    ax1.plot(dates, cumulative.values, color='#1A56DB', linewidth=2)
    ax1.set_ylabel('Накоплено сообщений', fontsize=11)
    ax1.set_title('Кумулятивный рост переписки', fontweight='bold', fontsize=13)

    ax2.plot(dates, by_day.values, alpha=0.35, color='#7C3AED',
             linewidth=1, label='По дням')
    ax2.plot(dates, rolling_7.values, color='#7C3AED', linewidth=2.5,
             label='Скользящее среднее (7 дней)')
    ax2.set_ylabel('Сообщений в день', fontsize=11)
    ax2.set_xlabel('Дата', fontsize=11)
    ax2.legend(fontsize=10)
    ax2.tick_params(axis='x', rotation=45)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'cumulative.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


def plot_monthly_activity(df) -> str:
    """
    Активность по месяцам за весь период переписки.

    Параметры:
        df: DataFrame с колонками 'year', 'month', 'sender'

    Возвращает:
        str: путь к сохранённому PNG
    """
    df2 = df.copy()
    df2['ym'] = df2['date'].dt.to_period('M')
    monthly = df2.groupby(['ym', 'sender']).size().unstack(fill_value=0)

    fig, ax = plt.subplots(figsize=(16, 6))
    monthly.plot(kind='bar', ax=ax, color=PALETTE[:len(monthly.columns)],
                 alpha=0.85, edgecolor='white', width=0.8)
    ax.set_xlabel('Месяц', fontsize=12)
    ax.set_ylabel('Сообщений', fontsize=12)
    ax.set_title('Активность по месяцам', fontsize=14,
                 fontweight='bold', pad=15)
    ax.tick_params(axis='x', rotation=45)
    ax.legend(title='Участник', fontsize=9)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'monthly_activity.png')
    fig.savefig(path, bbox_inches='tight', dpi=130)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path