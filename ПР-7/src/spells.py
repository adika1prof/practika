"""
spells.py — Иерархия Заклинаний (Наследование + Полиморфизм)
Принцип ООП: Наследование — все заклинания наследуют абстрактный Spell
             Полиморфизм — метод cast() уникален для каждого, но вызывается единообразно
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import List


class Rarity(Enum):
    COMMON = "Обычное"
    RARE = "Редкое"
    LEGENDARY = "Легендарное"


class Spell(ABC):
    """Абстрактный базовый класс всех заклинаний."""

    def __init__(self, name: str, cost: float, rarity: Rarity = Rarity.COMMON):
        self.name = name
        self.cost = cost
        self.rarity = rarity

    @abstractmethod
    def cast(self, caster, target: str) -> str:
        """Применить заклинание."""
        ...

    @abstractmethod
    def describe(self) -> str:
        """Описание заклинания."""
        ...

    def __gt__(self, other: "Spell") -> bool:
        """Перегрузка >: сравнение по редкости."""
        order = [Rarity.COMMON, Rarity.RARE, Rarity.LEGENDARY]
        return order.index(self.rarity) > order.index(other.rarity)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, rarity={self.rarity.value})"


class WeaveSpell(Spell):
    """Заклинание Плетения — создаёт связь между объектами."""

    def __init__(self, name: str, cost: float, rarity: Rarity = Rarity.COMMON, bond_strength: float = 1.0):
        super().__init__(name, cost, rarity)
        self.bond_strength = bond_strength

    def cast(self, caster, target: str) -> str:
        if caster.energy < self.cost:
            return f"❌ {caster.name} не хватает энергии для '{self.name}'!"
        caster.energy -= self.cost
        return (f"🌀 {caster.name} сплетает нить к '{target}' заклинанием '{self.name}' "
                f"[сила связи={self.bond_strength:.1f}] (энергия -{self.cost})")

    def describe(self) -> str:
        return f"Плетение '{self.name}': создаёт магическую связь силой {self.bond_strength}. Стоимость: {self.cost}."


class CutSpell(Spell):
    """Заклинание Разреза — снижает стабильность цели."""

    def __init__(self, name: str, cost: float, severity: float = 0.2, rarity: Rarity = Rarity.COMMON):
        super().__init__(name, cost, rarity)
        self.severity = severity

    def cast(self, caster, target: str) -> str:
        if caster.energy < self.cost:
            return f"❌ {caster.name} не хватает энергии для '{self.name}'!"
        caster.energy -= self.cost
        return (f"✂️ {caster.name} разрезает нити '{target}' заклинанием '{self.name}' "
                f"[серьёзность={self.severity:.2f}] (энергия -{self.cost})")

    def describe(self) -> str:
        return f"Разрез '{self.name}': снижает стабильность цели на {self.severity}. Стоимость: {self.cost}."


class BindSpell(Spell):
    """Заклинание Привязки — создаёт постоянный эффект на цели."""

    def __init__(self, name: str, cost: float, duration: int = 3, rarity: Rarity = Rarity.RARE):
        super().__init__(name, cost, rarity)
        self.duration = duration

    def cast(self, caster, target: str) -> str:
        if caster.energy < self.cost:
            return f"❌ {caster.name} не хватает энергии для '{self.name}'!"
        caster.energy -= self.cost
        return (f"🔗 {caster.name} привязывает '{target}' заклинанием '{self.name}' "
                f"[длительность={self.duration} ходов] (энергия -{self.cost})")

    def describe(self) -> str:
        return f"Привязка '{self.name}': постоянный эффект на {self.duration} ходов. Стоимость: {self.cost}."


class LegendaryWeaveSpell(WeaveSpell):
    """
    Легендарное Плетение — усиленный WeaveSpell.
    MRO: LegendaryWeaveSpell -> WeaveSpell -> Spell -> ABC -> object
    super().cast() вызывает логику WeaveSpell, затем добавляет усиление.
    """

    def __init__(self, name: str, cost: float, bond_strength: float = 3.0, amplifier: float = 2.0):
        super().__init__(name, cost, Rarity.LEGENDARY, bond_strength)
        self.amplifier = amplifier

    def cast(self, caster, target: str) -> str:
        base_result = super().cast(caster, target)
        if "❌" in base_result:
            return base_result
        return base_result + f"\n   ✨ ЛЕГЕНДАРНОЕ усиление ×{self.amplifier}!"

    def describe(self) -> str:
        return (f"⭐ {super().describe()} "
                f"Усилено в {self.amplifier}x раз!")


class CombinedSpell(Spell):
    """
    Комбинированное заклинание (паттерн Composite).
    Принимает список заклинаний и применяет все в одном cast().
    """

    def __init__(self, name: str, spells: List[Spell]):
        total_cost = sum(s.cost for s in spells)
        rarities = [s.rarity for s in spells]
        rarity = Rarity.LEGENDARY if Rarity.LEGENDARY in rarities else (
            Rarity.RARE if Rarity.RARE in rarities else Rarity.COMMON
        )
        super().__init__(name, total_cost, rarity)
        self._spells = spells

    def cast(self, caster, target: str) -> str:
        results = [f"💠 КОМБО '{self.name}' ({len(self._spells)} заклинаний):"]
        for spell in self._spells:
            results.append("  → " + spell.cast(caster, target))
        return "\n".join(results)

    def describe(self) -> str:
        inner = ", ".join(s.name for s in self._spells)
        return f"Комбо '{self.name}': [{inner}]. Суммарная стоимость: {self.cost}."


def execute_all(spells: List[Spell], caster, target: str) -> None:
    """
    Демонстрация duck typing — вызываем cast() у любого объекта из списка
    без проверки isinstance(). Достаточно, чтобы метод существовал.
    """
    for spell in spells:
        print(spell.cast(caster, target))


# MRO демонстрация (выводится при импорте модуля в main.py)
# LegendaryWeaveSpell.__mro__:
# [LegendaryWeaveSpell, WeaveSpell, Spell, ABC, object]
# Python идёт слева направо, поэтому super() в LegendaryWeaveSpell
# находит WeaveSpell, а super() внутри WeaveSpell находит Spell.
