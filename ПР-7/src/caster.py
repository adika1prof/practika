"""
caster.py — Нитяр-Маг (Абстракция + интеграция всех принципов)
Демонстрирует: инкапсуляцию (__spell_book), абстракцию через Protocol,
               взаимодействие с артефактами и заклинаниями.
"""

from typing import Optional, List
from typing import Protocol, runtime_checkable

from src.artifacts import Artifact
from src.spells import Spell


@runtime_checkable
class ArcaneInterface(Protocol):
    """
    Протокол (structural subtyping): любой класс с методами cast() и describe()
    автоматически является реализацией — без явного наследования.
    """
    def cast(self, caster, target: str) -> str: ...
    def describe(self) -> str: ...


class Caster:
    """
    Нитяр — маг, умеющий изучать и применять заклинания.
    Инкапсуляция: __spell_book скрыт от прямого доступа снаружи.
    """

    def __init__(self, name: str, energy: float, artifact: Optional[Artifact] = None):
        self.name = name
        self.energy = energy
        self.artifact = artifact
        self.__spell_book: dict[str, Spell] = {}

    def learn(self, spell: Spell) -> None:
        """Изучить заклинание и добавить в книгу заклинаний."""
        self.__spell_book[spell.name] = spell
        print(f"📖 {self.name} изучил заклинание '{spell.name}'.")

    def forget(self, spell_name: str) -> None:
        """Забыть заклинание по имени."""
        if spell_name in self.__spell_book:
            del self.__spell_book[spell_name]
            print(f"🗑️ {self.name} забыл заклинание '{spell_name}'.")
        else:
            print(f"⚠️ Заклинание '{spell_name}' не найдено в книге {self.name}.")

    def cast(self, spell_name: str, target: str) -> str:
        """Применить заклинание из книги по имени."""
        if spell_name not in self.__spell_book:
            return f"❌ {self.name} не знает заклинания '{spell_name}'!"
        spell = self.__spell_book[spell_name]
        return spell.cast(self, target)

    def equip(self, artifact: Artifact) -> None:
        """Экипировать артефакт. Если уже экипирован — выводить предупреждение."""
        if self.artifact is not None:
            print(f"⚠️ {self.name} заменяет '{self.artifact.name}' на '{artifact.name}'!")
        self.artifact = artifact
        print(f"🔮 {self.name} экипирован: {artifact.name}")

    def get_spells(self) -> List[Spell]:
        """Вернуть список всех заклинаний из книги."""
        return list(self.__spell_book.values())

    def __len__(self) -> int:
        """Количество заклинаний в книге."""
        return len(self.__spell_book)

    def __repr__(self) -> str:
        return (f"Caster(name={self.name!r}, energy={self.energy}, "
                f"spells={len(self)}, artifact={self.artifact})")

    def __str__(self) -> str:
        artifact_info = str(self.artifact) if self.artifact else "нет"
        return (f"[Нитяр '{self.name}' | энергия={self.energy:.1f} "
                f"| заклинаний={len(self)} | артефакт={artifact_info}]")
