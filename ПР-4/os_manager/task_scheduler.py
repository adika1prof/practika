"""
task_scheduler.py — Планировщик задач (Шаг 8).
Типы: once, repeat, condition.
"""

import subprocess
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import psutil

from logger import get_logger
from utils import confirm, print_table

log = get_logger("task_scheduler")

# Реестр задач: name -> TaskEntry
_tasks: dict = {}
_lock = threading.Lock()


@dataclass
class TaskEntry:
    """Структура задачи планировщика."""
    name: str
    command: str
    task_type: str          # once | repeat | condition
    param: float            # задержка / интервал / порог CPU%
    status: str = "ожидание"
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    last_stdout: str = ""
    last_stderr: str = ""
    last_returncode: Optional[int] = None
    stop_event: threading.Event = field(default_factory=threading.Event)
    thread: Optional[threading.Thread] = None


# ═══════════════════════════════════════════════════════
# Выполнение команды
# ═══════════════════════════════════════════════════════

def run_task(task: TaskEntry):
    """Выполняет команду задачи через subprocess, перехватывает вывод."""
    task.status = "выполняется"
    task.last_run = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log.info(f"Запуск задачи '{task.name}': {task.command}")

    try:
        result = subprocess.run(
            task.command, shell=True, capture_output=True, text=True, timeout=60
        )
        task.last_stdout = result.stdout.strip()
        task.last_stderr = result.stderr.strip()
        task.last_returncode = result.returncode

        if result.returncode != 0:
            task.status = "ошибка"
            log.error(f"Задача '{task.name}' вернула код {result.returncode}: {task.last_stderr[:200]}")
        else:
            task.status = "выполнена"
            log.info(f"Задача '{task.name}' выполнена успешно")
    except subprocess.TimeoutExpired:
        task.status = "таймаут"
        task.last_stderr = "Превышено время ожидания (60с)"
        log.error(f"Задача '{task.name}': таймаут")
    except Exception as e:
        task.status = "ошибка"
        task.last_stderr = str(e)
        log.error(f"Задача '{task.name}' ошибка: {e}")


# ═══════════════════════════════════════════════════════
# Потоки задач
# ═══════════════════════════════════════════════════════

def _thread_once(task: TaskEntry):
    """Запускает команду один раз через N секунд."""
    task.next_run = datetime.fromtimestamp(time.time() + task.param).strftime("%H:%M:%S")
    task.stop_event.wait(task.param)
    if not task.stop_event.is_set():
        run_task(task)
        task.status = "завершена"
        task.next_run = "—"


def _thread_repeat(task: TaskEntry):
    """Запускает команду каждые N секунд до остановки."""
    while not task.stop_event.is_set():
        task.next_run = datetime.fromtimestamp(time.time() + task.param).strftime("%H:%M:%S")
        task.stop_event.wait(task.param)
        if not task.stop_event.is_set():
            run_task(task)
            task.status = "повтор"


def _thread_condition(task: TaskEntry):
    """Запускает команду однократно когда CPU% < param."""
    task.status = "ожидание условия"
    check_interval = 10
    while not task.stop_event.is_set():
        try:
            cpu = psutil.cpu_percent(interval=1)
            if cpu < task.param:
                log.info(f"Задача '{task.name}': условие CPU<{task.param}% выполнено ({cpu:.1f}%)")
                run_task(task)
                task.status = "завершена (условие)"
                task.next_run = "—"
                break
        except Exception as e:
            log.error(f"_thread_condition error: {e}")
        task.stop_event.wait(check_interval)


# ═══════════════════════════════════════════════════════
# Публичные функции
# ═══════════════════════════════════════════════════════

def add_task(name: str, command: str, task_type: str, param: float):
    """
    Добавляет задачу в планировщик.

    Args:
        name: уникальное имя задачи
        command: команда для выполнения
        task_type: 'once' | 'repeat' | 'condition'
        param: задержка/интервал в секундах или порог CPU%
    """
    # Валидация
    if not name.strip():
        print("  Имя задачи не может быть пустым.")
        return
    if not command.strip():
        print("  Команда не может быть пустой.")
        return
    if task_type not in ("once", "repeat", "condition"):
        print("  Тип задачи: once, repeat или condition.")
        return

    with _lock:
        if name in _tasks:
            print(f"  Задача '{name}' уже существует.")
            return

    if task_type == "repeat" and param < 5:
        if not confirm(f"  Интервал {param}с — меньше 5 секунд. Продолжить?"):
            print("  Операция отменена.")
            return

    task = TaskEntry(name=name, command=command, task_type=task_type, param=param)

    thread_fn = {"once": _thread_once, "repeat": _thread_repeat,
                 "condition": _thread_condition}[task_type]

    t = threading.Thread(target=thread_fn, args=(task,), daemon=True)
    task.thread = t

    with _lock:
        _tasks[name] = task

    t.start()
    print(f"  Задача '{name}' добавлена и запущена.")
    log.info(f"add_task: '{name}' type={task_type} param={param} cmd={command}")


