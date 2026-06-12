"""
file_manager.py — Файловый менеджер (Шаг 6).
Части А (навигация), Б (операции), В (поиск и анализ + ZIP).
"""

import hashlib
import os
import shutil
import stat
import time
import zipfile
from datetime import datetime
from pathlib import Path

from logger import get_logger
from utils import confirm, format_bytes, print_table

log = get_logger("file_manager")

# Текущая директория (состояние модуля)
current_dir = Path.cwd()


# ═══════════════════════════════════════════════════════
# ЧАСТЬ А — Навигация и просмотр
# ═══════════════════════════════════════════════════════

def list_dir():
    """Выводит содержимое current_dir таблицей."""
    global current_dir
    print(f"\n  Директория: {current_dir}")
    rows = []
    try:
        entries = sorted(current_dir.iterdir(), key=lambda e: (e.is_file(), e.name.lower()))
    except PermissionError:
        print("  Нет доступа к директории.")
        log.error(f"Нет доступа: {current_dir}")
        return

    for entry in entries:
        try:
            st = entry.stat()
            size = format_bytes(st.st_size) if entry.is_file() else "<папка>"
            mtime = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
            mode = stat.filemode(st.st_mode)
            ftype = "Файл" if entry.is_file() else "Папка"
            rows.append([entry.name, ftype, size, mtime, mode])
        except (PermissionError, OSError):
            rows.append([entry.name, "?", "?", "?", "?"])

    if rows:
        print_table(["Имя", "Тип", "Размер", "Изменён", "Права"], rows)
    else:
        print("  Директория пуста.")
    log.info(f"list_dir: {current_dir}, элементов: {len(rows)}")


def change_dir(path: str):
    """Переходит в указанную директорию. Поддерживает .., абсолютные и относительные пути."""
    global current_dir
    target = (current_dir / path).resolve()
    if not target.exists():
        print(f"  Директория не найдена: {target}")
        return
    if not target.is_dir():
        print(f"  Это не директория: {target}")
        return
    current_dir = target
    print(f"  Текущая директория: {current_dir}")
    log.info(f"change_dir -> {current_dir}")


def show_tree(depth: int = 2):
    """Рекурсивно выводит дерево директорий до указанной глубины."""
    print(f"\n  {current_dir}")
    _tree(current_dir, prefix="  ", depth=depth, current=0)
    log.info(f"show_tree: {current_dir}, глубина={depth}")


def _tree(path: Path, prefix: str, depth: int, current: int):
    if current >= depth:
        return
    try:
        entries = sorted(path.iterdir(), key=lambda e: (e.is_file(), e.name))
    except PermissionError:
        print(f"{prefix}[нет доступа]")
        return

    for i, entry in enumerate(entries):
        connector = "└── " if i == len(entries) - 1 else "├── "
        label = entry.name + ("/" if entry.is_dir() else "")
        print(f"{prefix}{connector}{label}")
        if entry.is_dir():
            extension = "    " if i == len(entries) - 1 else "│   "
            _tree(entry, prefix + extension, depth, current + 1)


# ═══════════════════════════════════════════════════════
# ЧАСТЬ Б — Операции с файлами
# ═══════════════════════════════════════════════════════

