import os
import platform
import signal
import time

import psutil

from logger import get_logger
from utils import confirm, format_bytes, print_table

log = get_logger("process_manager")
_MY_PID = os.getpid()


# ── Часть А: список процессов ──────────────────────────────────────────────

def list_processes(sort_by="cpu", filter_user=None, min_cpu=None, min_ram=None):
    procs = []
    for proc in psutil.process_iter(
        ["pid", "name", "status", "cpu_percent", "memory_info", "username", "create_time"]
    ):
        try:
            info = proc.info
            cpu  = info.get("cpu_percent") or 0.0
            mem  = (info.get("memory_info") or psutil.pmem(0, 0)).rss / 1024 / 1024
            user = info.get("username") or ""
            ct   = info.get("create_time") or 0
            started = time.strftime("%H:%M:%S", time.localtime(ct))

            if filter_user and filter_user.lower() not in user.lower():
                continue
            if min_cpu is not None and cpu < min_cpu:
                continue
            if min_ram is not None and mem < min_ram:
                continue

            procs.append({
                "pid": info["pid"], "name": (info.get("name") or "")[:25],
                "status": info.get("status") or "", "cpu": cpu,
                "ram": mem, "user": user[:20], "started": started,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    key_map = {
        "cpu":  lambda p: p["cpu"],
        "ram":  lambda p: p["ram"],
        "pid":  lambda p: p["pid"],
        "name": lambda p: p["name"].lower(),
    }
    procs.sort(key=key_map.get(sort_by, key_map["cpu"]), reverse=(sort_by in ("cpu", "ram")))

    rows = [[p["pid"], p["name"], p["status"],
             f"{p['cpu']:.1f}", f"{p['ram']:.1f} МБ",
             p["user"], p["started"]] for p in procs]
    print(f"\nПроцессов: {len(rows)}")
    print_table(["PID", "Имя", "Статус", "CPU %", "RAM", "Пользователь", "Запущен"], rows)
    log.info(f"Список процессов: {len(rows)} записей, sort={sort_by}")


# ── Часть Б: поиск и детали ────────────────────────────────────────────────

def find_by_name(name: str):
    found = []
    for proc in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_info"]):
        try:
            if name.lower() in (proc.info.get("name") or "").lower():
                mem = (proc.info.get("memory_info") or psutil.pmem(0, 0)).rss / 1024 / 1024
                found.append([
                    proc.info["pid"],
                    (proc.info.get("name") or "")[:30],
                    f"{proc.info.get('cpu_percent', 0):.1f}",
                    f"{mem:.1f} МБ",
                    (proc.info.get("username") or "")[:20],
                ])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if not found:
        print(f"  Процессы с именем '{name}' не найдены.")
        return
    print(f"\nНайдено: {len(found)}")
    print_table(["PID", "Имя", "CPU %", "RAM", "Пользователь"], found)
    log.info(f"Поиск '{name}': найдено {len(found)}")


def process_details(pid: int):
    try:
        proc = psutil.Process(pid)
        print(f"\n=== Детали процесса PID={pid} ===")
        print(f"  Имя:             {proc.name()}")
        print(f"  Статус:          {proc.status()}")
        print(f"  Пользователь:    {proc.username()}")
        try:
            print(f"  Исполняемый:     {proc.exe()}")
            print(f"  Рабочий каталог: {proc.cwd()}")
            print(f"  Командная строка:{' '.join(proc.cmdline())[:80]}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("  (нет доступа к деталям)")

        try:
            files = proc.open_files()
            print(f"\n  Открытые файлы ({len(files)}):")
            for f in files[:8]:
                print(f"    {f.path}")
            if len(files) > 8:
                print(f"    ... ещё {len(files) - 8}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Открытые файлы: нет доступа")

        try:
            conns = proc.net_connections()
            print(f"\n  Сетевые соединения ({len(conns)}):")
            for c in conns[:5]:
                la = f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "?"
                ra = f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "?"
                print(f"    {c.type.name} {la} -> {ra} [{c.status}]")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Соединения: нет доступа")

        try:
            children = proc.children(recursive=True)
            print(f"\n  Дочерние процессы ({len(children)}):")
            for ch in children[:5]:
                print(f"    PID={ch.pid}  {ch.name()}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Дочерние процессы: нет доступа")

        try:
            env = proc.environ()
            print(f"\n  Переменные окружения ({len(env)}):")
            for k, v in list(env.items())[:5]:
                print(f"    {k}={v[:60]}")
            if len(env) > 5:
                print(f"    ... ещё {len(env) - 5}")
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            print("\n  Переменные окружения: нет доступа")

        log.info(f"Детали процесса PID={pid} выведены")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
        log.warning(f"PID={pid} не найден")
    except Exception as e:
        log.error(f"Ошибка деталей PID={pid}: {e}")
        print(f"  Ошибка: {e}")


# ── Часть В: управление ────────────────────────────────────────────────────

_SYS_USERS = {"root", "system", "daemon", "nt authority\\system"}


def _is_system(proc: psutil.Process) -> bool:
    if proc.pid < 100:
        return True
    try:
        return (proc.username() or "").lower() in _SYS_USERS
    except (psutil.AccessDenied, psutil.NoSuchProcess):
        return False


def kill_process(pid: int, force: bool = False):
    if pid == _MY_PID:
        print("  Нельзя завершить собственный процесс программы.")
        log.warning(f"Попытка завершить себя PID={pid} — заблокировано")
        return
    try:
        proc = psutil.Process(pid)
        name = proc.name()

        if _is_system(proc):
            if not confirm(f"Процесс PID={pid} ({name}) системный. Продолжить?"):
                print("  Операция отменена.")
                return

        if force:
            proc.kill()
            action = "SIGKILL"
        else:
            proc.terminate()
            action = "SIGTERM"

        print(f"  Сигнал {action} отправлен процессу PID={pid} ({name}).")
        log.info(f"Завершён PID={pid} имя={name} сигнал={action}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
        log.warning(f"PID={pid} не найден при завершении")
    except psutil.AccessDenied:
        print(f"  Нет прав для завершения PID={pid}.")
        log.error(f"Нет доступа к PID={pid}")
    except Exception as e:
        log.error(f"Ошибка завершения PID={pid}: {e}")
        print(f"  Ошибка: {e}")


def suspend_process(pid: int):
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        if platform.system() == "Windows":
            proc.suspend()
        else:
            proc.send_signal(signal.SIGSTOP)
        print(f"  Процесс PID={pid} ({name}) приостановлен.")
        log.info(f"Приостановлен PID={pid} имя={name}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
    except psutil.AccessDenied:
        print(f"  Нет прав для PID={pid}.")
        log.error(f"Нет доступа при приостановке PID={pid}")
    except Exception as e:
        log.error(f"Ошибка приостановки PID={pid}: {e}")
        print(f"  Ошибка: {e}")


def resume_process(pid: int):
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        if platform.system() == "Windows":
            proc.resume()
        else:
            proc.send_signal(signal.SIGCONT)
        print(f"  Процесс PID={pid} ({name}) возобновлён.")
        log.info(f"Возобновлён PID={pid} имя={name}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
    except psutil.AccessDenied:
        print(f"  Нет прав для PID={pid}.")
        log.error(f"Нет доступа при возобновлении PID={pid}")
    except Exception as e:
        log.error(f"Ошибка возобновления PID={pid}: {e}")
        print(f"  Ошибка: {e}")


def set_priority(pid: int, level: int):
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        proc.nice(level)
        print(f"  Приоритет PID={pid} ({name}) установлен: {level}")
        log.info(f"Приоритет PID={pid} имя={name} nice={level}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не найден.")
    except psutil.AccessDenied:
        print(f"  Нет прав для PID={pid}.")
        log.error(f"Нет доступа при смене приоритета PID={pid}")
    except Exception as e:
        log.error(f"Ошибка приоритета PID={pid}: {e}")
        print(f"  Ошибка: {e}")


# ── Меню подсистемы ────────────────────────────────────────────────────────

def run():
    while True:
        print("\n=== Менеджер процессов ===")
        print("1. Список процессов (по CPU)")
        print("2. Список процессов (по RAM)")
        print("3. Поиск процесса по имени")
        print("4. Детали процесса по PID")
        print("5. Завершить процесс (SIGTERM)")
        print("6. Завершить принудительно (SIGKILL)")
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
            name = input("  Имя (или часть): ").strip()
            if name:
                find_by_name(name)
        elif choice == "4":
            pid = input("  PID: ").strip()
            if pid.isdigit():
                process_details(int(pid))
        elif choice == "5":
            pid = input("  PID: ").strip()
            if pid.isdigit():
                kill_process(int(pid), force=False)
        elif choice == "6":
            pid = input("  PID: ").strip()
            if pid.isdigit():
                kill_process(int(pid), force=True)
        elif choice == "7":
            pid = input("  PID: ").strip()
            if pid.isdigit():
                suspend_process(int(pid))
        elif choice == "8":
            pid = input("  PID: ").strip()
            if pid.isdigit():
                resume_process(int(pid))
        elif choice == "9":
            pid = input("  PID: ").strip()
            lvl = input("  Приоритет (-20..19): ").strip()
            if pid.isdigit() and lvl.lstrip("-").isdigit():
                set_priority(int(pid), int(lvl))
        elif choice == "0":
            break
        else:
            print("  Неверный ввод.")
