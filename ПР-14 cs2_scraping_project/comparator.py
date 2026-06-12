# comparator.py — сравнение двух срезов данных CS2-рейтинга
import pandas as pd
import matplotlib.pyplot as plt
import os
from config import SNAPSHOT_1, SNAPSHOT_2, OUTPUT_DIR, SOURCE_NAME

plt.rcParams.update({
    'font.family':       'DejaVu Sans',
    'font.size':         11,
    'figure.dpi':        120,
    'axes.spines.top':   False,
    'axes.spines.right': False,
})


# ─────────────────────────────────────────────────────────────────────────────
def load_both(path1: str = SNAPSHOT_1, path2: str = SNAPSHOT_2):
    """
    Загрузить оба CSV и добавить метку среза.

    Args:
        path1 (str): путь к Срезу 1 (Европа/СНГ).
        path2 (str): путь к Срезу 2 (Америка).

    Returns:
        tuple[pd.DataFrame, pd.DataFrame]: (df1, df2)
    """
    df1 = pd.read_csv(path1)
    df2 = pd.read_csv(path2)

    df1['snapshot'] = 'Европа / СНГ'
    df2['snapshot'] = 'Америка'

    for df in (df1, df2):
        df['points']     = pd.to_numeric(df['points'],     errors='coerce').fillna(0).astype(int)
        df['world_rank'] = pd.to_numeric(df['world_rank'], errors='coerce').fillna(0).astype(int)

    print(f'[i] Срез 1 (Европа/СНГ): {len(df1)} строк')
    print(f'[i] Срез 2 (Америка):    {len(df2)} строк')
    return df1, df2


# ─────────────────────────────────────────────────────────────────────────────
def compare_numeric(df1: pd.DataFrame, df2: pd.DataFrame, col: str = 'points') -> pd.DataFrame:
    """
    Сравнить описательную статистику числового поля между срезами.

    Args:
        df1, df2 (pd.DataFrame): два среза.
        col (str): имя числового поля.

    Returns:
        pd.DataFrame: таблица статистики по двум срезам.
    """
    stats = pd.DataFrame({
        'Европа / СНГ': df1[col].describe().round(1),
        'Америка':      df2[col].describe().round(1),
    })
    print(f'\n=== Сравнение «{col}» между срезами ===')
    print(stats.to_string())
    return stats


# ─────────────────────────────────────────────────────────────────────────────
def compare_top_teams(df1: pd.DataFrame, df2: pd.DataFrame, n: int = 5) -> dict:
    """
    Сравнить топ-N команд по очкам в каждом срезе.

    Args:
        df1, df2 (pd.DataFrame): два среза.
        n (int): сколько команд сравнивать.

    Returns:
        dict: {'top1': list, 'top2': list, 'common': set}
    """
    top1 = set(df1.nlargest(n, 'points')['team_name'].tolist())
    top2 = set(df2.nlargest(n, 'points')['team_name'].tolist())

    print(f'\n=== Топ-{n} команд по срезам ===')
    print(f'  Срез 1 (Европа/СНГ): {sorted(top1)}')
    print(f'  Срез 2 (Америка):    {sorted(top2)}')
    print(f'  Общие команды:       {sorted(top1 & top2) or "нет общих"}')

    return {'top1': list(top1), 'top2': list(top2), 'common': top1 & top2}


# ─────────────────────────────────────────────────────────────────────────────
def compare_tier_distribution(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:
    """
    Сравнить распределение по тир-категориям между срезами.

    Args:
        df1, df2 (pd.DataFrame): два среза.

    Returns:
        pd.DataFrame: сводная таблица.
    """
    def pct(df):
        c = df['rank_tier'].value_counts()
        return (c / len(df) * 100).round(1)

    result = pd.DataFrame({
        'Европа / СНГ': pct(df1),
        'Америка':      pct(df2),
    }).fillna(0)

    print('\n=== Сравнение тир-распределения (%) ===')
    print(result.to_string())
    return result


# ─────────────────────────────────────────────────────────────────────────────
def plot_comparison_bar(df1: pd.DataFrame, df2: pd.DataFrame, n: int = 5) -> str:
    """
    Grouped bar chart: очки топ-N команд из обоих срезов рядом.

    Args:
        df1, df2 (pd.DataFrame): два среза.
        n (int): сколько команд из каждого среза показать.

    Returns:
        str: путь к сохранённому PNG.
    """
    teams1 = df1.nlargest(n, 'points')['team_name'].tolist()
    teams2 = df2.nlargest(n, 'points')['team_name'].tolist()

    # Объединяем без дублей, сохраняя порядок
    all_teams = teams1 + [t for t in teams2 if t not in teams1]

    pts1 = [
        int(df1[df1['team_name'] == t]['points'].values[0])
        if t in df1['team_name'].values else 0
        for t in all_teams
    ]
    pts2 = [
        int(df2[df2['team_name'] == t]['points'].values[0])
        if t in df2['team_name'].values else 0
        for t in all_teams
    ]

    x = range(len(all_teams))
    w = 0.38

    fig, ax = plt.subplots(figsize=(12, 6))

    b1 = ax.bar([i - w / 2 for i in x], pts1, w,
                label='Европа / СНГ', color='#1E3A8A', edgecolor='white')
    b2 = ax.bar([i + w / 2 for i in x], pts2, w,
                label='Америка',      color='#059669', edgecolor='white')

    for bar in list(b1) + list(b2):
        h = bar.get_height()
        if h > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2, h + 5,
                str(int(h)), ha='center', va='bottom', fontsize=8,
            )

    ax.set_xticks(list(x))
    ax.set_xticklabels(all_teams, rotation=20, ha='right')
    ax.set_ylabel('Очки HLTV')
    ax.set_title(
        f'Сравнение очков: Европа/СНГ vs Америка — {SOURCE_NAME}',
        pad=15, fontsize=13,
    )
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.3)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'comparison.png')
    fig.savefig(path, bbox_inches='tight', dpi=120)
    plt.close(fig)
    print(f'[✓] Сохранён: {path}')
    return path


# ─────────────────────────────────────────────────────────────────────────────
def run_comparison() -> dict:
    """
    Запустить полное сравнение двух срезов.

    Returns:
        dict: все результаты сравнения.
    """
    df1, df2    = load_both()
    stats       = compare_numeric(df1, df2, col='points')
    top_diff    = compare_top_teams(df1, df2, n=5)
    tier_diff   = compare_tier_distribution(df1, df2)
    chart_path  = plot_comparison_bar(df1, df2, n=5)

    return {
        'df1':        df1,
        'df2':        df2,
        'stats':      stats,
        'top_diff':   top_diff,
        'tier_diff':  tier_diff,
        'chart_path': chart_path,
    }


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    results = run_comparison()
