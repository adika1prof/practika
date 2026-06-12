"""
threads.py — Нити Реальности (Инкапсуляция)
Принцип ООП: Инкапсуляция — приватные поля с валидацией через @property
"""

import logging

logging.basicConfig(
    filename='error.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


class Thread:
    """Базовый класс Нити Реальности. Демонстрирует инкапсуляцию."""

    def __init__(self, name: str, frequency: float, stability: float):
        self.__name = name
        self.frequency = frequency    # используем сеттер с валидацией
        self.stability = stability

    @property
    def name(self) -> str:
        return self.__name

    @property
    def frequency(self) -> float:
        return self.__frequency

    @frequency.setter
    def frequency(self, value: float):
        if not (0.1 <= value <= 999.9):
            msg = f"Frequency {value} out of range [0.1, 999.9]"
            logging.error(msg)
            raise ValueError(msg)
        self.__frequency = value

    @property
    def stability(self) -> float:
        return self.__stability

    @stability.setter
    def stability(self, value: float):
        if not (0.0 <= value <= 1.0):
            msg = f"Stability {value} out of range [0.0, 1.0]"
            logging.error(msg)
            raise ValueError(msg)
        self.__stability = value

    def resonate(self, other: "Thread") -> float:
        """Взаимодействие двух нитей — возвращает суммарную энергию."""
        return (self.__frequency + other.frequency) * (self.__stability + other.stability) / 2

    def __add__(self, other: "Thread") -> "Thread":
        """Перегрузка + : создаёт новую нить с усреднёнными параметрами."""
        new_freq = min((self.__frequency + other.frequency) / 2, 999.9)
        new_stab = min((self.__stability + other.stability) / 2, 1.0)
        return Thread(f"{self.__name}+{other.name}", new_freq, new_stab)

    def __repr__(self) -> str:
        return (f"Thread(name={self.__name!r}, "
                f"frequency={self.__frequency}, stability={self.__stability})")

    def __str__(self) -> str:
        return (f"[Нить '{self.__name}' | частота={self.__frequency:.1f} "
                f"| стабильность={self.__stability:.2f}]")


class EnergyThread(Thread):
    """Нить Энергии — добавляет поле мощности."""

    def __init__(self, name: str, frequency: float, stability: float, power: float = 1.0):
        super().__init__(name, frequency, stability)
        self.power = power

    def resonate(self, other: Thread) -> float:
        base = super().resonate(other)
        return base * self.power

    def __str__(self) -> str:
        return super().__str__() + f" [Энергия×{self.power}]"


class FormThread(Thread):
    """Нить Формы — добавляет поле плотности."""

    def __init__(self, name: str, frequency: float, stability: float, density: float = 1.0):
        super().__init__(name, frequency, stability)
        self.density = density

    def resonate(self, other: Thread) -> float:
        base = super().resonate(other)
        return base + self.density * 10

    def __str__(self) -> str:
        return super().__str__() + f" [Форма плотность={self.density}]"


class TimeThread(Thread):
    """Нить Времени — добавляет поле скорости течения."""

    def __init__(self, name: str, frequency: float, stability: float, flow_rate: float = 1.0):
        super().__init__(name, frequency, stability)
        self.flow_rate = flow_rate

    def resonate(self, other: Thread) -> float:
        base = super().resonate(other)
        return base * self.flow_rate * 0.8

    def __str__(self) -> str:
        return super().__str__() + f" [Время поток={self.flow_rate}]"