def list_tasks():
    """Выводит таблицу всех задач."""
    with _lock:
        tasks = list(_tasks.values())

    if not tasks:
        print("  Нет активных задач.")
        return

    rows = [[t.name, t.task_type, t.command[:30], t.status, t.next_run or "—"]
            for t in tasks]
    print_table(["Имя", "Тип", "Команда", "Статус", "Следующий запуск"], rows)
    log.info(f"list_tasks: {len(rows)} задач")


def delete_task(name: str):
    """Останавливает поток задачи и удаляет её."""
    with _lock:
        task = _tasks.get(name)

    if not task:
        print(f"  Задача '{name}' не найдена.")
        return

    task.stop_event.set()
    if task.thread and task.thread.is_alive():
        task.thread.join(timeout=3)

    with _lock:
        _tasks.pop(name, None)

    print(f"  Задача '{name}' удалена.")
    log.info(f"delete_task: '{name}'")


def show_task_output(name: str):
    """Выводит stdout и stderr последнего запуска задачи."""
    with _lock:
        task = _tasks.get(name)

    if not task:
        print(f"  Задача '{name}' не найдена.")
        return

    print(f"\n  Задача: {name}")
    print(f"  Последний запуск: {task.last_run or 'ещё не запускалась'}")
    print(f"  Код возврата: {task.last_returncode}")
    print(f"\n  STDOUT:\n{task.last_stdout or '  (пусто)'}")
    print(f"\n  STDERR:\n{task.last_stderr or '  (пусто)'}")


def stop_all_tasks():
    """Останавливает все задачи — вызывается при завершении программы."""
    with _lock:
        tasks = list(_tasks.values())
    for task in tasks:
        task.stop_event.set()
    for task in tasks:
        if task.thread and task.thread.is_alive():
            task.thread.join(timeout=2)
    log.info("Все задачи планировщика остановлены")


# ═══════════════════════════════════════════════════════
# Меню подсистемы
# ═══════════════════════════════════════════════════════

def run():
    """Точка входа из главного меню."""
    while True:
        print("\n=== Планировщик задач ===")
        print("1. Список задач")
        print("2. Добавить задачу (once — один раз)")
        print("3. Добавить задачу (repeat — периодически)")
        print("4. Добавить задачу (condition — по условию CPU)")
        print("5. Вывод последнего запуска")
        print("6. Удалить задачу")
        print("0. Назад")
        choice = input("Выбор: ").strip()

        if choice == "1":
            list_tasks()
        elif choice == "2":
            name = input("  Имя задачи: ").strip()
            cmd  = input("  Команда: ").strip()
            sec  = input("  Задержка (сек): ").strip()
            if name and cmd and sec.replace(".", "").isdigit():
                add_task(name, cmd, "once", float(sec))
        elif choice == "3":
            name = input("  Имя задачи: ").strip()
            cmd  = input("  Команда: ").strip()
            sec  = input("  Интервал (сек): ").strip()
            if name and cmd and sec.replace(".", "").isdigit():
                add_task(name, cmd, "repeat", float(sec))
        elif choice == "4":
            name = input("  Имя задачи: ").strip()
            cmd  = input("  Команда: ").strip()
            thr  = input("  Запустить когда CPU < (%): ").strip()
            if name and cmd and thr.replace(".", "").isdigit():
                add_task(name, cmd, "condition", float(thr))
        elif choice == "5":
            name = input("  Имя задачи: ").strip()
            if name:
                show_task_output(name)
        elif choice == "6":
            name = input("  Имя задачи: ").strip()
            if name:
                delete_task(name)
        elif choice == "0":
            break
        else:
            print("  Неверный ввод.")
