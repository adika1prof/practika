# analyzer.py — анализ данных CS2-рейтинга через pandas
import pandas as pd
from config import SNAPSHOT_1


# ─────────────────────────────────────────────────────────────────────────────
def load_data(filepath: str) -> pd.DataFrame:
    """
    Загрузить CSV и выполнить базовую очистку данных.

    Args:
        filepath (str): путь к CSV-файлу.

    Returns:
        pd.DataFrame: очищенный датафрейм.
    """
    df = pd.read_csv(filepath)
    print(f'\n[i] Загружено {len(df)} строк, {len(df.columns)} колонок')
    print(f'[i] Колонки: {list(df.columns)}')
    print(f'[i] Пропущенные значения:\n{df.isnull().sum()}')

    # Заполнить пропуски в текстовых полях
    df['region']    = df['region'].fillna('Unknown')
    df['rank_tier'] = df['rank_tier'].fillna('Тир-2')

    # Убедиться, что числовые поля — числовые
    df['world_rank'] = pd.to_numeric(df['world_rank'], errors='coerce').fillna(0).astype(int)
    df['points']     = pd.to_numeric(df['points'],     errors='coerce').fillna(0).astype(int)

    return df


# ─────────────────────────────────────────────────────────────────────────────
def top_by_region(df: pd.DataFrame, n: int = 5) -> pd.Series:
    """
    Топ-N регионов по числу команд в датафрейме.

    Args:
        df (pd.DataFrame): данные рейтинга.
        n (int): сколько регионов показать.

    Returns:
        pd.Series: регион → количество команд, отсортировано по убыванию.
    """
    top = df['region'].value_counts().head(n)
    print(f'\n=== Топ-{n} регионов по числу команд ===')
    print(top.to_string())
    return top


# ─────────────────────────────────────────────────────────────────────────────
def points_gap(df: pd.DataFrame) -> dict:
    """
    Рассчитать разрыв очков между лидером (#1) и командой на 10-м месте.

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        dict: {'leader': int, 'tenth': int, 'gap': int}
    """
    leader_row = df[df['world_rank'] == 1]
    tenth_row  = df[df['world_rank'] == 10]

    if leader_row.empty or tenth_row.empty:
        print('[!] Не найдены команды с рангом 1 или 10 — проверь данные')
        return {}

    leader = int(leader_row['points'].iloc[0])
    tenth  = int(tenth_row['points'].iloc[0])
    gap    = leader - tenth

    print(f'\n=== Разрыв очков: лидер vs 10-е место ===')
    print(f'  Лидер (#1):   {leader_row["team_name"].iloc[0]} — {leader} очков')
    print(f'  10-е место:   {tenth_row["team_name"].iloc[0]} — {tenth} очков')
    print(f'  Разрыв:       {gap} очков ({gap / leader * 100:.1f}% от максимума)')

    return {'leader': leader, 'tenth': tenth, 'gap': gap}


# ─────────────────────────────────────────────────────────────────────────────
def tier_distribution(df: pd.DataFrame) -> pd.Series:
    """
    Распределение команд по тир-категориям (Тир-1 / Тир-2).

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        pd.Series: тир → доля в процентах.
    """
    counts = df['rank_tier'].value_counts()
    pct    = (counts / len(df) * 100).round(1)

    print('\n=== Распределение по тир-категориям ===')
    for tier, cnt in counts.items():
        print(f'  {tier}: {cnt} команд ({pct[tier]:.1f}%)')

    return pct


# ─────────────────────────────────────────────────────────────────────────────
def points_stats(df: pd.DataFrame) -> pd.Series:
    """
    Описательная статистика по полю 'points'.

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        pd.Series: count, mean, std, min, 25%, 50% (медиана), 75%, max.
    """
    stats = df['points'].describe()
    print('\n=== Описательная статистика по очкам ===')
    print(stats.round(1).to_string())

    mean   = stats['mean']
    median = stats['50%']
    if mean > 0:
        print(f'\n  Среднее:  {mean:.1f}')
        print(f'  Медиана:  {median:.1f}')
        print(f'  Асимметрия: {"правосторонняя (mean > median)" if mean > median else "левосторонняя (mean < median)"}')

    return stats


# ─────────────────────────────────────────────────────────────────────────────
def mean_points_by_tier(df: pd.DataFrame) -> pd.Series:
    """
    Среднее количество очков в разбивке по тир-категории.

    Args:
        df (pd.DataFrame): данные рейтинга.

    Returns:
        pd.Series: тир → среднее очков.
    """
    means = df.groupby('rank_tier')['points'].mean().sort_values(ascending=False)
    print('\n=== Среднее очков по тир-категории ===')
    print(means.round(1).to_string())
    return means


# ─────────────────────────────────────────────────────────────────────────────
def top_n_teams(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Топ-N команд по очкам.

    Args:
        df (pd.DataFrame): данные рейтинга.
        n (int): количество команд.

    Returns:
        pd.DataFrame: отфильтрованная и отсортированная таблица.
    """
    top = df.nlargest(n, 'points')[['world_rank', 'team_name', 'points', 'region', 'rank_tier']]
    print(f'\n=== Топ-{n} команд по очкам ===')
    print(top.to_string(index=False))
    return top


# ─────────────────────────────────────────────────────────────────────────────
def run_analysis(filepath: str = SNAPSHOT_1) -> dict:
    """
    Запустить полный анализ и вернуть все результаты.

    Args:
        filepath (str): путь к CSV.

    Returns:
        dict: все результаты анализа.
    """
    df         = load_data(filepath)
    top_regs   = top_by_region(df, n=5)
    gap        = points_gap(df)
    tier_pct   = tier_distribution(df)
    stats      = points_stats(df)
    tier_means = mean_points_by_tier(df)
    top_teams  = top_n_teams(df, n=10)

    return {
        'df':          df,
        'top_regions': top_regs,
        'gap':         gap,
        'tier_pct':    tier_pct,
        'stats':       stats,
        'tier_means':  tier_means,
        'top_teams':   top_teams,
    }


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    results = run_analysis()
