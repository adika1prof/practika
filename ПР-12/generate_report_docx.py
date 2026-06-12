"""Build the DOCX report for Adio game."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"
SCREENSHOT_DIR = DOCS_DIR / "screenshots"
DIAGRAM_DIR = DOCS_DIR / "diagrams"
REPORT_PATH = DOCS_DIR / "Adio_game_report.docx"


def set_document_style(document):
    """Apply a simple readable report style."""
    section = document.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    normal = document.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)


def add_title_page(document):
    """Add the title page content."""
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Практическая работа\nСоздание 2D-игры на Pygame")
    run.bold = True
    run.font.size = Pt(20)

    meta = [
        "Дисциплина: Алгоритмизация и программирование",
        "Название игры: Adio game",
        "Жанр: Runner / Platformer / Boss fight",
        "Идея: Batman сражается с Joker, уклоняется от пуль и бросает бэтаранги",
        "Дата: 30.05.2026",
    ]
    for line in meta:
        paragraph = document.add_paragraph(line)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.add_page_break()


def add_table(document, headers, rows):
    """Add a compact table with bold headers."""
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
        for run in table.rows[0].cells[index].paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = str(value)
    document.add_paragraph()


def add_picture_if_exists(document, path, caption):
    """Add an image with a caption when the file exists."""
    if not path.exists():
        return
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run(caption).bold = True
    document.add_picture(str(path), width=Inches(6.6))


def add_code_listing(document, file_name):
    """Append a source file listing in monospaced text."""
    path = BASE_DIR / file_name
    if not path.exists():
        return
    document.add_heading(file_name, level=3)
    for line in path.read_text(encoding="utf-8").splitlines():
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(7.5)


def build_report():
    """Create the full DOCX report."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    document = Document()
    set_document_style(document)
    add_title_page(document)

    document.add_heading("1. Концепция игры", level=1)
    document.add_paragraph(
        "Adio game - это 2D-игра в стиле пиксельного платформера. Игрок управляет "
        "Бэтменом, который сражается с Джокером на арене Готэма. Джокер стреляет "
        "пулями, а Бэтмен уклоняется прыжками и бросает бэтаранги. Победа наступает, "
        "когда Джокер получает 5 попаданий. Поражение наступает, когда Бэтмен получает "
        "5 попаданий от пуль."
    )
    add_table(
        document,
        ("Механика", "Описание"),
        (
            ("Движение", "A/D перемещают Бэтмена влево и вправо"),
            ("Прыжок", "SPACE запускает прыжок с гравитацией"),
            ("Атака", "SHIFT создаёт бэтаранг"),
            ("Стрельба Джокера", "Джокер периодически создаёт пули"),
            ("HP", "У Бэтмена и Джокера по 5 блоков здоровья"),
            ("Рост сложности", "При потере HP Джокер стреляет чаще"),
        ),
    )

    document.add_heading("2. Скриншоты", level=1)
    add_picture_if_exists(document, SCREENSHOT_DIR / "01_menu.png", "Главное меню")
    add_picture_if_exists(document, SCREENSHOT_DIR / "02_gameplay.png", "Активная игра")
    add_picture_if_exists(document, SCREENSHOT_DIR / "03_game_over.png", "Game Over")
    add_picture_if_exists(document, SCREENSHOT_DIR / "04_victory.png", "Victory")

    document.add_heading("3. Архитектура", level=1)
    document.add_paragraph(
        "Проект разбит на файлы по назначению. Основной игровой цикл находится в "
        "game.py, параметры вынесены в settings.py, а персонажи и снаряды реализованы "
        "отдельными классами."
    )
    add_picture_if_exists(document, DIAGRAM_DIR / "architecture.png", "Схема архитектуры")
    add_table(
        document,
        ("Файл", "Назначение"),
        (
            ("main.py", "Точка входа"),
            ("settings.py", "Константы игры"),
            ("game.py", "Класс Game, состояния и коллизии"),
            ("player.py", "Класс Player"),
            ("joker.py", "Класс Joker"),
            ("projectiles.py", "Бэтаранг и пули"),
            ("ui.py", "Интерфейс и HP"),
            ("world.py", "Платформы"),
            ("effects.py", "Частицы"),
        ),
    )
    add_picture_if_exists(document, DIAGRAM_DIR / "game_loop.png", "Блок-схема игрового цикла")

    document.add_heading("4. Игровые механики", level=1)
    add_picture_if_exists(document, DIAGRAM_DIR / "jump_algorithm.png", "Алгоритм прыжка и уклонения")
    add_table(
        document,
        ("Механика", "Файл / метод", "Алгоритм"),
        (
            ("Игровой цикл", "game.py / run()", "Events -> Update -> Draw"),
            ("Движение", "player.py / handle_input()", "A/D изменяют rect.x"),
            ("Прыжок", "player.py / jump()", "Если on_ground, velocity_y = JUMP_FORCE"),
            ("Гравитация", "player.py / _apply_gravity()", "Скорость падения увеличивается каждый кадр"),
            ("Бэтаранг", "projectiles.py / Batarang", "Снаряд летит вправо и вращается"),
            ("Пули", "joker.py / maybe_shoot()", "Джокер создаёт пулю по таймеру"),
            ("Коллизии", "game.py / _check_collisions()", "Проверяются попадания и HP"),
            ("Сложность", "joker.py / current_cooldown()", "Задержка выстрела уменьшается"),
        ),
    )

    document.add_heading("5. Тестирование", level=1)
    add_table(
        document,
        ("№", "Сценарий", "Ожидаемое", "Фактическое", "Статус"),
        (
            (1, "Запуск", "Открывается меню", "Меню отображается", "Успешно"),
            (2, "ENTER", "Игра начинается", "Арена загружается", "Успешно"),
            (3, "A/D", "Игрок двигается", "Движение работает", "Успешно"),
            (4, "SPACE", "Игрок прыгает", "Прыжок работает", "Успешно"),
            (5, "SHIFT", "Летит бэтаранг", "Снаряд создаётся", "Успешно"),
            (6, "Попадание в Joker", "HP уменьшается", "Блок HP исчезает", "Успешно"),
            (7, "Попадание в Batman", "HP уменьшается", "Блок HP исчезает", "Успешно"),
            (8, "Batman HP = 0", "Game Over", "Экран отображается", "Успешно"),
            (9, "Joker HP = 0", "Victory", "Экран отображается", "Успешно"),
            (10, "Долгая игра", "Сложность растёт", "Выстрелы учащаются", "Успешно"),
        ),
    )

    document.add_heading("6. Ответы на вопросы", level=1)
    answers = [
        (
            "Игровой цикл",
            "В handle_events() обрабатываются события, в update() меняется состояние "
            "игры, в draw() кадр выводится на экран. clock.tick(FPS) ограничивает "
            "скорость цикла и делает игру одинаковой на разных компьютерах.",
        ),
        (
            "Самая сложная механика",
            "Самой сложной стала связка прыжка, гравитации и платформ. Нужно учитывать "
            "вертикальную скорость, момент падения и корректную посадку на верх платформы.",
        ),
        (
            "Sprite и Group",
            "Sprite даёт каждому объекту image, rect и update(). Group позволяет обновлять, "
            "рисовать и проверять коллизии сразу для множества объектов.",
        ),
        (
            "collide_rect и collide_mask",
            "collide_rect быстрый и проверяет прямоугольники. collide_mask точнее, потому "
            "что проверяет реальные непрозрачные пиксели изображения.",
        ),
        (
            "Дальнейшее развитие",
            "Можно добавить звуки, анимацию Бэтмена и несколько уровней с новыми платформами.",
        ),
    ]
    for title, body in answers:
        document.add_heading(title, level=2)
        document.add_paragraph(body)

    document.add_heading("7. Исходный код", level=1)
    document.add_paragraph("Ниже приведён листинг основных файлов проекта.")
    for file_name in (
        "main.py",
        "settings.py",
        "game.py",
        "player.py",
        "joker.py",
        "projectiles.py",
        "world.py",
        "ui.py",
        "effects.py",
        "assets.py",
    ):
        add_code_listing(document, file_name)

    document.save(REPORT_PATH)
    print(REPORT_PATH)


if __name__ == "__main__":
    build_report()

