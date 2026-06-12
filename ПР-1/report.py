from storage import load_users, load_transactions

TYPE_LABELS = {
    "deposit": "Пополнение",
    "withdraw": "Снятие",
    "transfer_in": "Перевод вх.",
    "transfer_out": "Перевод исх.",
}

SEPARATOR = "=" * 57
INNER_SEP = "-" * 57


def show_report(username: str) -> None:
    users = load_users()
    balance = users[username]["balance"]
    transactions = load_transactions(username)
    last_10 = transactions[-10:]

    print(f"\n{SEPARATOR}")
    print(f"  Пользователь: {username}")
    print(f"  Баланс:       {balance:.2f} ₸")
    print(SEPARATOR)

    if not last_10:
        print("  Нет транзакций.")
        print(SEPARATOR)
        return

    # Header
    col_date = "Дата"
    col_type = "Тип"
    col_amount = "Сумма"
    col_note = "Примечание"
    print(
        f"{'Дата':<22} {'Тип':<16} {'Сумма':>8}  {'Примечание'}"
    )
    print(INNER_SEP)

    for tx in last_10:
        label = TYPE_LABELS.get(tx["type"], tx["type"])
        note = tx.get("note", "")
        print(
            f"{tx['date']:<22} {label:<16} {tx['amount']:>8.2f}  {note}"
        )

    print(SEPARATOR)