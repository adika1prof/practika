# utils.py — вспомогательные функции

def format_bytes(n):
    """Принимает число байт, возвращает строку в удобочитаемом виде."""
    if n < 1024:
        return f"{n} B"
    elif n < 1024 ** 2:
        return f"{n / 1024:.2f} KB"
    elif n < 1024 ** 3:
        return f"{n / 1024 ** 2:.2f} MB"
    else:
        return f"{n / 1024 ** 3:.2f} GB"


def format_uptime(seconds):
    """Принимает секунды, возвращает строку вида '3д 2ч 15м 40с'."""
    seconds = int(seconds)
    days = seconds // 86400
    seconds %= 86400
    hours = seconds // 3600
    seconds %= 3600
    minutes = seconds // 60
    seconds %= 60
    parts = []
    if days:
        parts.append(f"{days}д")
    if hours:
        parts.append(f"{hours}ч")
    if minutes:
        parts.append(f"{minutes}м")
    parts.append(f"{seconds}с")
    return " ".join(parts)


def progress_bar(percent, width=20):
    """Возвращает текстовую прогресс-бару вида [████░░░░░░] 45.0%."""
    percent = max(0.0, min(100.0, float(percent)))
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percent:.1f}%"


def print_table(headers, rows):
    """Выводит таблицу с выровненными столбцами без сторонних библиотек."""
    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    def fmt_row(items):
        return "  ".join(str(item).ljust(col_widths[i]) for i, item in enumerate(items))

    separator = "  ".join("-" * w for w in col_widths)
    print(fmt_row(headers))
    print(separator)
    for row in rows:
        print(fmt_row(row))


def confirm(prompt):
    """Выводит вопрос и ждёт y или n. Возвращает True/False."""
    while True:
        answer = input(f"{prompt} [y/n]: ").strip().lower()
        if answer == "y":
            return True
        elif answer == "n":
            return False
        else:
            print("Пожалуйста, введите y или n.")


if __name__ == "__main__":
    print("=== format_bytes ===")
    for n in [1023, 1024, 1_500_000, 2_000_000_000]:
        print(f"  {n} → {format_bytes(n)}")

    print("\n=== format_uptime ===")
    for s in [0, 59, 3661, 90061, 259200]:
        print(f"  {s}с → {format_uptime(s)}")

    print("\n=== progress_bar ===")
    for p in [0, 25, 50, 75, 100]:
        print(f"  {p}% → {progress_bar(p)}")

    print("\n=== print_table ===")
    print_table(
        ["PID", "Имя", "CPU %", "RAM"],
        [
            [1234, "python", "12.5", "45.2 MB"],
            [5678, "chrome", "5.1", "512.0 MB"],
        ]
    )

    print("\n=== confirm ===")
    result = confirm("Продолжить тест?")
    print(f"  Ответ: {result}")
