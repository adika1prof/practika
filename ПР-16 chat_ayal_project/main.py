"""
main.py — точка входа: запускает весь пайплайн анализа.

Порядок:
    1. Загрузить и распарсить WhatsApp TXT
    2. Базовая статистика
    3. Текстовый анализ: слова, эмодзи, биграммы
    4. Все обязательные графики
    5. Word clouds (общий + по участникам)
    6. Углублённый анализ («Хронобиолог»)
    7. Вывести сводную таблицу метрик
"""
import warnings
warnings.filterwarnings('ignore')

from loader import load_chat, print_sample
from analyzer import (messages_per_sender, activity_by_hour,
                      activity_last_30_days, avg_message_length,
                      media_breakdown, general_stats)
from text_processor import (get_top_words, extract_emojis, bigrams,
                             get_all_text_for_wordcloud, lexical_diversity,
                             avg_response_time)
from visualizer import (plot_hourly_activity, plot_daily_activity,
                        plot_top_emoji, plot_sender_share,
                        plot_heatmap, plot_cumulative, plot_monthly_activity)
from wordcloud_gen import generate_wordcloud, generate_wordcloud_per_sender
from angle_analysis import (plot_heatmap_per_sender, find_night_owls,
                             find_early_birds, plot_activity_pattern_comparison,
                             plot_yearly_heatmap)


def main():
    print('=' * 60)
    print('  АНАЛИЗ WHATSAPP ПЕРЕПИСКИ')
    print('  Дисциплина: Алгоритмизация и программирование')
    print('=' * 60)

    # ─── 1. Загрузка данных ────────────────────────────────────
    print('\n[ШАГИ 1] Загрузка и парсинг данных...')
    df = load_chat()
    print_sample(df, n=3)

    # ─── 2. Базовая статистика ────────────────────────────────
    print('\n[ШАГ 2] Базовая статистика...')
    sender_counts = messages_per_sender(df)
    by_hour = activity_by_hour(df)
    by_day = activity_last_30_days(df)
    msg_length = avg_message_length(df)
    media = media_breakdown(df)
    stats = general_stats(df)

    # ─── 3. Текстовый анализ ─────────────────────────────────
    print('\n[ШАГ 3] Текстовый анализ...')
    word_counter = get_top_words(df, n=20)
    emoji_counter = extract_emojis(df)
    bigrams(df, n=10)
    lexical_diversity(df)
    avg_response_time(df)

    # ─── 4. Обязательные графики ──────────────────────────────
    print('\n[ШАГ 4] Построение обязательных графиков...')
    plot_hourly_activity(by_hour)
    plot_daily_activity(by_day)
    if emoji_counter:
        plot_top_emoji(emoji_counter, n=10)
    plot_sender_share(sender_counts)

    # ─── 5. Word Clouds ──────────────────────────────────────
    print('\n[ШАГ 5] Генерация Word Clouds...')
    all_text = get_all_text_for_wordcloud(df)
    generate_wordcloud(all_text, 'wordcloud_all.png',
                       colormap='plasma', title='Облако слов — вся переписка')
    generate_wordcloud_per_sender(df, top_n_senders=2)

    # ─── 6. Угол: Хронобиолог + дополнительные ───────────────
    print('\n[ШАГ 6] Углублённый анализ (угол «Хронобиолог»)...')
    plot_heatmap(df)
    plot_heatmap_per_sender(df)
    find_night_owls(df)
    find_early_birds(df)
    plot_activity_pattern_comparison(df)
    plot_cumulative(df)
    plot_monthly_activity(df)
    plot_yearly_heatmap(df)

    # ─── 7. Итоговая сводка ──────────────────────────────────
    print('\n' + '=' * 60)
    print('  СВОДНАЯ ТАБЛИЦА МЕТРИК')
    print('=' * 60)
    top_words_list = word_counter.most_common(3)
    top_emoji_list = emoji_counter.most_common(3) if emoji_counter else []

    summary = {
        'Всего сообщений': stats['total_messages'],
        'Период': f"{stats['date_from']} → {stats['date_to']}",
        'Самый активный участник': stats['most_active'],
        'Его доля, %': f"{stats['most_active_count']/stats['total_messages']*100:.1f}%",
        'Час пиковой активности': f"{stats['peak_hour']}:00",
        'Среднее сообщений/день': stats['avg_per_day'],
        'Топ-1 слово': top_words_list[0][0] if top_words_list else '—',
        'Топ-1 эмодзи': top_emoji_list[0][0] if top_emoji_list else '—',
        'Всего слов': stats['total_words'],
        'Дней с сообщениями': stats['total_days'],
    }

    for k, v in summary.items():
        print(f'  {k:<35}: {v}')

    print('\n[✓] Анализ завершён! Все файлы в папке output/')


if __name__ == '__main__':
    main()
