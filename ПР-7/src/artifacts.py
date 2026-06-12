"""
artifacts.py — Артефакты-Исполнители (Абстракция)
Принцип ООП: Абстракция — скрытие деталей реализации за интерфейсом Artifact
"""

from abc import ABC, abstractmethod
from typing import List
from src.threads import Thread


class Artifact(ABC):
    """Абстрактный класс Артефакта. Скрывает внутреннюю реализацию."""

    def __init__(self, name: str, durability: int = 100):
        self.name = name
        self.__durability = durability

    @property
    def durability(self) -> int:
        return self.__durability

    def _reduce_durability(self, amount: int = 2):
        self.__durability = max(0, self.__durability - amount)

    @abstractmethod
    def activate(self, thread: Thread) -> float:
        """Активировать артефакт с нитью — возвращает усиленную энергию."""
        ...

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, durability={self.__durability})"

    def __str__(self) -> str:
        return f"[Артефакт '{self.name}' | прочность={self.__durability}]"


class CrystalCore(Artifact):
    """
    Кристальное Ядро — усиливает резонанс нити на коэффициент 1.5.
    Каждая активация снижает прочность на 2.
    """

    AMPLIFIER = 1.5

    def __init__(self, name: str = "Кристальное Ядро", durability: int = 100):
        super().__init__(name, durability)

    def activate(self, thread: Thread) -> float:
        if self.durability == 0:
            raise RuntimeError(f"Артефакт '{self.name}' сломан!")
        result = thread.frequency * thread.stability * self.AMPLIFIER
        self._reduce_durability(2)
        return result

    def __str__(self) -> str:
        return super().__str__() + f" [Усилитель ×{self.AMPLIFIER}]"


class RuneMatrix(Artifact):
    """
    Рунная Матрица — накапливает нити и суммирует их энергию при активации.
    """

    def __init__(self, name: str = "Рунная Матрица", capacity: int = 5, durability: int = 150):
        super().__init__(name, durability)
        self.capacity = capacity
        self._stored_threads: List[Thread] = []

    def store(self, thread: Thread) -> bool:
        """Сохранить нить в матрицу. Возвращает True при успехе."""
        if len(self._stored_threads) >= self.capacity:
            print(f"⚠️ Матрица '{self.name}' заполнена ({self.capacity} нитей)!")
            return False
        self._stored_threads.append(thread)
        print(f"📥 Нить '{thread.name}' сохранена в '{self.name}'.")
        return True

    def activate(self, thread: Thread) -> float:
        """Суммирует энергию всех сохранённых нитей + текущей нити."""
        if self.durability == 0:
            raise RuntimeError(f"Артефакт '{self.name}' сломан!")
        total = thread.frequency * thread.stability
        for t in self._stored_threads:
            total += t.frequency * t.stability
        self._reduce_durability(2)
        return total

    def __str__(self) -> str:
        return (super().__str__() +
                f" [Матрица: {len(self._stored_threads)}/{self.capacity} нитей]")
