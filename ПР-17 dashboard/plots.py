"""
plots.py — четыре функции построения графиков для fashion-дашборда.
Тема: Морская / Холодная (Blues, Teals, White)
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from config import PALETTE, HIST_BINS, SCATTER_ALPHA, PIE_BINS, DATE_COL


def clear_axes(axes: list) -> None:
    """Очистить список Axes перед перерисовкой."""
    for ax in axes:
        ax.cla()


# ── График 1: Линейный с rolling-средним ────────────────────────────────────
def plot_line(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Линейный график col по дате.
    Заливка под кривой создаёт «морской» эффект.
    Скользящее среднее (12 точек) + аннотация максимума.
    """
    if df.empty or col not in df.columns:
        ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                transform=ax.transAxes, fontsize=12, color=PALETTE[0])
        return

    # Фоновая заливка под графиком — «волна»
    ax.fill_between(df[DATE_COL], df[col],
                    alpha=0.12, color=PALETTE[1])
    ax.plot(df[DATE_COL], df[col],
            color=PALETTE[1], alpha=0.55, linewidth=1.0, label='Значения')

    window  = min(12, len(df))
    rolling = df[col].rolling(window, min_periods=1).mean()
    ax.plot(df[DATE_COL], rolling,
            color=PALETTE[0], linewidth=2.4, label=f'Среднее ({window} точек)')

    ax.set_title(f'Динамика: {label}', fontweight='bold', pad=10,
                 fontsize=10, color=PALETTE[5])
    ax.set_xlabel('')
    ax.set_ylabel(label, fontsize=8, color=PALETTE[5])
    ax.legend(loc='upper left', fontsize=7, framealpha=0.75)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.tick_params(axis='x', rotation=30, labelsize=7)
    ax.tick_params(axis='y', labelsize=7)

    # Аннотация максимума бирюзовым акцентом
    if df[col].notna().any():
        idx_max = df[col].idxmax()
        ax.annotate(
            f'max = {df.loc[idx_max, col]:.1f}',
            xy=(df.loc[idx_max, DATE_COL], df.loc[idx_max, col]),
            xytext=(12, -18), textcoords='offset points',
            fontsize=7, color=PALETTE[4],
            arrowprops=dict(arrowstyle='->', color=PALETTE[4], lw=1.3),
        )


