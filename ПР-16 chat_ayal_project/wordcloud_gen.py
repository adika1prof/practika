"""
wordcloud_gen.py — генерация облака слов для всего чата и по участникам.
Требуется шрифт с кириллицей (DejaVu/Liberation/Arial).
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from config import OUTPUT_DIR

FONT_PATHS = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',       # Linux
    '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    'C:/Windows/Fonts/arial.ttf',                              # Windows
    '/System/Library/Fonts/Supplemental/Arial.ttf',            # macOS
]


def _find_font() -> str | None:
    """Найти первый доступный шрифт с кириллицей."""
    for p in FONT_PATHS:
        if os.path.exists(p):
            return p
    return None


def generate_wordcloud(
    text: str,
    output_filename: str = 'wordcloud.png',
    colormap: str = 'plasma',
    bg_color: str = 'white',
    max_words: int = 150,
    title: str = 'Облако слов переписки',
) -> str:
    """
    Сгенерировать и сохранить word cloud.

    Параметры:
        text (str): строка всех токенов через пробел
        output_filename (str): имя файла в OUTPUT_DIR
        colormap (str): цветовая схема matplotlib
        bg_color (str): цвет фона
        max_words (int): максимум слов в облаке
        title (str): заголовок рисунка

    Возвращает:
        str: путь к сохранённому PNG
    """
    if not text or len(text.split()) < 10:
        print('[!] Недостаточно текста для word cloud')
        return ''

    font_path = _find_font()
    if not font_path:
        print('[!] Шрифт с кириллицей не найден — возможны квадраты')

    wc = WordCloud(
        font_path=font_path,
        width=1400,
        height=750,
        max_words=max_words,
        background_color=bg_color,
        colormap=colormap,
        collocations=False,
        min_font_size=10,
    ).generate(text)

    fig, ax = plt.subplots(figsize=(14, 7))
    ax.imshow(wc, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(title, fontsize=18, pad=16, fontweight='bold')

    path = os.path.join(OUTPUT_DIR, output_filename)
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'[✓] Word cloud сохранён: {path}')
    return path


def generate_wordcloud_per_sender(df, top_n_senders: int = 2) -> None:
    """
    Отдельный word cloud для каждого из топ-N участников.

    Параметры:
        df: DataFrame с колонками 'sender', 'text'
        top_n_senders (int): сколько участников обрабатывать
    """
    from text_processor import get_all_text_for_wordcloud
    top = df['sender'].value_counts().head(top_n_senders).index
    cmaps = ['viridis', 'magma', 'cividis', 'cool']
    for i, sender in enumerate(top):
        sub_df = df[df['sender'] == sender]
        text = get_all_text_for_wordcloud(sub_df)
        if len(text.split()) < 20:
            continue
        label = sender.replace(' ', '_')[:20]
        generate_wordcloud(
            text,
            output_filename=f'wordcloud_{label}.png',
            colormap=cmaps[i % len(cmaps)],
            title=f'Облако слов — {sender}',
        )
