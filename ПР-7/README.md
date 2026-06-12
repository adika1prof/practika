# Кодекс Нитей — Магическая система на Python

Комплексное практическое задание: ООП · Автотестирование · CI/CD

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Запуск демонстрации (Часть 1)

```bash
python src/main.py
```

## Запуск тестов (Часть 2)

```bash
# Запуск тестов
pytest tests/ -v

# С покрытием кода
coverage run -m pytest tests/
coverage report -m

# HTML-отчёт о тестировании
pytest --html=report.html --self-contained-html
```

## Структура проекта

```
codex_project/
├── src/
│   ├── threads.py       # Инкапсуляция
│   ├── spells.py        # Наследование + Полиморфизм
│   ├── artifacts.py     # Абстракция
│   ├── caster.py        # Интеграция всех принципов
│   └── main.py          # Демонстрационный сценарий
├── tests/
│   └── test_algorithms.py  # 80 тестов, coverage 99%
├── .github/workflows/ci.yml
├── ARCHITECTURE.md
├── requirements.txt
└── README.md
```

## CI/CD

GitHub Actions запускает тесты автоматически при каждом push в main.
Конфигурация: `.github/workflows/ci.yml`
