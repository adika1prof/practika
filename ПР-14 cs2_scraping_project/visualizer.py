# visualizer.py — три графика для анализа CS2-рейтинга
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pandas as pd
import os
from config import OUTPUT_DIR, SOURCE_NAME

# Единый стиль для всех графиков
plt.rcParams.update({
    'font.family':        'DejaVu Sans',
    'font.size':          11,
    'figure.dpi':         120,
    'axes.spines.top':    False,
    'axes.spines.right':  False,
})

# Цветовая палитра в синих тонах (тематика CS2)
COLORS = [
    '#1E3A8A', '#2563EB', '#3B82F6', '#60A5FA', '#93C5FD',
    '#1D4ED8', '#1E40AF', '#BFDBFE', '#DBEAFE', '#EFF6FF',
]


# ─────────────────────────────────────────────────────────────────────────────
def plot_bar_points(df: pd.DataFrame, n: int = 10) -> str:
    """
    График 1: горизонтальная столбчатая диаграмма — очки топ-N команд.

    Args:
        df (pd.DataFrame): данные рейтинга.
        n (int): сколько команд показать.

    Returns:
        str: путь к сохранённому PNG.
    """
    top = df.nlargest(n, 'points').iloc[::-1]   # сортируем: лидер сверху

    fig, ax = plt.subplots(figsize=(10, 6))

    bars = ax.barh(
        top['team_name'], top['points'],
        color=COLORS[:n][::-1], edgecolor='white', height=0.65,
    )

    # Числа на барах
    for bar in bars:
        ax.text(
            bar.get_width() + 8,
            bar.get_y() + bar.get_height() / 2,
            f'{int(bar.get_width())}',
            va='center', ha='left', fontsize=9,
        )

    ax.set_xlabel('Очки HLTV')
    ax.set_title(f'Топ-{n} команд по очкам — {SOURCE_NAME}', pad=15, fontsize=13)
    ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'bar_chart.png')
    fig.savefig(path, bbox_inches='tight', dpi=120)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────────────────────
def plot_pie_regions(df: pd.DataFrame) -> str:
    """
    График 2: круговая диаграмма — доля команд по регионам.

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        str: путь к сохранённому PNG.
    """
    counts = df['region'].value_counts()

    fig, ax = plt.subplots(figsize=(8, 8))

    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        autopct='%1.1f%%',
        colors=COLORS[:len(counts)],
        startangle=140,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        pctdistance=0.82,
    )
    for t in autotexts:
        t.set_fontsize(10)
        t.set_fontweight('bold')

    ax.set_title(
        f'Распределение команд по регионам — {SOURCE_NAME}',
        pad=20, fontsize=13,
    )

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'pie_chart.png')
    fig.savefig(path, bbox_inches='tight', dpi=120)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────────────────────
def plot_scatter_rank_points(df: pd.DataFrame) -> str:
    """
    График 3: scatter plot — зависимость очков от позиции в рейтинге.
    Показывает нелинейное «обрушение» очков после 1-го места.

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        str: путь к сохранённому PNG.
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.scatter(
        df['world_rank'], df['points'],
        color='#1E3A8A', s=90, alpha=0.85, edgecolors='white', linewidth=0.8,
        zorder=3,
    )

    # Подписи команд рядом с точками
    for _, row in df.iterrows():
        ax.annotate(
            row['team_name'],
            (row['world_rank'], row['points']),
            fontsize=7.5, ha='left', va='bottom',
            xytext=(4, 4), textcoords='offset points',
        )

    ax.set_xlabel('Место в рейтинге (world_rank)')
    ax.set_ylabel('Очки HLTV')
    ax.set_title(
        'Зависимость очков от позиции — крутое падение после #1',
        pad=15, fontsize=13,
    )
    ax.grid(axis='y', linestyle='--', alpha=0.4)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'scatter_rank_points.png')
    fig.savefig(path, bbox_inches='tight', dpi=120)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────────────────────
def run_visualizer(df: pd.DataFrame) -> dict:
    """
    Построить все три графика и вернуть пути к файлам.

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        dict: {'bar': path, 'pie': path, 'scatter': path}
    """
    bar_path     = plot_bar_points(df, n=10)
    pie_path     = plot_pie_regions(df)
    scatter_path = plot_scatter_rank_points(df)

    return {
        'bar':     bar_path,
        'pie':     pie_path,
        'scatter': scatter_path,
    }


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import pandas as pd
    from config import SNAPSHOT_1

    df = pd.read_csv(SNAPSHOT_1)
    df['points']     = pd.to_numeric(df['points'],     errors='coerce').fillna(0).astype(int)
    df['world_rank'] = pd.to_numeric(df['world_rank'], errors='coerce').fillna(0).astype(int)

    paths = run_visualizer(df)
    print('\nГрафики сохранены:')
    for name, p in paths.items():
        print(f'  {name}: {p}')
