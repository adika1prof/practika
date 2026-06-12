"""
resource_monitor.py — Мониторинг ресурсов (Шаг 7).
Части А (живой мониторинг), Б (запись в CSV), В (пороговые уведомления).
"""

import csv
import os
import threading
import time
from datetime import datetime

import psutil

from logger import get_logger
from utils import format_bytes, progress_bar

log = get_logger("resource_monitor")

# Глобальные события для управления потоками
_monitor_stop = threading.Event()
_alert_stop = threading.Event()


# ═══════════════════════════════════════════════════════
# ЧАСТЬ А — Живой мониторинг
# ═══════════════════════════════════════════════════════

def _collect_metrics():
    """Собирает текущие метрики системы."""
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()
    disks = psutil.disk_partitions()
    net = psutil.net_io_counters()
    proc_count = len(psutil.pids())

    # Топ-5 по CPU
    top_cpu = []
    top_ram = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
        try:
            top_cpu.append((p.info["pid"], p.info.get("name", "")[:20],
                            p.info.get("cpu_percent") or 0))
            mem = (p.info.get("memory_info") or psutil.pmem(0, 0)).rss
            top_ram.append((p.info["pid"], p.info.get("name", "")[:20], mem))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    top_cpu.sort(key=lambda x: x[2], reverse=True)
    top_ram.sort(key=lambda x: x[2], reverse=True)

    return {
        "cpu": cpu, "ram": ram, "swap": swap,
        "disks": disks, "net": net,
        "proc_count": proc_count,
        "top_cpu": top_cpu[:5],
        "top_ram": top_ram[:5],
        "time": datetime.now().strftime("%H:%M:%S"),
    }


def _print_monitor(m, prev_net):
    """Выводит сводку мониторинга."""
    os.system("cls" if os.name == "nt" else "clear")
    print(f"  OS Monitor  |  {m['time']}  |  Ctrl+C или Enter для остановки")
    print("=" * 60)

    print(f"\n  CPU:   {progress_bar(m['cpu'])}")
    print(f"  RAM:   {progress_bar(m['ram'].percent)}  "
          f"({format_bytes(m['ram'].used)} / {format_bytes(m['ram'].total)})")
    print(f"  Swap:  {progress_bar(m['swap'].percent)}  "
          f"({format_bytes(m['swap'].used)} / {format_bytes(m['swap'].total)})")

    print("\n  Диски:")
    for part in m["disks"]:
        try:
            usage = psutil.disk_usage(part.mountpoint)
            print(f"    {part.device:<12} {progress_bar(usage.percent)}  "
                  f"{format_bytes(usage.used)}/{format_bytes(usage.total)}")
        except (PermissionError, OSError):
            pass

    if prev_net:
        sent_kb = (m["net"].bytes_sent - prev_net.bytes_sent) / 1024
        recv_kb = (m["net"].bytes_recv - prev_net.bytes_recv) / 1024
        print(f"\n  Сеть:  ↑ {sent_kb:.1f} КБ/с  ↓ {recv_kb:.1f} КБ/с")

    print(f"\n  Процессов: {m['proc_count']}")

    print("\n  Топ-5 по CPU:")
    for pid, name, cpu in m["top_cpu"]:
        print(f"    PID={pid:<6} {name:<20} {cpu:.1f}%")

    print("\n  Топ-5 по RAM:")
    for pid, name, mem in m["top_ram"]:
        print(f"    PID={pid:<6} {name:<20} {format_bytes(mem)}")


def start_monitor(interval: int = 2):
    """Запускает живой мониторинг в фоновом потоке."""
    _monitor_stop.clear()
    prev_net = [None]

    def monitor_loop():
        while not _monitor_stop.is_set():
            try:
                m = _collect_metrics()
                _print_monitor(m, prev_net[0])
                prev_net[0] = m["net"]
            except Exception as e:
                log.error(f"monitor_loop error: {e}")
            _monitor_stop.wait(interval)

    t = threading.Thread(target=monitor_loop, daemon=True)
    t.start()
    log.info("Живой мониторинг запущен")

    try:
        input("\nНажмите Enter для остановки...\n")
    except KeyboardInterrupt:
        pass

    _monitor_stop.set()
    t.join(timeout=interval + 1)
    os.system("cls" if os.name == "nt" else "clear")
    print("  Мониторинг остановлен.")
    log.info("Живой мониторинг остановлен")


# ═══════════════════════════════════════════════════════
# ЧАСТЬ Б — Запись метрик в CSV
# ═══════════════════════════════════════════════════════

