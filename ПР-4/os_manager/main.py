"""
main.py — Главное меню OS Manager v1.0 (Шаг 9).
"""

import os
import platform
import sys

sys.path.insert(0, os.path.dirname(__file__))

import system_info
import process_manager
import file_manager
import resource_monitor
import task_scheduler
import logger as logger_module

log = logger_module.get_logger("main")

MENU = {
    "1": ("Информация о системе",  system_info.run),
    "2": ("Менеджер процессов",    process_manager.run),
    "3": ("Файловый менеджер",     file_manager.run),
    "4": ("Мониторинг ресурсов",   resource_monitor.run),
    "5": ("Планировщик задач",     task_scheduler.run),
    "6": ("Просмотр логов",        logger_module.run),
}


def _get_username():
    try:
        import psutil
        users = psutil.users()
        if users:
            return users[0].name
    except Exception:
        pass
    return os.environ.get("USERNAME") or os.environ.get("USER") or "unknown"


def _get_os_name():
    system = platform.system()
    if system == "Windows":
        return platform.win32_ver()[0] or "Windows"
    elif system == "Linux":
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        return line.split("=", 1)[1].strip().strip('"')
        except Exception:
            pass
        return f"Linux {platform.release()}"
    elif system == "Darwin":
        return f"macOS {platform.mac_ver()[0]}"
    return system


def print_menu():
    user = _get_username()
    os_name = _get_os_name()
    width = 42

    print("\n╔" + "═" * width + "╗")
    print(f"║{'OS Manager v1.0':^{width}}║")
    print(f"║  Пользователь: {user:<{width - 18}}║")
    print(f"║  ОС: {os_name:<{width - 6}}║")
    print("╚" + "═" * width + "╝")
    for key, (title, _) in MENU.items():
        print(f"  {key}. {title}")
    print("  0. Выход")
    print("─" * (width + 2))


def _shutdown():
    """Корректное завершение: останавливает все фоновые потоки."""
    print("\n  Завершение программы...")
    try:
        resource_monitor._monitor_stop.set()
        resource_monitor._alert_stop.set()
    except Exception:
        pass
    try:
        task_scheduler.stop_all_tasks()
    except Exception:
        pass
    log.info("Программа завершена")
    print("  До свидания!")


def main():
    log.info("Программа запущена")
    try:
        while True:
            print_menu()
            choice = input("Выберите пункт меню: ").strip()
            if choice == "0":
                break
            elif choice in MENU:
                title, func = MENU[choice]
                log.info(f"Переход в подсистему: {title}")
                try:
                    func()
                except KeyboardInterrupt:
                    print("\n  Прервано. Возврат в меню.")
            else:
                print("  Неверный ввод. Попробуйте снова.")
    except KeyboardInterrupt:
        pass
    finally:
        _shutdown()


if __name__ == "__main__":
    main()
