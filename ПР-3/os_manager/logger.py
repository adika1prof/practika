# logger.py — система логирования

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, "os_manager.log")

os.makedirs(LOG_DIR, exist_ok=True)

_loggers = {}


def get_logger(module_name: str) -> logging.Logger:
    """Возвращает готовый логгер для указанного модуля."""
    if module_name in _loggers:
        return _loggers[module_name]

    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=1 * 1024 * 1024,  # 1 МБ
            backupCount=3,
            encoding="utf-8",
        )
        fmt = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(fmt)
        logger.addHandler(handler)

    _loggers[module_name] = logger
    return logger


_LEVEL_ORDER = {
    "DEBUG": 10,
    "INFO": 20,
    "WARNING": 30,
    "ERROR": 40,
    "CRITICAL": 50,
}


def show_logs(n: int = 50, level: str = None):
    """Читает файл лога и выводит последние n строк.

    Если передан параметр level (напр. 'WARNING'), показывает только строки
    с этим уровнем и выше.
    """
    if not os.path.exists(LOG_FILE):
        print("Файл лога не найден.")
        return

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if level:
        min_level = _LEVEL_ORDER.get(level.upper(), 0)
        filtered = []
        for line in lines:
            for lvl_name, lvl_val in _LEVEL_ORDER.items():
                if f"| {lvl_name} |" in line and lvl_val >= min_level:
                    filtered.append(line)
                    break
        lines = filtered

    last_lines = lines[-n:]
    if last_lines:
        print(f"=== Последние {len(last_lines)} записей лога ===")
        for line in last_lines:
            print(line, end="")
    else:
        print("Записей лога не найдено.")


def run():
    """Точка входа из главного меню — просмотр логов."""
    print("\n=== Просмотр логов ===")
    print("1. Последние 50 строк")
    print("2. Только WARNING и выше")
    print("3. Только ERROR и выше")
    print("0. Назад")
    choice = input("Выбор: ").strip()
    if choice == "1":
        show_logs(50)
    elif choice == "2":
        show_logs(50, level="WARNING")
    elif choice == "3":
        show_logs(50, level="ERROR")
    elif choice == "0":
        return
    else:
        print("Неверный ввод.")


if __name__ == "__main__":
    log = get_logger("test")
    log.debug("Отладочное сообщение")
    log.info("Информационное сообщение")
    log.warning("Предупреждение")
    log.error("Ошибка")
    log.critical("Критическая ошибка")
    print(f"Лог записан в {LOG_FILE}")
    show_logs(10)
