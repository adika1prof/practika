# system_info.py — информация о системе

import platform
import socket
import time
import urllib.request

import psutil

from logger import get_logger
from utils import format_bytes, format_uptime, progress_bar

log = get_logger("system_info")


def _section(title: str):
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}")


def show_os_info():
    """Секция 1 — Операционная система."""
    _section("Операционная система")
    try:
        uname = platform.uname()
        boot_time = psutil.boot_time()
        uptime_sec = time.time() - boot_time
        boot_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(boot_time))

        print(f"  ОС:              {uname.system} {uname.release} {uname.version[:40]}")
        print(f"  Версия ядра:     {uname.release}")
        bits = platform.architecture()[0]
        print(f"  Разрядность:     {bits}")
        print(f"  Hostname:        {socket.gethostname()}")
        print(f"  Пользователь:    {psutil.users()[0].name if psutil.users() else 'н/д'}")
        print(f"  Последний запуск:{boot_str}")
        print(f"  Аптайм:          {format_uptime(uptime_sec)}")
        log.info("Секция ОС успешно выведена")
    except Exception as e:
        log.error(f"Ошибка в секции ОС: {e}")
        print(f"  Ошибка: {e}")


def show_cpu_info():
    """Секция 2 — Процессор."""
    _section("Процессор")
    try:
        freq = psutil.cpu_freq()
        cpu_pct = psutil.cpu_percent(interval=1)
        per_core = psutil.cpu_percent(interval=None, percpu=True)

        print(f"  Модель:          {platform.processor() or 'н/д'}")
        print(f"  Физ. ядер:       {psutil.cpu_count(logical=False)}")
        print(f"  Логич. потоков:  {psutil.cpu_count(logical=True)}")
        if freq:
            print(f"  Частота текущ.:  {freq.current:.0f} МГц")
            print(f"  Частота макс.:   {freq.max:.0f} МГц")
        print(f"  Загрузка CPU:    {progress_bar(cpu_pct)}")
        print()
        for i, pct in enumerate(per_core):
            print(f"  Ядро {i:<3}        {progress_bar(pct)}")
        log.info(f"CPU: {cpu_pct:.1f}% нагрузка")
    except Exception as e:
        log.error(f"Ошибка в секции CPU: {e}")
        print(f"  Ошибка: {e}")


def show_memory_info():
    """Секция 3 — Память."""
    _section("Оперативная память")
    try:
        ram = psutil.virtual_memory()
        swap = psutil.swap_memory()

        print(f"  Всего RAM:       {format_bytes(ram.total)}")
        print(f"  Использовано:    {format_bytes(ram.used)}")
        print(f"  Свободно:        {format_bytes(ram.available)}")
        print(f"  Загрузка RAM:    {progress_bar(ram.percent)}")
        print()
        print(f"  Всего Swap:      {format_bytes(swap.total)}")
        print(f"  Использовано:    {format_bytes(swap.used)}")
        print(f"  Свободно:        {format_bytes(swap.free)}")
        print(f"  Загрузка Swap:   {progress_bar(swap.percent)}")
        log.info(f"RAM: {ram.percent:.1f}%, Swap: {swap.percent:.1f}%")
    except Exception as e:
        log.error(f"Ошибка в секции памяти: {e}")
        print(f"  Ошибка: {e}")


def show_network_info():
    """Секция 4 — Сеть."""
    _section("Сеть")
    try:
        addrs = psutil.net_if_addrs()
        for iface, addr_list in addrs.items():
            print(f"\n  Интерфейс: {iface}")
            for addr in addr_list:
                if addr.family == socket.AF_INET:
                    print(f"    IPv4:  {addr.address}")
                elif addr.family == socket.AF_INET6:
                    print(f"    IPv6:  {addr.address}")
                elif addr.family == psutil.AF_LINK:
                    print(f"    MAC:   {addr.address}")

        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=5) as resp:
                external_ip = resp.read().decode()
            print(f"\n  Внешний IP:      {external_ip}")
            log.info(f"Внешний IP: {external_ip}")
        except Exception:
            print("\n  Внешний IP:      недоступен (нет интернета)")
            log.warning("Не удалось получить внешний IP")

        log.info("Секция сети успешно выведена")
    except Exception as e:
        log.error(f"Ошибка в секции сети: {e}")
        print(f"  Ошибка: {e}")


def run():
    """Точка входа из главного меню."""
    log.info("Запуск подсистемы: Информация о системе")
    show_os_info()
    show_cpu_info()
    show_memory_info()
    show_network_info()
    print()
    input("  Нажмите Enter для возврата в меню...")