def record_metrics(filename: str = "metrics.csv", interval: int = 2):
    """Записывает метрики в CSV, затем выводит статистику."""
    stop = threading.Event()
    rows_written = [0]

    FIELDNAMES = ["datetime", "cpu", "ram", "swap", "net_sent_kb", "net_recv_kb"]

    log_dir = os.path.join(os.path.dirname(__file__), "logs")
    filepath = os.path.join(log_dir, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()

    prev_net = [psutil.net_io_counters()]

    def record_loop():
        while not stop.is_set():
            try:
                cpu = psutil.cpu_percent(interval=None)
                ram = psutil.virtual_memory().percent
                swap = psutil.swap_memory().percent
                net = psutil.net_io_counters()
                sent_kb = (net.bytes_sent - prev_net[0].bytes_sent) / 1024
                recv_kb = (net.bytes_recv - prev_net[0].bytes_recv) / 1024
                prev_net[0] = net

                row = {
                    "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "cpu": round(cpu, 2),
                    "ram": round(ram, 2),
                    "swap": round(swap, 2),
                    "net_sent_kb": round(sent_kb, 2),
                    "net_recv_kb": round(recv_kb, 2),
                }
                with open(filepath, "a", newline="", encoding="utf-8") as f:
                    csv.DictWriter(f, fieldnames=FIELDNAMES).writerow(row)
                rows_written[0] += 1
            except Exception as e:
                log.error(f"record_loop error: {e}")
            stop.wait(interval)

    t = threading.Thread(target=record_loop, daemon=True)
    t.start()
    print(f"  Запись метрик в {filepath}")
    log.info(f"Запись метрик начата: {filepath}")

    try:
        input("  Нажмите Enter для остановки...\n")
    except KeyboardInterrupt:
        pass

    stop.set()
    t.join(timeout=interval + 1)

    # Статистика
    print(f"\n  Записано строк: {rows_written[0]}")
    try:
        cols = {f: [] for f in FIELDNAMES[1:]}
        with open(filepath, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                for col in cols:
                    try:
                        cols[col].append(float(row[col]))
                    except (ValueError, KeyError):
                        pass

        print(f"\n  {'Метрика':<15} {'Среднее':>10} {'Минимум':>10} {'Максимум':>10}")
        print("  " + "-" * 47)
        for col, vals in cols.items():
            if vals:
                print(f"  {col:<15} {sum(vals)/len(vals):>10.2f} "
                      f"{min(vals):>10.2f} {max(vals):>10.2f}")
    except Exception as e:
        print(f"  Ошибка чтения статистики: {e}")

    log.info(f"Запись метрик остановлена, строк: {rows_written[0]}")


# ═══════════════════════════════════════════════════════
# ЧАСТЬ В — Пороговые уведомления
# ═══════════════════════════════════════════════════════

_alert_thread = None
_last_alert = {}  # {metric: timestamp}
ALERT_COOLDOWN = 60  # секунд


def set_alert(cpu_threshold=None, ram_threshold=None):
    """Запускает фоновый поток проверки пороговых значений."""
    global _alert_thread
    _alert_stop.clear()

    def alert_loop():
        while not _alert_stop.is_set():
            now = time.time()
            try:
                if cpu_threshold is not None:
                    cpu = psutil.cpu_percent(interval=1)
                    if cpu > cpu_threshold:
                        last = _last_alert.get("cpu", 0)
                        if now - last >= ALERT_COOLDOWN:
                            msg = f"⚠ CPU превышен порог: {cpu:.1f}% > {cpu_threshold}%"
                            print(f"\n  {msg}")
                            log.warning(msg)
                            _last_alert["cpu"] = now

                if ram_threshold is not None:
                    ram = psutil.virtual_memory().percent
                    if ram > ram_threshold:
                        last = _last_alert.get("ram", 0)
                        if now - last >= ALERT_COOLDOWN:
                            msg = f"⚠ RAM превышен порог: {ram:.1f}% > {ram_threshold}%"
                            print(f"\n  {msg}")
                            log.warning(msg)
                            _last_alert["ram"] = now
            except Exception as e:
                log.error(f"alert_loop error: {e}")
            _alert_stop.wait(5)

    _alert_thread = threading.Thread(target=alert_loop, daemon=True)
    _alert_thread.start()
    thresholds = []
    if cpu_threshold is not None:
        thresholds.append(f"CPU>{cpu_threshold}%")
    if ram_threshold is not None:
        thresholds.append(f"RAM>{ram_threshold}%")
    print(f"  Мониторинг порогов запущен: {', '.join(thresholds)}")
    log.info(f"set_alert: {', '.join(thresholds)}")


def stop_alerts():
    """Останавливает фоновый поток уведомлений."""
    _alert_stop.set()
    if _alert_thread:
        _alert_thread.join(timeout=6)
    print("  Уведомления остановлены.")
    log.info("Уведомления остановлены")


# ═══════════════════════════════════════════════════════
# Меню подсистемы
# ═══════════════════════════════════════════════════════

def run():
    """Точка входа из главного меню."""
    while True:
        print("\n=== Мониторинг ресурсов ===")
        print("1. Живой мониторинг")
        print("2. Запись метрик в CSV")
        print("3. Установить пороговые уведомления")
        print("4. Остановить уведомления")
        print("0. Назад")
        choice = input("Выбор: ").strip()

        if choice == "1":
            iv = input("  Интервал обновления (сек) [2]: ").strip()
            start_monitor(interval=int(iv) if iv.isdigit() else 2)
        elif choice == "2":
            fn = input("  Имя файла [metrics.csv]: ").strip() or "metrics.csv"
            iv = input("  Интервал (сек) [2]: ").strip()
            record_metrics(filename=fn, interval=int(iv) if iv.isdigit() else 2)
        elif choice == "3":
            c = input("  Порог CPU % (Enter — пропустить): ").strip()
            r = input("  Порог RAM % (Enter — пропустить): ").strip()
            cpu_t = float(c) if c else None
            ram_t = float(r) if r else None
            if cpu_t is not None or ram_t is not None:
                set_alert(cpu_threshold=cpu_t, ram_threshold=ram_t)
            else:
                print("  Пороги не заданы.")
        elif choice == "4":
            stop_alerts()
        elif choice == "0":
            break
        else:
            print("  Неверный ввод.")