def create_file(name: str):
    """Создаёт пустой файл в current_dir."""
    target = current_dir / name
    if target.exists():
        print(f"  Файл уже существует: {target}")
        return
    try:
        target.touch()
        print(f"  Файл создан: {target}")
        log.info(f"create_file: {target}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"create_file error: {e}")


def create_folder(name: str):
    """Создаёт папку (включая промежуточные директории)."""
    target = current_dir / name
    try:
        os.makedirs(target, exist_ok=True)
        print(f"  Папка создана: {target}")
        log.info(f"create_folder: {target}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"create_folder error: {e}")


def copy_item(src: str, dst: str):
    """Копирует файл или директорию. При перезаписи запрашивает подтверждение."""
    src_path = (current_dir / src).resolve()
    dst_path = (current_dir / dst).resolve()

    if not src_path.exists():
        print(f"  Источник не найден: {src_path}")
        return
    if dst_path.exists():
        if not confirm(f"  '{dst_path}' уже существует. Перезаписать?"):
            print("  Операция отменена.")
            return

    try:
        if src_path.is_dir():
            shutil.copytree(str(src_path), str(dst_path), dirs_exist_ok=True)
        else:
            shutil.copy2(str(src_path), str(dst_path))
        print(f"  Скопировано: {src_path} -> {dst_path}")
        log.info(f"copy: {src_path} -> {dst_path}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"copy error: {e}")


def move_item(src: str, dst: str):
    """Перемещает или переименовывает файл/папку."""
    src_path = (current_dir / src).resolve()
    dst_path = (current_dir / dst).resolve()

    if not src_path.exists():
        print(f"  Источник не найден: {src_path}")
        return
    try:
        shutil.move(str(src_path), str(dst_path))
        print(f"  Перемещено: {src_path} -> {dst_path}")
        log.info(f"move: {src_path} -> {dst_path}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"move error: {e}")


def delete_item(name: str):
    """Удаляет файл без подтверждения. Папку — с подтверждением если не пуста."""
    target = (current_dir / name).resolve()
    if not target.exists():
        print(f"  Не найдено: {target}")
        return
    try:
        if target.is_file():
            target.unlink()
            print(f"  Файл удалён: {target}")
            log.info(f"delete file: {target}")
        else:
            items = list(target.iterdir())
            if items and not confirm(f"  Папка не пуста ({len(items)} элементов). Удалить?"):
                print("  Операция отменена.")
                return
            shutil.rmtree(str(target))
            print(f"  Папка удалена: {target}")
            log.info(f"delete dir: {target}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"delete error: {e}")


# ═══════════════════════════════════════════════════════
# ЧАСТЬ В — Поиск и анализ
# ═══════════════════════════════════════════════════════

def search(pattern: str, search_dir: str = None):
    """Рекурсивный поиск файлов по шаблону (*.py, report_??.txt)."""
    base = Path(search_dir).resolve() if search_dir else current_dir
    print(f"\n  Поиск '{pattern}' в {base}")
    found = list(base.rglob(pattern))
    if not found:
        print("  Ничего не найдено.")
        log.info(f"search '{pattern}' в {base}: 0 результатов")
        return
    rows = []
    for f in found:
        try:
            size = format_bytes(f.stat().st_size)
        except OSError:
            size = "?"
        rows.append([str(f.relative_to(base)), size])
    print(f"  Найдено: {len(rows)}")
    print_table(["Путь", "Размер"], rows)
    log.info(f"search '{pattern}' в {base}: {len(rows)} результатов")


def find_large_files(directory: str = None, min_mb: float = 10):
    """Находит файлы крупнее указанного размера (МБ)."""
    base = Path(directory).resolve() if directory else current_dir
    min_bytes = min_mb * 1024 * 1024
    print(f"\n  Файлы крупнее {min_mb} МБ в {base}")
    rows = []
    for f in base.rglob("*"):
        if f.is_file():
            try:
                sz = f.stat().st_size
                if sz >= min_bytes:
                    rows.append([str(f.relative_to(base)), format_bytes(sz), sz])
            except OSError:
                continue
    rows.sort(key=lambda r: r[2], reverse=True)
    display = [[r[0], r[1]] for r in rows]
    if display:
        print_table(["Файл", "Размер"], display)
    else:
        print("  Таких файлов нет.")
    log.info(f"find_large_files >{min_mb}МБ в {base}: {len(rows)} найдено")


def find_recent_files(directory: str = None, days: int = 7):
    """Находит файлы, изменённые за последние N дней."""
    base = Path(directory).resolve() if directory else current_dir
    cutoff = time.time() - days * 86400
    print(f"\n  Файлы за последние {days} дней в {base}")
    rows = []
    for f in base.rglob("*"):
        if f.is_file():
            try:
                mtime = f.stat().st_mtime
                if mtime >= cutoff:
                    dt = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
                    rows.append([str(f.relative_to(base)), dt])
            except OSError:
                continue
    rows.sort(key=lambda r: r[1], reverse=True)
    if rows:
        print_table(["Файл", "Изменён"], rows)
    else:
        print("  Таких файлов нет.")
    log.info(f"find_recent_files {days}д в {base}: {len(rows)} найдено")


def dir_stats(directory: str = None):
    """Статистика директории: размер, файлы, папки, топ-10, расширения."""
    base = Path(directory).resolve() if directory else current_dir
    print(f"\n  Статистика: {base}")
    total_size = 0
    file_count = 0
    dir_count = 0
    ext_stats = {}
    all_files = []

    for entry in base.rglob("*"):
        try:
            if entry.is_file():
                sz = entry.stat().st_size
                total_size += sz
                file_count += 1
                ext = entry.suffix.lower() or "(без расширения)"
                ext_stats[ext] = ext_stats.get(ext, 0) + sz
                all_files.append((entry, sz))
            elif entry.is_dir():
                dir_count += 1
        except OSError:
            continue

    print(f"  Всего размер:  {format_bytes(total_size)}")
    print(f"  Файлов:        {file_count}")
    print(f"  Папок:         {dir_count}")

    print("\n  Топ-10 самых больших файлов:")
    top10 = sorted(all_files, key=lambda x: x[1], reverse=True)[:10]
    if top10:
        print_table(["Файл", "Размер"],
                    [[str(f.relative_to(base)), format_bytes(sz)] for f, sz in top10])

    print("\n  По расширениям:")
    ext_rows = sorted(ext_stats.items(), key=lambda x: x[1], reverse=True)
    print_table(["Расширение", "Размер"],
                [[ext, format_bytes(sz)] for ext, sz in ext_rows])

    log.info(f"dir_stats {base}: {file_count} файлов, {format_bytes(total_size)}")


def file_hash(filepath: str):
    """Вычисляет MD5 и SHA256 хэш файла."""
    target = (current_dir / filepath).resolve()
    if not target.is_file():
        print(f"  Файл не найден: {target}")
        return
    try:
        md5 = hashlib.md5()
        sha256 = hashlib.sha256()
        with open(target, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                md5.update(chunk)
                sha256.update(chunk)
        print(f"\n  Файл:   {target}")
        print(f"  MD5:    {md5.hexdigest()}")
        print(f"  SHA256: {sha256.hexdigest()}")
        log.info(f"file_hash: {target}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"file_hash error {target}: {e}")


# ── ZIP ────────────────────────────────────────────────

def create_zip(source: str, destination: str):
    """Запаковывает файл или директорию в ZIP-архив."""
    src = (current_dir / source).resolve()
    dst = (current_dir / destination).resolve()
    if not src.exists():
        print(f"  Источник не найден: {src}")
        return
    try:
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
            if src.is_file():
                zf.write(src, src.name)
            else:
                for f in src.rglob("*"):
                    zf.write(f, f.relative_to(src.parent))
        print(f"  Архив создан: {dst} ({format_bytes(dst.stat().st_size)})")
        log.info(f"create_zip: {src} -> {dst}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"create_zip error: {e}")


def extract_zip(archive: str, destination: str):
    """Распаковывает ZIP-архив."""
    arc = (current_dir / archive).resolve()
    dst = (current_dir / destination).resolve()
    if not arc.is_file():
        print(f"  Архив не найден: {arc}")
        return
    try:
        os.makedirs(dst, exist_ok=True)
        with zipfile.ZipFile(arc, "r") as zf:
            zf.extractall(dst)
        print(f"  Распаковано в: {dst}")
        log.info(f"extract_zip: {arc} -> {dst}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"extract_zip error: {e}")


def list_zip(archive: str):
    """Показывает содержимое ZIP-архива без распаковки."""
    arc = (current_dir / archive).resolve()
    if not arc.is_file():
        print(f"  Архив не найден: {arc}")
        return
    try:
        with zipfile.ZipFile(arc, "r") as zf:
            rows = []
            for info in zf.infolist():
                rows.append([info.filename, format_bytes(info.file_size),
                              str(datetime(*info.date_time))])
        print(f"\n  Содержимое архива: {arc}")
        print_table(["Файл", "Размер", "Дата"], rows)
        log.info(f"list_zip: {arc}, файлов: {len(rows)}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"list_zip error: {e}")


# ═══════════════════════════════════════════════════════
# Меню подсистемы
# ═══════════════════════════════════════════════════════

def run():
    """Точка входа из главного меню."""
    while True:
        print(f"\n=== Файловый менеджер === [{current_dir}]")
        print("-- Навигация --")
        print("1. Список файлов")
        print("2. Перейти в директорию")
        print("3. Дерево директорий")
        print("-- Операции --")
        print("4. Создать файл")
        print("5. Создать папку")
        print("6. Копировать")
        print("7. Переместить / переименовать")
        print("8. Удалить")
        print("-- Поиск и анализ --")
        print("9. Поиск по шаблону")
        print("10. Найти большие файлы")
        print("11. Найти недавние файлы")
        print("12. Статистика директории")
        print("13. Хэш файла")
        print("-- Архивы --")
        print("14. Создать ZIP")
        print("15. Распаковать ZIP")
        print("16. Содержимое ZIP")
        print("0. Назад")

        choice = input("Выбор: ").strip()

        if choice == "1":
            list_dir()
        elif choice == "2":
            p = input("  Путь (или .. для выхода): ").strip()
            if p:
                change_dir(p)
        elif choice == "3":
            d = input("  Глубина [2]: ").strip()
            show_tree(int(d) if d.isdigit() else 2)
        elif choice == "4":
            n = input("  Имя файла: ").strip()
            if n:
                create_file(n)
        elif choice == "5":
            n = input("  Имя папки: ").strip()
            if n:
                create_folder(n)
        elif choice == "6":
            s = input("  Источник: ").strip()
            d = input("  Назначение: ").strip()
            if s and d:
                copy_item(s, d)
        elif choice == "7":
            s = input("  Источник: ").strip()
            d = input("  Новое имя/путь: ").strip()
            if s and d:
                move_item(s, d)
        elif choice == "8":
            n = input("  Имя файла/папки: ").strip()
            if n:
                delete_item(n)
        elif choice == "9":
            p = input("  Шаблон (например *.py): ").strip()
            if p:
                search(p)
        elif choice == "10":
            m = input("  Минимальный размер (МБ) [10]: ").strip()
            find_large_files(min_mb=float(m) if m else 10)
        elif choice == "11":
            d = input("  За последние N дней [7]: ").strip()
            find_recent_files(days=int(d) if d.isdigit() else 7)
        elif choice == "12":
            dir_stats()
        elif choice == "13":
            n = input("  Имя файла: ").strip()
            if n:
                file_hash(n)
        elif choice == "14":
            s = input("  Источник: ").strip()
            d = input("  Имя архива (.zip): ").strip()
            if s and d:
                create_zip(s, d)
        elif choice == "15":
            a = input("  Архив (.zip): ").strip()
            d = input("  Куда распаковать: ").strip()
            if a and d:
                extract_zip(a, d)
        elif choice == "16":
            a = input("  Архив (.zip): ").strip()
            if a:
                list_zip(a)
        elif choice == "0":
            break
        else:
            print("  Неверный ввод.")
