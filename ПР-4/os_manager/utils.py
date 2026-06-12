def format_bytes(n):
    if n < 1024:
        return f"{n} B"
    elif n < 1024 ** 2:
        return f"{n / 1024:.2f} KB"
    elif n < 1024 ** 3:
        return f"{n / 1024 ** 2:.2f} MB"
    else:
        return f"{n / 1024 ** 3:.2f} GB"


def format_uptime(seconds):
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
    percent = max(0.0, min(100.0, float(percent)))
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percent:.1f}%"


def print_table(headers, rows):
    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    def fmt(items):
        return "  ".join(str(item).ljust(col_widths[i]) for i, item in enumerate(items))

    print(fmt(headers))
    print("  ".join("-" * w for w in col_widths))
    for row in rows:
        print(fmt(row))


def confirm(prompt):
    while True:
        ans = input(f"{prompt} [y/n]: ").strip().lower()
        if ans == "y":
            return True
        elif ans == "n":
            return False
        print("Введите y или n.")


if __name__ == "__main__":
    print("=== format_bytes ===")
    for n in [1023, 1024, 1_500_000, 2_000_000_000]:
        print(f"  {n} -> {format_bytes(n)}")

    print("\n=== format_uptime ===")
    for s in [0, 59, 3661, 90061]:
        print(f"  {s}с -> {format_uptime(s)}")

    print("\n=== progress_bar ===")
    for p in [0, 25, 50, 75, 100]:
        print(f"  {p}% -> {progress_bar(p)}")

    print("\n=== print_table ===")
    print_table(
        ["PID", "Имя", "CPU %", "RAM"],
        [[1234, "python", "12.5", "45.2 MB"],
         [5678, "chrome", "5.1",  "512.0 MB"]]
    )

    print("\n=== confirm ===")
    res = confirm("Продолжить тест?")
    print(f"  Ответ: {res}")
