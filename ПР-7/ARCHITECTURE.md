# ARCHITECTURE.md — Система «Кодекс Нитей»

## Обзор

Система «Кодекс Нитей» — магический движок на Python, реализующий все 4 принципа ООП.

## Структура проекта

```
codex_project/
├── src/
│   ├── threads.py      # Инкапсуляция: класс Thread и наследники
│   ├── spells.py       # Наследование + Полиморфизм: иерархия Spell
│   ├── artifacts.py    # Абстракция: Artifact, CrystalCore, RuneMatrix
│   ├── caster.py       # Интеграция: Caster + Protocol ArcaneInterface
│   └── main.py         # Демонстрационный сценарий
├── tests/
│   └── test_algorithms.py  # 80 тестов, coverage ≥ 90%
├── .github/workflows/ci.yml
├── requirements.txt
└── README.md
```

## Классы и принципы ООП

### 1. Инкапсуляция — `threads.py`

| Класс         | Поля                                          | Особенности                    |
|---------------|-----------------------------------------------|-------------------------------|
| `Thread`      | `__name`, `__frequency`, `__stability`        | @property + сеттеры с валидацией, `__add__` |
| `EnergyThread`| `power`                                       | Переопределяет `resonate()`   |
| `FormThread`  | `density`                                     | Переопределяет `resonate()`   |
| `TimeThread`  | `flow_rate`                                   | Переопределяет `resonate()`   |

### 2. Наследование — `spells.py`

```
Spell (ABC, abstract)
├── WeaveSpell          — создаёт магическую связь
│   └── LegendaryWeaveSpell  — усиленный вариант через super().cast()
├── CutSpell            — разрезает нити
├── BindSpell           — привязка с длительностью
└── CombinedSpell       — паттерн Composite
```

MRO для LegendaryWeaveSpell:
`LegendaryWeaveSpell → WeaveSpell → Spell → ABC → object`

### 3. Полиморфизм — `spells.py` + `caster.py`

- Все заклинания имеют метод `cast(caster, target)` — вызов единообразен
- `execute_all()` — чистый duck typing, без `isinstance()`
- Перегрузка операторов: `Thread.__add__`, `Spell.__gt__`

### 4. Абстракция — `artifacts.py` + `caster.py`

| Класс             | Роль                                      |
|-------------------|-------------------------------------------|
| `Artifact` (ABC)  | Интерфейс: скрывает детали активации     |
| `CrystalCore`     | Усиливает нить ×1.5                       |
| `RuneMatrix`      | Накапливает нити, суммирует энергию       |
| `ArcaneInterface` | `typing.Protocol` — структурная типизация |

## UML (текстовый вид)

```
Thread
  ├── EnergyThread
  ├── FormThread
  └── TimeThread

Spell (ABC)
  ├── WeaveSpell
  │     └── LegendaryWeaveSpell
  ├── CutSpell
  ├── BindSpell
  └── CombinedSpell

Artifact (ABC)
  ├── CrystalCore
  └── RuneMatrix

Caster ──uses──► Spell
Caster ──uses──► Artifact
```
