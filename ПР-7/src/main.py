"""
main.py — Демонстрационный сценарий «Кодекс Нитей»
Объединяет все модули и демонстрирует 4 принципа ООП в одном сценарии.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.threads import EnergyThread, FormThread, TimeThread
from src.spells import (
    WeaveSpell, CutSpell, BindSpell,
    LegendaryWeaveSpell, CombinedSpell, Rarity, execute_all
)
from src.artifacts import CrystalCore, RuneMatrix
from src.caster import Caster, ArcaneInterface


def separator(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def main():
    separator("⚡ КОДЕКС НИТЕЙ — Магический Движок v1.0")

    # ─── 1. СОЗДАНИЕ НИТЕЙ (Инкапсуляция) ───────────────────────────
    separator("1. Создание Нитей Реальности (Инкапсуляция)")

    energy_thread = EnergyThread("Нить-Молния", frequency=500.0, stability=0.9, power=2.0)
    form_thread   = FormThread("Нить-Камень", frequency=200.0, stability=0.95, density=5.0)
    time_thread   = TimeThread("Нить-Миг", frequency=750.0, stability=0.7, flow_rate=1.5)

    print(energy_thread)
    print(form_thread)
    print(time_thread)

    # Перегрузка оператора +
    combined_thread = energy_thread + form_thread
    print(f"\nОператор +: {energy_thread.name} + {form_thread.name}")
    print(f"  → Результат: {combined_thread}")

    # Резонанс нитей
    resonance = energy_thread.resonate(time_thread)
    print(f"\nРезонанс «Нить-Молния» × «Нить-Миг»: {resonance:.2f}")

    # Демонстрация валидации (инкапсуляция)
    print("\n[Валидация] Попытка установить frequency=-5:")
    try:
        energy_thread.frequency = -5
    except ValueError as e:
        print(f"  ✅ ValueError перехвачен: {e}")

    # ─── 2. СОЗДАНИЕ ЗАКЛИНАНИЙ (Наследование) ───────────────────────
    separator("2. Иерархия Заклинаний (Наследование)")

    weave    = WeaveSpell("Великое Плетение", cost=15, bond_strength=2.5)
    cut      = CutSpell("Разрыв Нити", cost=10, severity=0.4)
    bind     = BindSpell("Цепи Вечности", cost=20, duration=5, rarity=Rarity.RARE)
    legendary = LegendaryWeaveSpell("Апокалиптическое Плетение", cost=50, bond_strength=10, amplifier=3.0)
    combo    = CombinedSpell("Буря Нитей", [weave, cut])

    print("Описания заклинаний:")
    for spell in [weave, cut, bind, legendary, combo]:
        print(f"  • {spell.describe()}")

    # MRO
    print(f"\nMRO для LegendaryWeaveSpell:")
    for i, cls in enumerate(LegendaryWeaveSpell.__mro__):
        print(f"  {i}: {cls.__name__}")

    # ─── 3. СОЗДАНИЕ НИТЯРОВ И АРТЕФАКТОВ ────────────────────────────
    separator("3. Нитяры и Артефакты (Абстракция)")

    # Артефакты
    rune_matrix  = RuneMatrix("Матрица Архимага", capacity=3)
    crystal_core = CrystalCore("Кристалл Ученика")

    # Нитяры
    varn = Caster("Архимаг Варн", energy=200)
    sel  = Caster("Ученица Сел", energy=40)

    # Изучение заклинаний
    varn.learn(legendary)
    varn.learn(bind)
    varn.learn(combo)
    sel.learn(weave)
    sel.learn(cut)

    # Экипировка артефактов
    varn.equip(rune_matrix)
    sel.equip(crystal_core)

    # Проверка предупреждения при замене
    extra_crystal = CrystalCore("Запасной Кристалл")
    sel.equip(extra_crystal)  # ⚠️ должно показать предупреждение

    # Сохраняем нити в матрицу Варна
    rune_matrix.store(energy_thread)
    rune_matrix.store(form_thread)

    # ─── 4. ДУЭЛЬ (Полиморфизм + Duck Typing) ───────────────────────
    separator("4. ДУЭЛЬ: Варн vs Сел (Полиморфизм)")

    print(f"\nНачало дуэли:")
    print(f"  {varn}")
    print(f"  {sel}")

    print("\n-- Ход Архимага Варна --")
    print(varn.cast("Апокалиптическое Плетение", sel.name))
    print(varn.cast("Цепи Вечности", sel.name))
    print(varn.cast("Буря Нитей", sel.name))

    print("\n-- Ход Ученицы Сел --")
    print(sel.cast("Великое Плетение", varn.name))
    print(sel.cast("Разрыв Нити", varn.name))

    # Полиморфизм — вызываем cast() без isinstance()
    print("\n-- Duck Typing: execute_all() со смешанным списком --")
    mixed_spells = [weave, cut, bind, legendary, combo]
    # Создаём временного нитяра с достаточной энергией
    temp_caster = Caster("Демон-Тест", energy=999)
    execute_all(mixed_spells, temp_caster, "Цель-X")

    # Проверка ArcaneInterface (Protocol)
    print("\n-- Проверка ArcaneInterface (Protocol / Абстракция) --")
    for spell in [weave, cut, legendary, combo]:
        is_arcane = isinstance(spell, ArcaneInterface)
        print(f"  {spell.name!r} реализует ArcaneInterface: {is_arcane}")

    # Перегрузка > (полиморфизм операторов)
    print(f"\nlegendary > weave: {legendary > weave}")
    print(f"weave > bind: {weave > bind}")

    # ─── 5. ИТОГОВЫЙ ОТЧЁТ ───────────────────────────────────────────
    separator("5. ИТОГОВЫЙ ОТЧЁТ")

    for caster in [varn, sel]:
        artifact_info = str(caster.artifact) if caster.artifact else "нет"
        print(f"\n  Нитяр: {caster.name}")
        print(f"    Осталось энергии : {caster.energy:.1f}")
        print(f"    Заклинаний (len) : {len(caster)}")
        print(f"    Артефакт         : {artifact_info}")
        if caster.artifact:
            act_result = caster.artifact.activate(energy_thread)
            print(f"    Активация арт.   : {act_result:.2f}")

    print(f"\n{'='*60}")
    print("  ✅ Движок «Кодекс Нитей» успешно отработан!")
    print('='*60)


if __name__ == "__main__":
    main()
