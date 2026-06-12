from datetime import datetime
from storage import load_users, save_users, append_transaction


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _get_amount(prompt: str) -> float | None:
    raw = input(prompt).strip()
    try:
        amount = float(raw)
    except ValueError:
        print("Ошибка: введите числовое значение.")
        return None
    if amount <= 0:
        print("Ошибка: сумма должна быть больше нуля.")
        return None
    return amount


def deposit(username: str) -> None:
    print("\n--- Пополнение счёта ---")
    amount = _get_amount("Сумма пополнения: ")
    if amount is None:
        return

    users = load_users()
    users[username]["balance"] += amount
    save_users(users)

    append_transaction(username, {
        "type": "deposit",
        "amount": amount,
        "date": _now(),
        "note": "",
    })
    print(f"Счёт пополнен на {amount:.2f}. Новый баланс: {users[username]['balance']:.2f} ₸")


def withdraw(username: str) -> None:
    print("\n--- Снятие средств ---")
    amount = _get_amount("Сумма снятия: ")
    if amount is None:
        return

    users = load_users()
    balance = users[username]["balance"]

    if amount > balance:
        print(f"Ошибка: недостаточно средств. Текущий баланс: {balance:.2f} ₸")
        return

    users[username]["balance"] -= amount
    save_users(users)

    append_transaction(username, {
        "type": "withdraw",
        "amount": amount,
        "date": _now(),
        "note": "",
    })
    print(f"Снято {amount:.2f}. Новый баланс: {users[username]['balance']:.2f} ₸")


def transfer(username: str) -> None:
    print("\n--- Перевод ---")
    recipient = input("Логин получателя: ").strip()

    if recipient == username:
        print("Ошибка: нельзя переводить самому себе.")
        return

    users = load_users()

    if recipient not in users:
        print("Ошибка: пользователь-получатель не найден.")
        return

    amount = _get_amount("Сумма перевода: ")
    if amount is None:
        return

    sender_balance = users[username]["balance"]
    if amount > sender_balance:
        print(f"Ошибка: недостаточно средств. Текущий баланс: {sender_balance:.2f} ₸")
        return

    # Atomic update
    users[username]["balance"] -= amount
    users[recipient]["balance"] += amount
    save_users(users)

    timestamp = _now()
    append_transaction(username, {
        "type": "transfer_out",
        "amount": amount,
        "date": timestamp,
        "note": f"→ {recipient}",
    })
    append_transaction(recipient, {
        "type": "transfer_in",
        "amount": amount,
        "date": timestamp,
        "note": f"← {username}",
    })

    print(f"Переведено {amount:.2f} пользователю «{recipient}». Новый баланс: {users[username]['balance']:.2f} ₸")