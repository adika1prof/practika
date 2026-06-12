import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR  = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, "os_manager.log")
os.makedirs(LOG_DIR, exist_ok=True)

_cache = {}


def get_logger(module_name: str) -> logging.Logger:
    if module_name in _cache:
        return _cache[module_name]

    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = RotatingFileHandler(
            LOG_FILE, maxBytes=1 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        handler.setFormatter(logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ))
        logger.addHandler(handler)

    _cache[module_name] = logger
    return logger


_LEVELS = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40, "CRITICAL": 50}


def show_logs(n: int = 50, level: str = None):
    if not os.path.exists(LOG_FILE):
        print("Файл лога не найден.")
        return

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if level:
        min_lvl = _LEVELS.get(level.upper(), 0)
        filtered = []
        for line in lines:
            for name, val in _LEVELS.items():
                if f"| {name} |" in line and val >= min_lvl:
                    filtered.append(line)
                    break
        lines = filtered

    last = lines[-n:]
    if last:
        print(f"=== Последние {len(last)} записей лога ===")
        for line in last:
            print(line, end="")
    else:
        print("Записей не найдено.")


def run():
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


if __name__ == "__main__":
    log = get_logger("test")
    log.debug("debug-сообщение")
    log.info("info-сообщение")
    log.warning("warning-сообщение")
    log.error("error-сообщение")
    log.critical("critical-сообщение")
    print(f"Лог записан в {LOG_FILE}")
    show_logs(10)
