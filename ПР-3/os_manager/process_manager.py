# process_manager.py — менеджер процессов

import os
import platform
import signal
import time

import psutil

from logger import get_logger
from utils import confirm, format_bytes, print_table

log = get_logger("process_manager")

_SELF_PID = os.getpid()


# ─────────────────────────────────────────────
# ЧАСТЬ А — Список процессов
# ─────────────────────────────────────────────

def list_processes(sort_by="cpu", filter_user=None, min_cpu=None, min_ram=None):
    """Выводит список процессов с фильтрацией и сортировкой."""
    procs = []
    for proc in psutil.process_iter(
        ["pid", "name", "status", "cpu_percent", "memory_info", "username", "create_time"]
    ):
        try:
            info = proc.info
            cpu = info.get("cpu_percent") or 0.0
            mem_bytes = (info.get("memory_info") or psutil.pmem(0, 0)).rss
            mem_mb = mem_bytes / 1024 / 1024
            user = info.get("username") or ""
            ctime = info.get("create_time") or 0
            started = time.strftime("%H:%M:%S", time.localtime(ctime))

            if filter_user and filter_user.lower() not in user.lower():
                continue
            if min_cpu is not None and cpu < min_cpu:
                continue
            if min_ram is not None and mem_mb < min_ram:
                continue

            procs.append({
                "pid": info["pid"],
                "name": (info.get("name") or "")[:25],
                "status": info.get("status") or "",
                "cpu": cpu,
                "ram_mb": mem_mb,
                "user": user[:20],
                "started": started,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    sort_map = {
        "cpu": lambda p: p["cpu"],
        "ram": lambda p: p["ram_mb"],
        "pid": lambda p: p["pid"],
        "name": lambda p: p["name"].lower(),
    }
    procs.sort(key=sort_map.get(sort_by, sort_map["cpu"]), reverse=(sort_by in ("cpu", "ram")))

    headers = ["PID", "Имя", "Статус", "CPU %", "RAM", "Пользователь", "Запущен"]
    rows = [
        [
            p["pid"],
            p["name"],
            p["status"],
            f"{p['cpu']:.1f}",
            f"{p['ram_mb']:.1f} МБ",
            p["user"],
            p["started"],
        ]
        for p in procs
    ]
    print(f"\nПроцессов: {len(rows)}")
    print_table(headers, rows)
    log.info(f"Список процессов выведен: {len(rows)} записей")


# ─────────────────────────────────────────────
# ЧАСТЬ Б — Поиск и детали
# ─────────────────────────────────────────────

def find_by_name(name: str):
    """Находит все процессы, в имени которых есть переданная строка."""
    found = []
    for proc in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_info"]):
        try:
            if name.lower() in (proc.info.get("name") or "").lower():
                mem_mb = (proc.info.get("memory_info") or psutil.pmem(0, 0)).rss / 1024 / 1024
                found.append([
                    proc.info["pid"],
                    proc.info.get("name", "")[:30],
                    f"{proc.info.get('cpu_percent', 0):.1f}",
                    f"{mem_mb:.1f} МБ",
                    (proc.info.get("username") or "")[:20],
                ])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if not found:
        print(f"  Процессы с именем '{name}' не найдены.")
        return

    print(f"\nНайдено: {len(found)}")
    print_table(["PID", "Имя", "CPU %", "RAM", "Пользователь"], found)
    log.info(f"Поиск процессов по имени '{name}': найдено {len(found)}")


def process_details(pid: int):
    """Выводит подробную информацию о процессе."""
    try:
        proc = psutil.Process(pid)

        print(f"\n=== Детали процесса PID={pid} ===")
        print(f"  Имя:             {proc.name()}")
        print(f"  Статус:          {proc.status()}")
        print(f"  Пользователь:    {proc.username()}")
        try:
            print(f"  Исполняемый файл:{proc.exe()}")
            print(f"  Рабочий каталог: {proc.cwd()}")
            print(f"  Командная строка:{' '.join(proc.cmdline())[:80]}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("  (нет доступа к деталям)")

        # Открытые файлы
        try:
            files = proc.open_files()
            print(f"\n  Открытые файлы ({len(files)}):")
            for f in files[:10]:
                print(f"    {f.path}")
            if len(files) > 10:
                print(f"    ... ещё {len(files) - 10}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Открытые файлы: нет доступа")

        # Сетевые соединения
        try:
            conns = proc.net_connections()
            print(f"\n  Сетевые соединения ({len(conns)}):")
            for c in conns[:5]:
                laddr = f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "?"
                raddr = f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "?"
                print(f"    {c.type.name} {laddr} → {raddr}  [{c.status}]")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Соединения: нет доступа")

        # Дочерние процессы
        try:
            children = proc.children(recursive=True)
            print(f"\n  Дочерние процессы ({len(children)}):")
            for child in children[:5]:
                print(f"    PID={child.pid}  {child.name()}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Дочерние процессы: нет доступа")

        # Переменные окружения
        try:
            env = proc.environ()
            print(f"\n  Переменные окружения ({len(env)}):")
            for k, v in list(env.items())[:5]:
                print(f"    {k}={v[:50]}")
            if len(env) > 5:
                print(f"    ... ещё {len(env) - 5}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Переменные окружения: нет доступа")

        log.info(f"Детали процесса PID={pid} выведены")

    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
        log.warning(f"Процесс PID={pid} не найден при запросе деталей")
    except Exception as e:
        log.error(f"Ошибка при получении деталей PID={pid}: {e}")
        print(f"  Ошибка: {e}")


# ─────────────────────────────────────────────
# ЧАСТЬ В — Управление процессами
# ─────────────────────────────────────────────

_SYSTEM_USERS = {"root", "system", "nt authority\\system", "daemon"}


def _is_dangerous(proc: psutil.Process) -> bool:
    """Проверяет, является ли процесс потенциально опасным для завершения."""
    if proc.pid < 100:
        return True
    try:
        user = (proc.username() or "").lower()
        if any(su in user for su in _SYSTEM_USERS):
            return True
    except (psutil.AccessDenied, psutil.NoSuchProcess):
        pass
    return False


def kill_process(pid: int, force: bool = False):
    """Завершает процесс. force=False → SIGTERM, force=True → SIGKILL."""
    if pid == _SELF_PID:
        print("  Нельзя завершить собственный процесс программы.")
        log.warning(f"Попытка завершить собственный PID={pid} — заблокировано")
        return

    try:
        proc = psutil.Process(pid)
        name = proc.name()

        if _is_dangerous(proc):
            if not confirm(f"Процесс PID={pid} ({name}) выглядит системным. Продолжить?"):
                print("  Операция отменена.")
                return

        if force:
            proc.kill()
            action = "SIGKILL"
        else:
            proc.terminate()
            action = "SIGTERM"

        print(f"  Сигнал {action} отправлен процессу PID={pid} ({name}).")
        log.info(f"Завершён процесс PID={pid} имя={name} сигнал={action}")

    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
        log.warning(f"Процесс PID={pid} не найден при попытке завершения")
    except psutil.AccessDenied:
        print(f"  Нет прав для завершения PID={pid}.")
        log.error(f"Нет прав доступа к PID={pid}")
    except Exception as e:
        log.error(f"Ошибка при завершении PID={pid}: {e}")
        print(f"  Ошибка: {e}")


def suspend_process(pid: int):
    """Приостанавливает процесс."""
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        if platform.system() == "Windows":
            proc.suspend()
        else:
            proc.send_signal(signal.SIGSTOP)
        print(f"  Процесс PID={pid} ({name}) приостановлен.")
        log.info(f"Приостановлен процесс PID={pid} имя={name}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
    except psutil.AccessDenied:
        print(f"  Нет прав для управления PID={pid}.")
        log.error(f"Нет прав при приостановке PID={pid}")
    except Exception as e:
        log.error(f"Ошибка при приостановке PID={pid}: {e}")
        print(f"  Ошибка: {e}")


def resume_process(pid: int):
    """Возобновляет выполнение процесса."""
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        if platform.system() == "Windows":
            proc.resume()
        else:
            proc.send_signal(signal.SIGCONT)
        print(f"  Процесс PID={pid} ({name}) возобновлён.")
        log.info(f"Возобновлён процесс PID={pid} имя={name}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
    except psutil.AccessDenied:
        print(f"  Нет прав для управления PID={pid}.")
        log.error(f"Нет прав при возобновлении PID={pid}")
    except Exception as e:
        log.error(f"Ошибка при возобновлении PID={pid}: {e}")
        print(f"  Ошибка: {e}")


def set_priority(pid: int, level: int):
    """Устанавливает nice-значение процессу (от -20 до 19)."""
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        proc.nice(level)
        print(f"  Приоритет PID={pid} ({name}) установлен: {level}")
        log.info(f"Приоритет PID={pid} имя={name} nice={level}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
    except psutil.AccessDenied:
        print(f"  Нет прав для изменения приоритета PID={pid}.")
        log.error(f"Нет прав при установке приоритета PID={pid}")
    except Exception as e:
        log.error(f"Ошибка при установке приоритета PID={pid}: {e}")
        print(f"  Ошибка: {e}")


# ─────────────────────────────────────────────
# Меню подсистемы
# ─────────────────────────────────────────────

def run():
    """Точка входа из главного меню."""
    while True:
        print("\n=== Менеджер процессов ===")
        print("1. Список процессов (сортировка по CPU)")
        print("2. Список процессов (сортировка по RAM)")
        print("3. Поиск процесса по имени")
        print("4. Детали процесса по PID")
        print("5. Завершить процесс (SIGTERM)")
        print("6. Принудительно завершить (SIGKILL)")
        print("7. Приостановить процесс")
        print("8. Возобновить процесс")
        print("9. Установить приоритет (nice)")
        print("0. Назад")
        choice = input("Выбор: ").strip()

        if choice == "1":
            list_processes(sort_by="cpu")
        elif choice == "2":
            list_processes(sort_by="ram")
        elif choice == "3":
            name = input("  Введите часть имени: ").strip()
            if name:
                find_by_name(name)
        elif choice == "4":
            pid = input("  Введите PID: ").strip()
            if pid.isdigit():
                process_details(int(pid))
        elif choice == "5":
            pid = input("  PID для завершения: ").strip()
            if pid.isdigit():
                kill_process(int(pid), force=False)
        elif choice == "6":
            pid = input("  PID для принудительного завершения: ").strip()
            if pid.isdigit():
                kill_process(int(pid), force=True)
        elif choice == "7":
            pid = input("  PID для приостановки: ").strip()
            if pid.isdigit():
                suspend_process(int(pid))
        elif choice == "8":
            pid = input("  PID для возобновления: ").strip()
            if pid.isdigit():
                resume_process(int(pid))
        elif choice == "9":
            pid = input("  PID: ").strip()
            lvl = input("  Приоритет (nice, -20..19): ").strip()
            if pid.isdigit() and lvl.lstrip("-").isdigit():
                set_priority(int(pid), int(lvl))
        elif choice == "0":
            break
        else:
            print("  Неверный ввод.")
