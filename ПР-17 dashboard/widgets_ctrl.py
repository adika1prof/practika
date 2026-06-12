"""
widgets_ctrl.py — виджеты Slider, RadioButtons, Button + callback-логика.
Вариант улучшения B: кнопка «Сохранить» экспортирует PNG.
Цвета под морскую тему.
"""

import os
import threading
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button

from config import NUMERIC_COLS, DEFAULT_COL, PALETTE, TITLE, DATE_COL
from data_loader import filter_by_period, get_date_labels
from plots import plot_line, plot_histogram, plot_scatter, plot_pie, clear_axes


def setup_widgets(fig, axes_plots: dict, df_full):
    """
    Создать все виджеты, зарегистрировать callback'и.
    Возвращает словарь виджетов — ОБЯЗАТЕЛЬНО сохранять в переменную.
    """
    n       = len(df_full)
    ax_line = axes_plots['line']
    ax_hist = axes_plots['hist']
    ax_scat = axes_plots['scat']
    ax_pie  = axes_plots['pie']

    ax_sl_start = fig.add_axes([0.08, 0.11, 0.38, 0.025])
    ax_sl_end   = fig.add_axes([0.08, 0.06, 0.38, 0.025])
    ax_radio    = fig.add_axes([0.56, 0.03, 0.16, 0.14])
    ax_reset    = fig.add_axes([0.76, 0.07, 0.09, 0.04])
    ax_save_btn = fig.add_axes([0.87, 0.07, 0.10, 0.04])

    sl_start = Slider(ax=ax_sl_start, label='Начало',
                      valmin=0, valmax=n - 1, valinit=0, valstep=1,
                      color=PALETTE[1])
    sl_end   = Slider(ax=ax_sl_end, label='Конец',
                      valmin=0, valmax=n - 1, valinit=n - 1, valstep=1,
                      color=PALETTE[0])
    radio    = RadioButtons(ax=ax_radio, labels=list(NUMERIC_COLS.keys()),
                            activecolor=PALETTE[0])
    btn_reset = Button(ax_reset, 'Сброс', color='#D6EEF8', hovercolor=PALETTE[3])
    btn_save  = Button(ax_save_btn, ' Сохранить', color='#D6EEF8', hovercolor=PALETTE[3])

    # Подписи дат под слайдером
    date_labels = get_date_labels(df_full, n=6)
    for i, lbl in enumerate(date_labels):
        fig.text(0.08 + i * 0.076, 0.145, lbl,
                 fontsize=6.5, ha='center', color=PALETTE[0])

    fig.text(0.06, 0.175, 'УПРАВЛЕНИЕ ДАШБОРДОМ',
             fontsize=8, fontweight='bold', color=PALETTE[5], fontfamily='monospace')
    fig.text(0.06, 0.155, '── Диапазон дат ─────────────────────────────',
             fontsize=7, color=PALETTE[1])
    fig.text(0.54, 0.175, 'ПОКАЗАТЕЛЬ',
             fontsize=8, fontweight='bold', color=PALETTE[5], fontfamily='monospace')

    def redraw():
        start = int(sl_start.val)
        end   = int(sl_end.val)
        if start >= end - 9:
            end = min(start + 10, n - 1)
            sl_end.set_val(end)

        df_filt   = filter_by_period(df_full, start, end)
        col_label = radio.value_selected
        col_key   = NUMERIC_COLS[col_label]

        # ─── ИСПРАВЛЕНИЕ НАЛОЖЕНИЯ COLORBAR ────────────────────────────────
        # Находим и удаляем старые шкалы (colorbar), чтобы они не наслаивались
        for ax in fig.axes[:]:
            if ax not in [ax_line, ax_hist, ax_scat, ax_pie, 
                          ax_sl_start, ax_sl_end, ax_radio, ax_reset, ax_save_btn]:
                ax.remove()
        # ───────────────────────────────────────────────────────────────────

        d_from = df_filt[DATE_COL].min().strftime('%d.%m.%Y')
        d_to   = df_filt[DATE_COL].max().strftime('%d.%m.%Y')
        fig.suptitle(
            f'{TITLE}\n'
            f'[{d_from} — {d_to}]   │   Показатель: {col_label}   │   n={len(df_filt)}',
            fontsize=11, fontweight='bold', y=0.99, color='#023E8A',
        )

        clear_axes([ax_line, ax_hist, ax_scat, ax_pie])
        plot_line     (ax_line, df_filt, col_key, col_label)
        plot_histogram(ax_hist, df_filt, col_key, col_label)
        plot_scatter  (ax_scat, df_filt, col_key, col_label)
        plot_pie      (ax_pie,  df_filt, col_key, col_label)
        fig.canvas.draw_idle()

    def on_reset(event):
        sl_start.reset()
        sl_end.reset()
        redraw()

    def on_save(event):
        os.makedirs('output', exist_ok=True)
        ts   = datetime.now().strftime('%Y%m%d_%H%M%S')
        path = f'output/dashboard_{ts}.png'
        fig.savefig(path, dpi=150, bbox_inches='tight',
                    facecolor='white', edgecolor='none')
        print(f'[✓] Сохранено: {path}')
        fig.suptitle(f'✓  Сохранено: {path}',
                     fontsize=11, fontweight='bold', color='#0077B6', y=0.99)
        fig.canvas.draw_idle()
        threading.Timer(2.0, redraw).start()

    sl_start.on_changed(lambda val: redraw())
    sl_end.on_changed(  lambda val: redraw())
    radio.on_clicked(   lambda lbl: redraw())
    btn_reset.on_clicked(on_reset)
    btn_save.on_clicked(on_save)

    return {'sl_start': sl_start, 'sl_end': sl_end,
            'radio': radio, 'btn_reset': btn_reset, 'btn_save': btn_save}