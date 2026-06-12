"""
main.py — точка входа дашборда «От масс-маркета до тяжёлого люкса».

Запуск:
    cd dashboard
    python main.py
"""

import matplotlib.pyplot as plt
import matplotlib as mpl

from config import STYLE, FIG_SIZE, TITLE, DEFAULT_COL, NUMERIC_COLS
from data_loader import load_and_prepare
from plots import plot_line, plot_histogram, plot_scatter, plot_pie
from widgets_ctrl import setup_widgets

# ── 1. Стиль ────────────────────────────────────────────────────────────────
plt.style.use(STYLE)

mpl.rcParams.update({
    'axes.facecolor':    '#F0F8FF',   # очень светлый голубой фон графиков
    'figure.facecolor':  '#FFFFFF',
    'axes.spines.top':   False,
    'axes.spines.right': False,
    'axes.edgecolor':    '#ADE8F4',
    'grid.color':        '#D6EEF8',
    'grid.linewidth':    0.7,
    'font.family':       'DejaVu Sans',
})

# ── 2. Данные ────────────────────────────────────────────────────────────────
df = load_and_prepare()
print(df.head())
# ── 3. Figure ────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(
    nrows=2, ncols=2,
    figsize=FIG_SIZE,
    gridspec_kw={'hspace': 0.42, 'wspace': 0.35, 'bottom': 0.22},
)

# Морской заголовок
fig.patch.set_facecolor('#FFFFFF')
fig.suptitle(TITLE, fontsize=12, fontweight='bold', y=0.99, color='#023E8A')

# Тонкая линия-разделитель
import matplotlib.lines as mlines
fig.add_artist(mlines.Line2D(
    [0.04, 0.96], [0.20, 0.20],
    transform=fig.transFigure,
    color='#00B4D8', linewidth=1.0,
))

ax_line, ax_hist = axes[0]
ax_scat, ax_pie  = axes[1]

axes_dict = {'line': ax_line, 'hist': ax_hist, 'scat': ax_scat, 'pie': ax_pie}

# ── 4. Начальная отрисовка ───────────────────────────────────────────────────
default_label = {v: k for k, v in NUMERIC_COLS.items()}[DEFAULT_COL]
plot_line     (ax_line, df, DEFAULT_COL, default_label)
plot_histogram(ax_hist, df, DEFAULT_COL, default_label)
plot_scatter  (ax_scat, df, DEFAULT_COL, default_label)
plot_pie      (ax_pie,  df, DEFAULT_COL, default_label)

# ── 5. Виджеты ───────────────────────────────────────────────────────────────
widgets = setup_widgets(fig, axes_dict, df)

# ── 6. Показать ──────────────────────────────────────────────────────────────
plt.show()
