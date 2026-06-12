import hashlib
import re
from storage import load_users, save_users

MAX_FAILED_ATTEMPTS = 3


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def check_password(input_password: str, stored_hash: str) -> bool:
    return hash_password(input_password) == stored_hash


def _validate_login(login: str) -> str | None:
    """Returns error message or None if valid."""
    if len(login) < 3:
        return "Логин должен содержать не менее 3 символов."
    if not re.fullmatch(r"[a-zA-Z0-9]+", login):
        return "Логин может содержать только латинские буквы и цифры."
    return None


def _validate_password(password: str) -> str | None:
    if len(password) < 6:
        return "Пароль должен содержать не менее 6 символов."
    return None


def register() -> None:
    print("\n--- Регистрация ---")
    users = load_users()

    login = input("Введите логин: ").strip()
    err = _validate_login(login)
    if err:
        print(f"Ошибка: {err}")
        return

    if login in users:
        print("Ошибка: такой логин уже занят.")
        return

    password = input("Введите пароль: ").strip()
    err = _validate_password(password)
    if err:
        print(f"Ошибка: {err}")
        return

    users[login] = {
        "password_hash": hash_password(password),
        "balance": 0.0,
        "blocked": False,
        "failed_attempts": 0,
    }
    save_users(users)
    print(f"Пользователь «{login}» успешно зарегистрирован!")


def login() -> str | None:
    """Returns username on success, None on failure."""
    print("\n--- Вход ---")
    users = load_users()

    login_input = input("Логин: ").strip()
    if login_input not in users:
        print("Ошибка: пользователь не найден.")
        return None

    user = users[login_input]

    if user["blocked"]:
        print("Аккаунт заблокирован. Вход невозможен.")
        return None

    password = input("Пароль: ").strip()

    if check_password(password, user["password_hash"]):
        user["failed_attempts"] = 0
        save_users(users)
        print(f"Добро пожаловать, {login_input}!")
        return login_input
    else:
        user["failed_attempts"] += 1
        remaining = MAX_FAILED_ATTEMPTS - user["failed_attempts"]
        if remaining <= 0:
            user["blocked"] = True
            save_users(users)
            print("Неверный пароль. Аккаунт заблокирован после превышения лимита попыток.")
        else:
            save_users(users)
            print(f"Неверный пароль. Осталось попыток: {remaining}.")
        return None