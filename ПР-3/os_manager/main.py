# main.py — главное меню OS Manager

import sys
import os

# Добавляем папку проекта в путь импорта
sys.path.insert(0, os.path.dirname(__file__))

import system_info
import process_manager
import file_manager
import resource_monitor
import task_scheduler
import logger

MENU = {
    "1": ("Информация о системе",     system_info.run),
    "2": ("Менеджер процессов",       process_manager.run),
    "3": ("Менеджер файлов",          file_manager.run),
    "4": ("Монитор ресурсов",         resource_monitor.run),
    "5": ("Планировщик задач",        task_scheduler.run),
    "6": ("Просмотр логов",           logger.run),
}


def print_menu():
    print("\n" + "=" * 45)
    print("       OS Manager — Управление системой")
    print("=" * 45)
    for key, (title, _) in MENU.items():
        print(f"  {key}. {title}")
    print("  0. Выход")
    print("=" * 45)


def main():
    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()
        if choice == "0":
            print("До свидания!")
            break
        elif choice in MENU:
            title, func = MENU[choice]
            print(f"\n>>> {title}")
            try:
                func()
            except KeyboardInterrupt:
                print("\n  Прервано пользователем.")
        else:
            print("  Неверный ввод. Попробуйте снова.")


if __name__ == "__main__":
    main()