# ── График 2: Гистограмма с mean/median + skew ───────────────────────────────
def plot_histogram(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Гистограмма распределения col.
    Градиентный эффект через несколько полупрозрачных слоёв.
    Вертикальные линии mean (тёмно-синий) и median (бирюзовый).
    Аннотация асимметрии (skew).
    """
    data = df[col].dropna()
    if data.empty:
        ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                transform=ax.transAxes, fontsize=12)
        return

    ax.hist(data, bins=HIST_BINS, color=PALETTE[2],
            edgecolor='white', linewidth=0.6, alpha=0.80)

    mean_val   = data.mean()
    median_val = data.median()
    skew_val   = data.skew()

    ax.axvline(mean_val,   color=PALETTE[0], linewidth=2.2,
               linestyle='--', label=f'mean = {mean_val:.1f}')
    ax.axvline(median_val, color=PALETTE[4], linewidth=2.2,
               linestyle=':',  label=f'median = {median_val:.1f}')

    skew_txt = 'правый скос (luxury)' if skew_val > 1 else (
               'левый скос' if skew_val < -1 else 'симметрично')
    ax.text(0.97, 0.96, f'skew = {skew_val:.2f}\n{skew_txt}',
            transform=ax.transAxes, fontsize=7, ha='right', va='top',
            color=PALETTE[5],
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#E0F4FF',
                      edgecolor=PALETTE[1], linewidth=0.9))

    ax.set_title(f'Распределение: {label}', fontweight='bold', pad=10,
                 fontsize=10, color=PALETTE[5])
    ax.set_xlabel(label, fontsize=8, color=PALETTE[5])
    ax.set_ylabel('Частота', fontsize=8, color=PALETTE[5])
    ax.legend(fontsize=7, framealpha=0.75)
    ax.tick_params(labelsize=7)


# ── График 3: Scatter plot с линией тренда ───────────────────────────────────
def plot_scatter(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Scatter plot col по временному индексу.
    Цветовая карта 'YlGnBu': светло-жёлтый (низкие) → тёмно-синий (высокие).
    Линия тренда + текстовая интерпретация знака k.
    """
    data = df[col].dropna()
    if data.empty:
        ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                transform=ax.transAxes, fontsize=12)
        return

    normed = (data - data.min()) / (data.max() - data.min() + 1e-9)

    sc = ax.scatter(
        range(len(data)), data.values,
        c=normed, cmap='YlGnBu',
        vmin=0.0, vmax=1.0,
        alpha=SCATTER_ALPHA, s=24,
        edgecolors=PALETTE[0], linewidths=0.2,
    )

    # Цветовая шкала справа
    cbar = plt.colorbar(sc, ax=ax, pad=0.02, fraction=0.03)
    cbar.set_label('Норм. значение', fontsize=6, color=PALETTE[5])
    cbar.ax.tick_params(labelsize=6)

    # Линия тренда
    z     = np.polyfit(range(len(data)), data.values, 1)
    trend = np.poly1d(z)(range(len(data)))
    ax.plot(range(len(data)), trend,
            color=PALETTE[4], linewidth=2.2,
            linestyle='--', label=f'Тренд  k = {z[0]:+.2f}')

    direction = '↑ рост' if z[0] > 0.05 else ('↓ спад' if z[0] < -0.05 else '→ стабильно')
    ax.text(0.97, 0.05, direction, transform=ax.transAxes,
            fontsize=9, ha='right', va='bottom',
            fontweight='bold', color=PALETTE[0])

    ax.set_title(f'Разброс с трендом: {label}', fontweight='bold', pad=10,
                 fontsize=10, color=PALETTE[5])
    ax.set_xlabel('Индекс записи', fontsize=8, color=PALETTE[5])
    ax.set_ylabel(label, fontsize=8, color=PALETTE[5])
    ax.legend(fontsize=7, framealpha=0.75)
    ax.tick_params(labelsize=7)


# ── График 4: Pie chart по квантильным диапазонам ───────────────────────────
def _fmt_interval(interval) -> str:
    """Форматировать pd.Interval в читаемую строку: '64 – 603'."""
    lo, hi = interval.left, interval.right
    if hi > 100:
        return f'{lo:,.0f} – {hi:,.0f}'
    return f'{lo:.1f} – {hi:.1f}'


def plot_pie(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Pie chart по квантильным бинам.
    Цвета — градиент от светло-голубого к тёмно-синему (морская тема).
    """
    data = df[col].dropna()
    if data.empty:
        ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                transform=ax.transAxes, fontsize=12)
        return

    try:
        cats = pd.qcut(data, q=PIE_BINS, duplicates='drop')
    except ValueError:
        cats = pd.cut(data, bins=PIE_BINS)

    counts = cats.value_counts().sort_index()
    labels = [_fmt_interval(i) for i in counts.index]

    # Морской градиент: от светлого к насыщенному
    ocean_colors = ['#ADE8F4', '#48CAE4', '#0096C7', '#023E8A']
    pie_colors   = ocean_colors[:len(counts)]

    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=labels,
        autopct='%1.1f%%',
        colors=pie_colors,
        startangle=90,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2.5},
        pctdistance=0.78,
        labeldistance=1.12,
        textprops={'fontsize': 7.5, 'color': PALETTE[5]},
    )
    for at in autotexts:
        at.set_fontsize(7.5)
        at.set_color('white')
        at.set_fontweight('bold')

    ax.set_title(f'Доли диапазонов: {label}', fontweight='bold', pad=10,
                 fontsize=10, color=PALETTE[5])
