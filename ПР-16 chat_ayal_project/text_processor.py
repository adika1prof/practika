"""
text_processor.py — обработка текста: очистка, токенизация,
частотный анализ слов, извлечение эмодзи и биграмм.
"""
import re
from collections import Counter
import emoji
import nltk

nltk.download('stopwords', quiet=True)
from nltk.corpus import stopwords

# Расширенный список русских стоп-слов
RU_STOPWORDS = set(stopwords.words('russian')) | {
    'это', 'вот', 'так', 'там', 'тут', 'ну', 'да', 'нет', 'не', 'ни',
    'ещё', 'уже', 'всё', 'все', 'что', 'как', 'он', 'она', 'они', 'мы',
    'вы', 'я', 'то', 'же', 'ли', 'бы', 'ок', 'окей', 'ага', 'угу',
    'привет', 'хай', 'пока', 'ладно', 'короче', 'вообще', 'просто',
    'только', 'тоже', 'если', 'когда', 'потому', 'поэтому', 'тогда',
    'очень', 'много', 'мало', 'сейчас', 'потом', 'сначала', 'после',
    'хорошо', 'плохо', 'чтобы', 'чтоб', 'зачем', 'почему', 'откуда',
    'куда', 'отсюда', 'туда', 'где', 'здесь', 'оттуда', 'меня', 'тебя',
    'него', 'неё', 'нас', 'вас', 'них', 'мне', 'тебе', 'ему', 'ей',
    'нам', 'вам', 'им', 'себе', 'себя', 'свой', 'своя', 'своё', 'свои',
    'наш', 'наша', 'наше', 'наши', 'ваш', 'ваша', 'ваше', 'ваши',
    'этот', 'эта', 'эти', 'тот', 'та', 'те', 'такой', 'такая', 'такое',
    'который', 'которая', 'которое', 'которые', 'один', 'одна', 'одно',
}


def clean_text(text: str) -> list[str]:
    """
    Очистить и токенизировать текст.

    Шаги:
        1. Убрать URL
        2. Убрать пунктуацию
        3. Привести к нижнему регистру
        4. Убрать стоп-слова и слова короче 3 символов

    Параметры:
        text (str): исходная строка

    Возвращает:
        list[str]: список значимых токенов
    """
    # Убрать URL
    text = re.sub(r'https?://\S+', '', text)
    # Убрать эмодзи (они обрабатываются отдельно)
    text = emoji.replace_emoji(text, replace='')
    # Убрать пунктуацию
    text = re.sub(r'[^\w\s]', ' ', text)
    # Убрать цифры
    text = re.sub(r'\d+', ' ', text)
    # Токенизация и нижний регистр
    tokens = text.lower().split()
    # Фильтрация: длина ≥ 3, не в стоп-словах
    tokens = [t for t in tokens
              if len(t) >= 3
              and t not in RU_STOPWORDS]
    return tokens


def get_top_words(df, n: int = 20) -> Counter:
    """
    Топ-N слов из всех текстовых сообщений (без стоп-слов).

    Параметры:
        df: DataFrame с колонкой 'text'
        n (int): сколько топ-слов вернуть

    Возвращает:
        Counter: словарь слово → частота
    """
    all_words = []
    for text in df['text'].dropna():
        all_words.extend(clean_text(str(text)))
    counter = Counter(all_words)
    print(f'\n=== Топ-{n} слов (без стоп-слов) ===')
    for word, cnt in counter.most_common(n):
        print(f'  {cnt:5d} × {word}')
    return counter


def extract_emojis(df) -> Counter:
    """
    Извлечь все эмодзи из сообщений и посчитать частоту.

    Параметры:
        df: DataFrame с колонкой 'text'

    Возвращает:
        Counter: эмодзи → количество использований
    """
    emoji_list = []
    for text in df['text'].dropna():
        found = [e['emoji'] for e in emoji.emoji_list(str(text))]
        emoji_list.extend(found)
    counter = Counter(emoji_list)
    print('\n=== Топ-10 эмодзи ===')
    for em, cnt in counter.most_common(10):
        print(f'  {cnt:5d} × {em}')
    print(f'\n[i] Всего уникальных эмодзи: {len(counter)}')
    return counter


def bigrams(df, n: int = 10) -> Counter:
    """
    Топ-N биграмм (пар соседних слов).

    Параметры:
        df: DataFrame с колонкой 'text'
        n (int): сколько биграмм вернуть

    Возвращает:
        Counter: (слово1, слово2) → частота
    """
    all_bigrams = []
    for text in df['text'].dropna():
        tokens = clean_text(str(text))
        pairs = [(tokens[i], tokens[i + 1]) for i in range(len(tokens) - 1)]
        all_bigrams.extend(pairs)
    counter = Counter(all_bigrams)
    print(f'\n=== Топ-{n} биграмм ===')
    for pair, cnt in counter.most_common(n):
        print(f'  {cnt:4d} × "{pair[0]} {pair[1]}"')
    return counter


def get_all_text_for_wordcloud(df) -> str:
    """
    Собрать весь очищенный текст в одну строку для word cloud.

    Параметры:
        df: DataFrame с колонкой 'text'

    Возвращает:
        str: строка всех токенов через пробел
    """
    all_words = []
    for text in df['text'].dropna():
        all_words.extend(clean_text(str(text)))
    return ' '.join(all_words)


def lexical_diversity(df) -> None:
    """
    Лексическое разнообразие по участнику.
    Коэффициент = уникальных слов / всего слов.
    Высокое значение → богатый словарный запас.

    Параметры:
        df: DataFrame с колонками 'sender', 'text'
    """
    print('\n=== Лексическое разнообразие по участнику ===')
    for sender, group in df.groupby('sender'):
        all_words = []
        for text in group['text'].dropna():
            all_words.extend(clean_text(str(text)))
        if len(all_words) < 50:
            continue
        unique = len(set(all_words))
        total = len(all_words)
        ratio = unique / total
        print(f'  {sender:20s}: {unique:5d} уникальных / {total:6d} всего = {ratio:.3f}')


def avg_response_time(df) -> None:
    """
    Медианное время ответа по участнику (в минутах).
    Считается только для смен отправителя; паузы > 12 часов исключаются.

    Параметры:
        df: DataFrame с колонками 'sender', 'date'
    """
    df_sorted = df.sort_values('date').copy()
    df_sorted['prev_sender'] = df_sorted['sender'].shift(1)
    df_sorted['prev_time'] = df_sorted['date'].shift(1)
    replies = df_sorted[df_sorted['sender'] != df_sorted['prev_sender']].copy()
    replies['response_min'] = (
        (replies['date'] - replies['prev_time']).dt.total_seconds() / 60
    )
    replies = replies[replies['response_min'] < 720]
    avg = replies.groupby('sender')['response_min'].median()
    print('\n=== Медианное время ответа (минуты) ===')
    print(avg.sort_values().round(1).to_string())
