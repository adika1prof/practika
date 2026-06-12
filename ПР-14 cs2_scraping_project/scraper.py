# scraper.py — скрапер для HLTV CS2 World Ranking (EGamersWorld)
import requests
import time
import csv
from datetime import datetime
from bs4 import BeautifulSoup
from config import BASE_URL, HEADERS, REQUEST_DELAY, TIMEOUT, CSV_FIELDS


# ─────────────────────────────────────────────────────────────────────────────
def fetch_page(url: str) -> BeautifulSoup | None:
    """
    Отправить GET-запрос по указанному URL.

    Args:
        url (str): адрес страницы для скрапинга.

    Returns:
        BeautifulSoup: разобранное HTML-дерево, или None при любой ошибке.
    """
    try:
        print(f'[→] GET {url}')
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()          # исключение при 4xx / 5xx
        print(f'[✓] HTTP {response.status_code}, размер: {len(response.text)} символов')
        time.sleep(REQUEST_DELAY)            # не нагружаем сервер
        return BeautifulSoup(response.text, 'lxml')

    except requests.exceptions.HTTPError as e:
        print(f'[✗] HTTP ошибка: {e}')
    except requests.exceptions.ConnectionError:
        print(f'[✗] Нет соединения с {url}')
    except requests.exceptions.Timeout:
        print(f'[✗] Таймаут запроса ({TIMEOUT} с)')

    return None


# ─────────────────────────────────────────────────────────────────────────────
def parse_items(soup: BeautifulSoup, region_filter: str | None = None) -> list[dict]:
    """
    Извлечь список команд из HTML-дерева страницы рейтинга.

    Args:
        soup (BeautifulSoup): разобранная страница.
        region_filter (str | None): если указан — оставить только команды,
            в поле region которых есть эта строка (без учёта регистра).

    Returns:
        list[dict]: список словарей с полями из CSV_FIELDS.
    """
    items      = []
    scraped_at = datetime.now().strftime('%Y-%m-%d %H:%M')

    # ── Попытка 1: таблица с классом, характерным для EGamersWorld ────────────
    rows = soup.select('table.ranking-table tbody tr')

    # ── Попытка 2: любые строки внутри блока рейтинга ────────────────────────
    if not rows:
        rows = soup.select('div.team-row, tr.team-row, tbody tr')

    print(f'[i] Найдено строк в таблице: {len(rows)}')

    for row in rows:
        try:
            cols = row.find_all('td')
            if len(cols) < 3:
                continue

            # Позиция в рейтинге — первый столбец, убираем символ «#»
            rank_text   = cols[0].get_text(strip=True).lstrip('#').strip()

            # Название команды — второй столбец, может быть ссылка внутри
            team_tag    = cols[1].find('a') or cols[1]
            team_name   = team_tag.get_text(strip=True)

            # Очки — третий столбец
            points_text = cols[2].get_text(strip=True).replace(',', '').strip()

            # Регион: ищем img с флагом или span с названием страны
            flag_tag = (
                row.find('img',  class_='flag')
                or row.find('span', class_='country')
                or row.find('span', class_='region')
            )
            region = flag_tag.get('title', flag_tag.get_text(strip=True)) \
                     if flag_tag else 'Unknown'

            # Преобразование типов
            world_rank = int(rank_text)   if rank_text.isdigit()   else 0
            points     = int(points_text) if points_text.isdigit() else 0

            # Вычисляемое поле тира
            rank_tier = 'Тир-1' if world_rank <= 10 else 'Тир-2'

            # Фильтр по региону (для второго среза)
            if region_filter and region_filter.lower() not in region.lower():
                continue

            items.append({
                'world_rank': world_rank,
                'team_name':  team_name,
                'points':     points,
                'region':     region,
                'rank_tier':  rank_tier,
                'scraped_at': scraped_at,
            })

        except Exception as e:
            print(f'[!] Ошибка при парсинге строки: {e}')
            continue

    return items


# ─────────────────────────────────────────────────────────────────────────────
def save_to_csv(items: list[dict], filepath: str) -> None:
    """
    Сохранить список словарей в CSV-файл.

    Args:
        items (list[dict]): данные для записи.
        filepath (str): путь к выходному файлу.
    """
    if not items:
        print('[!] Нет данных для сохранения')
        return

    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(items)

    print(f'[✓] Сохранено {len(items)} записей → {filepath}')


# ─────────────────────────────────────────────────────────────────────────────
def run_scraper(output_path: str, region_filter: str | None = None) -> list[dict]:
    """
    Главная функция: скрапить страницу и сохранить результат.

    Args:
        output_path (str): куда сохранить CSV.
        region_filter (str | None): фильтр по региону (None = все команды).

    Returns:
        list[dict]: собранные данные.
    """
    soup = fetch_page(BASE_URL)
    if soup is None:
        return []

    items = parse_items(soup, region_filter=region_filter)
    save_to_csv(items, output_path)
    return items


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    from config import SNAPSHOT_1, SNAPSHOT_2

    print('=' * 60)
    print('СРЕЗ 1: Европа / СНГ')
    print('=' * 60)
    data1 = run_scraper(SNAPSHOT_1, region_filter=None)   # все регионы → фильтруй вручную
    print(f'\nИтого в Срезе 1: {len(data1)} команд')
    for row in data1[:5]:
        print(f"  #{row['world_rank']:>2}  {row['team_name']:<20} {row['points']:>5} очков  {row['region']}")

    # Для второго среза меняем фильтр — например, 'Brazil' или 'America'
    # Раскомментируй, когда будешь делать snapshot_2:
    # print('\n' + '=' * 60)
    # print('СРЕЗ 2: Америка')
    # print('=' * 60)
    # data2 = run_scraper(SNAPSHOT_2, region_filter='Brazil')
    # print(f'\nИтого в Срезе 2: {len(data2)} команд')
