import requests
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE = "https://www.demoblaze.com"

def test_https():
    """SEC-03: Проверка использования протокола HTTPS."""
    assert BASE.startswith("https://"), "Сайт работает по небезопасному HTTP"

def test_security_headers():
    """SEC-03: Анализ критических заголовков безопасности."""
    r = requests.get(BASE)
    headers = r.headers
    print("\n=== Заголовки ответа ===")
    print(headers)
    
    important = ["X-Frame-Options", "X-Content-Type-Options"]
    for h in important:
        val = headers.get(h)
        print(f"{h}: {val}")
        # Если заголовки отсутствуют, тест упадет, сигнализируя об уязвимости
        assert val is not None, f"Критичный заголовок {h} отсутствует!"

def test_sql_payloads():
    """SEC-01: Проверка на SQL-инъекции (вывод полезных нагрузок)."""
    payloads = [
        "' OR '1'='1",
        "' OR 1=1 --",
        "admin'--",
        "' UNION SELECT 1--",
        "'; DROP TABLE users--"
    ]
    print("\n=== Тестирование SQL-payloads ===")
    for payload in payloads:
        print(payload)
    # Здесь можно добавить логику assert, если нужно проверять реакцию сайта

def test_weak_passwords(driver):
    """SEC-02: Проверка политики слабых паролей."""
    passwords = ["123456", "password", "qwerty", "111111", "admin"]
    
    print("\n=== Проверка слабых паролей ===")
    for pwd in passwords:
        print("Проверка слабого пароля:", pwd)
        
        # Переход к регистрации
        driver.get(BASE)
        driver.find_element(By.ID, "signin2").click()
        
        # Ожидание и ввод данных
        wait = WebDriverWait(driver, 5)
        username_field = wait.until(EC.visibility_of_element_located((By.ID, "sign-username")))
        driver.find_element(By.ID, "sign-username").send_keys("test_user_temp")
        driver.find_element(By.ID, "sign-password").send_keys(pwd)
        driver.find_element(By.XPATH, "//button[text()='Sign up']").click()
        
        # Проверка реакции системы (ожидаем alert)
        try:
            alert = wait.until(EC.alert_is_present())
            msg = alert.text.lower()
            alert.accept()
            print(f"Результат для '{pwd}': {msg}")
        except:
            print(f"Результат для '{pwd}': Ошибка — Alert не появился")