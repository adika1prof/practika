import platform
import socket
import time
import urllib.request

import psutil

from logger import get_logger
from utils import format_bytes, format_uptime, progress_bar

log = get_logger("system_info")


def _title(text):
    print(f"\n{'─' * 50}")
    print(f"  {text}")
    print(f"{'─' * 50}")


def section_os():
    _title("Операционная система")
    try:
        u = platform.uname()
        boot  = psutil.boot_time()
        up    = time.time() - boot
        users = psutil.users()

        print(f"  ОС:              {u.system} {u.release}")
        print(f"  Версия ядра:     {u.version[:60]}")
        print(f"  Разрядность:     {platform.architecture()[0]}")
        print(f"  Hostname:        {socket.gethostname()}")
        print(f"  Пользователь:    {users[0].name if users else 'н/д'}")
        print(f"  Последний запуск:{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(boot))}")
        print(f"  Аптайм:          {format_uptime(up)}")
        log.info("Секция ОС выведена")
    except Exception as e:
        log.error(f"Ошибка секции ОС: {e}")
        print(f"  Ошибка: {e}")


def section_cpu():
    _title("Процессор")
    try:
        freq    = psutil.cpu_freq()
        total   = psutil.cpu_percent(interval=1)
        per_core = psutil.cpu_percent(interval=None, percpu=True)

        print(f"  Модель:          {platform.processor() or 'н/д'}")
        print(f"  Физ. ядер:       {psutil.cpu_count(logical=False)}")
        print(f"  Логич. потоков:  {psutil.cpu_count(logical=True)}")
        if freq:
            print(f"  Частота текущ.:  {freq.current:.0f} МГц")
            print(f"  Частота макс.:   {freq.max:.0f} МГц")
        print(f"  Загрузка CPU:    {progress_bar(total)}")
        print()
        for i, pct in enumerate(per_core):
            print(f"  Ядро {i:<2}          {progress_bar(pct)}")
        log.info(f"Секция CPU выведена, загрузка {total:.1f}%")
    except Exception as e:
        log.error(f"Ошибка секции CPU: {e}")
        print(f"  Ошибка: {e}")


def section_memory():
    _title("Память")
    try:
        ram  = psutil.virtual_memory()
        swap = psutil.swap_memory()

        print(f"  Всего RAM:       {format_bytes(ram.total)}")
        print(f"  Используется:    {format_bytes(ram.used)}")
        print(f"  Свободно:        {format_bytes(ram.available)}")
        print(f"  Загрузка RAM:    {progress_bar(ram.percent)}")
        print()
        print(f"  Всего Swap:      {format_bytes(swap.total)}")
        print(f"  Используется:    {format_bytes(swap.used)}")
        print(f"  Свободно:        {format_bytes(swap.free)}")
        print(f"  Загрузка Swap:   {progress_bar(swap.percent)}")
        log.info("Секция памяти выведена")
    except Exception as e:
        log.error(f"Ошибка секции памяти: {e}")
        print(f"  Ошибка: {e}")


def section_network():
    _title("Сеть")
    try:
        for iface, addrs in psutil.net_if_addrs().items():
            print(f"\n  Интерфейс: {iface}")
            for addr in addrs:
                if addr.family == socket.AF_INET:
                    print(f"    IPv4:  {addr.address}")
                elif addr.family == socket.AF_INET6:
                    print(f"    IPv6:  {addr.address}")
                elif addr.family == psutil.AF_LINK:
                    print(f"    MAC:   {addr.address}")

        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=5) as r:
                ext_ip = r.read().decode()
            print(f"\n  Внешний IP:      {ext_ip}")
            log.info(f"Внешний IP: {ext_ip}")
        except Exception:
            print("\n  Внешний IP:      недоступен")
            log.warning("Не удалось получить внешний IP")

        log.info("Секция сети выведена")
    except Exception as e:
        log.error(f"Ошибка секции сети: {e}")
        print(f"  Ошибка: {e}")


def run():
    log.info("Запуск: информация о системе")
    section_os()
    section_cpu()
    section_memory()
    section_network()
    print()
    input("  Нажмите Enter для возврата в меню...")
