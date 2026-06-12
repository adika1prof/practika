"""
tests/test_algorithms.py — Автотестирование модулей «Кодекс Нитей»
Coverage target: ≥ 90%
Использует: pytest, unittest.mock, logging
"""

import sys
import os
import logging
import pytest
from unittest.mock import patch, MagicMock, call

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.threads import Thread, EnergyThread, FormThread, TimeThread
from src.spells import (
    Spell, WeaveSpell, CutSpell, BindSpell,
    LegendaryWeaveSpell, CombinedSpell, Rarity, execute_all
)
from src.artifacts import Artifact, CrystalCore, RuneMatrix
from src.caster import Caster, ArcaneInterface


# ══════════════════════════════════════════════════════════════
#  FIXTURES
# ══════════════════════════════════════════════════════════════

@pytest.fixture
def basic_thread():
<<<<<<< HEAD
    return Thread("Тест-Нить", frequency=100.0, stability=0.5)
=======
    return Thread("Тест-Нить", frequency=9999.0, stability=0.5)
>>>>>>> 01b3ce051dc2186111ac6e87673d385cb71de05f

@pytest.fixture
def energy_thread():
    return EnergyThread("Энергия", frequency=300.0, stability=0.8, power=2.0)

@pytest.fixture
def form_thread():
    return FormThread("Форма", frequency=200.0, stability=0.9, density=3.0)

@pytest.fixture
def time_thread():
    return TimeThread("Время", frequency=400.0, stability=0.6, flow_rate=1.5)

@pytest.fixture
def weave_spell():
    return WeaveSpell("Плетение-1", cost=10, bond_strength=1.5)

@pytest.fixture
def cut_spell():
    return CutSpell("Разрез-1", cost=5, severity=0.3)

@pytest.fixture
def bind_spell():
    return BindSpell("Привязка-1", cost=15, duration=3)

@pytest.fixture
def legendary_spell():
    return LegendaryWeaveSpell("Легенда-1", cost=30, bond_strength=5.0, amplifier=2.0)

@pytest.fixture
def caster_with_energy():
    return Caster("Тест-Маг", energy=100.0)

@pytest.fixture
def poor_caster():
    return Caster("Бедный-Маг", energy=1.0)

@pytest.fixture
def crystal():
    return CrystalCore("Тест-Кристалл", durability=50)

@pytest.fixture
def matrix():
    return RuneMatrix("Тест-Матрица", capacity=3, durability=100)


# ══════════════════════════════════════════════════════════════
#  ЧАСТЬ 1: Thread — Инкапсуляция
# ══════════════════════════════════════════════════════════════

class TestThread:
    def test_valid_creation(self, basic_thread):
        assert basic_thread.name == "Тест-Нить"
        assert basic_thread.frequency == 100.0
        assert basic_thread.stability == 0.5

    def test_frequency_boundary_min(self):
        t = Thread("t", frequency=0.1, stability=0.5)
        assert t.frequency == 0.1

    def test_frequency_boundary_max(self):
        t = Thread("t", frequency=999.9, stability=0.5)
        assert t.frequency == 999.9

    def test_frequency_too_low_raises(self):
        with pytest.raises(ValueError):
            Thread("t", frequency=0.0, stability=0.5)

    def test_frequency_negative_raises(self):
        with pytest.raises(ValueError):
            Thread("t", frequency=-10, stability=0.5)

    def test_frequency_too_high_raises(self):
        with pytest.raises(ValueError):
            Thread("t", frequency=1000.0, stability=0.5)

    def test_stability_boundary_min(self):
        t = Thread("t", frequency=10.0, stability=0.0)
        assert t.stability == 0.0

    def test_stability_boundary_max(self):
        t = Thread("t", frequency=10.0, stability=1.0)
        assert t.stability == 1.0

    def test_stability_negative_raises(self):
        with pytest.raises(ValueError):
            Thread("t", frequency=10.0, stability=-0.1)

    def test_stability_over_one_raises(self):
        with pytest.raises(ValueError):
            Thread("t", frequency=10.0, stability=1.1)

    def test_setter_validation(self, basic_thread):
        with pytest.raises(ValueError):
            basic_thread.frequency = -5

    def test_setter_valid(self, basic_thread):
        basic_thread.frequency = 500.0
        assert basic_thread.frequency == 500.0

    def test_resonate_returns_float(self, basic_thread):
        other = Thread("other", frequency=200.0, stability=0.8)
        result = basic_thread.resonate(other)
        assert isinstance(result, float)
        assert result > 0

    def test_add_operator(self, basic_thread):
        other = Thread("other", frequency=200.0, stability=0.8)
        combined = basic_thread + other
        assert isinstance(combined, Thread)
        assert combined.frequency == pytest.approx((100.0 + 200.0) / 2)

    def test_str_representation(self, basic_thread):
        s = str(basic_thread)
        assert "Тест-Нить" in s
        assert "100.0" in s

    def test_repr(self, basic_thread):
        r = repr(basic_thread)
        assert "Thread" in r
        assert "Тест-Нить" in r

    def test_name_is_read_only_via_property(self, basic_thread):
        assert basic_thread.name == "Тест-Нить"


class TestEnergyThread:
    def test_creation(self, energy_thread):
        assert energy_thread.power == 2.0

    def test_resonate_multiplied_by_power(self, energy_thread, basic_thread):
        base = Thread.resonate(energy_thread, basic_thread)
        result = energy_thread.resonate(basic_thread)
        assert result == pytest.approx(base * energy_thread.power)

    def test_str_contains_energy(self, energy_thread):
        assert "Энергия" in str(energy_thread)


class TestFormThread:
    def test_creation(self, form_thread):
        assert form_thread.density == 3.0

    def test_resonate_adds_density(self, form_thread, basic_thread):
        result = form_thread.resonate(basic_thread)
        assert result > 0

    def test_str_contains_form(self, form_thread):
        assert "Форма" in str(form_thread)


class TestTimeThread:
    def test_creation(self, time_thread):
        assert time_thread.flow_rate == 1.5

    def test_resonate(self, time_thread, basic_thread):
        result = time_thread.resonate(basic_thread)
        assert result > 0

    def test_str_contains_time(self, time_thread):
        assert "Время" in str(time_thread)


# ══════════════════════════════════════════════════════════════
#  ЧАСТЬ 2: Spells — Наследование и Полиморфизм
# ══════════════════════════════════════════════════════════════

class TestWeaveSpell:
    def test_cast_reduces_energy(self, weave_spell, caster_with_energy):
        before = caster_with_energy.energy
        weave_spell.cast(caster_with_energy, "Цель")
        assert caster_with_energy.energy == before - weave_spell.cost

    def test_cast_insufficient_energy(self, weave_spell, poor_caster):
        result = weave_spell.cast(poor_caster, "Цель")
        assert "❌" in result

    def test_describe_returns_string(self, weave_spell):
        d = weave_spell.describe()
        assert isinstance(d, str)
        assert "Плетение" in d

    def test_rarity_default_common(self, weave_spell):
        assert weave_spell.rarity == Rarity.COMMON


class TestCutSpell:
    def test_cast_success(self, cut_spell, caster_with_energy):
        result = cut_spell.cast(caster_with_energy, "Цель")
        assert "✂️" in result

    def test_cast_no_energy(self, cut_spell, poor_caster):
        result = cut_spell.cast(poor_caster, "Цель")
        assert "❌" in result

    def test_describe(self, cut_spell):
        assert "стабильность" in cut_spell.describe()


class TestBindSpell:
    def test_cast_success(self, bind_spell, caster_with_energy):
        result = bind_spell.cast(caster_with_energy, "Цель")
        assert "🔗" in result

    def test_cast_no_energy(self, bind_spell, poor_caster):
        result = bind_spell.cast(poor_caster, "Цель")
        assert "❌" in result

    def test_rarity_default_rare(self, bind_spell):
        assert bind_spell.rarity == Rarity.RARE


class TestLegendaryWeaveSpell:
    def test_cast_has_legendary_marker(self, legendary_spell, caster_with_energy):
        result = legendary_spell.cast(caster_with_energy, "Цель")
        assert "ЛЕГЕНДАРНОЕ" in result

    def test_cast_inherits_from_weave(self, legendary_spell):
        assert isinstance(legendary_spell, WeaveSpell)

    def test_rarity_legendary(self, legendary_spell):
        assert legendary_spell.rarity == Rarity.LEGENDARY

    def test_mro_order(self):
        mro = LegendaryWeaveSpell.__mro__
        names = [c.__name__ for c in mro]
        assert names.index("LegendaryWeaveSpell") < names.index("WeaveSpell")
        assert names.index("WeaveSpell") < names.index("Spell")

    def test_no_energy_propagates(self, legendary_spell, poor_caster):
        result = legendary_spell.cast(poor_caster, "Цель")
        assert "❌" in result


class TestCombinedSpell:
    def test_cast_applies_all_spells(self, weave_spell, cut_spell, caster_with_energy):
        combo = CombinedSpell("Комбо", [weave_spell, cut_spell])
        before = caster_with_energy.energy
        result = combo.cast(caster_with_energy, "Цель")
        assert "КОМБО" in result
        assert caster_with_energy.energy < before

    def test_total_cost(self, weave_spell, cut_spell):
        combo = CombinedSpell("Комбо", [weave_spell, cut_spell])
        assert combo.cost == weave_spell.cost + cut_spell.cost

    def test_describe(self, weave_spell, cut_spell):
        combo = CombinedSpell("Комбо", [weave_spell, cut_spell])
        d = combo.describe()
        assert "Комбо" in d


class TestSpellOperators:
    def test_legendary_gt_common(self, legendary_spell, weave_spell):
        assert legendary_spell > weave_spell

    def test_common_not_gt_legendary(self, weave_spell, legendary_spell):
        assert not (weave_spell > legendary_spell)

    def test_repr(self, weave_spell):
        r = repr(weave_spell)
        assert "WeaveSpell" in r


class TestExecuteAll:
    def test_execute_all_calls_each_cast(self, weave_spell, cut_spell, caster_with_energy):
        before = caster_with_energy.energy
        execute_all([weave_spell, cut_spell], caster_with_energy, "Цель")
        assert caster_with_energy.energy < before


# ══════════════════════════════════════════════════════════════
#  ЧАСТЬ 3: Artifacts — Абстракция
# ══════════════════════════════════════════════════════════════

class TestCrystalCore:
    def test_activate_returns_float(self, crystal, basic_thread):
        result = crystal.activate(basic_thread)
        assert isinstance(result, float)

    def test_activate_reduces_durability(self, crystal, basic_thread):
        before = crystal.durability
        crystal.activate(basic_thread)
        assert crystal.durability == before - 2

    def test_activate_amplifies(self, crystal, basic_thread):
        result = crystal.activate(basic_thread)
        expected = basic_thread.frequency * basic_thread.stability * 1.5
        assert result == pytest.approx(expected)

    def test_broken_artifact_raises(self, basic_thread):
        broken = CrystalCore("Broken", durability=0)
        with pytest.raises(RuntimeError):
            broken.activate(basic_thread)

    def test_str_contains_amplifier(self, crystal):
        assert "1.5" in str(crystal)


class TestRuneMatrix:
    def test_store_thread(self, matrix, basic_thread):
        result = matrix.store(basic_thread)
        assert result is True

    def test_store_over_capacity(self, basic_thread):
        m = RuneMatrix("small", capacity=1)
        m.store(basic_thread)
        other = Thread("other", 50.0, 0.5)
        result = m.store(other)
        assert result is False

    def test_activate_sums_energy(self, matrix, basic_thread):
        matrix.store(basic_thread)
        result = matrix.activate(basic_thread)
        assert result > 0

    def test_activate_reduces_durability(self, matrix, basic_thread):
        before = matrix.durability
        matrix.activate(basic_thread)
        assert matrix.durability == before - 2

    def test_broken_raises(self, basic_thread):
        broken = RuneMatrix("broken", durability=0)
        with pytest.raises(RuntimeError):
            broken.activate(basic_thread)

    def test_str_shows_stored_count(self, matrix, basic_thread):
        matrix.store(basic_thread)
        assert "1/3" in str(matrix)


# ══════════════════════════════════════════════════════════════
#  ЧАСТЬ 4: Caster — интеграция
# ══════════════════════════════════════════════════════════════

class TestCaster:
    def test_learn_spell(self, caster_with_energy, weave_spell):
        caster_with_energy.learn(weave_spell)
        assert len(caster_with_energy) == 1

    def test_forget_spell(self, caster_with_energy, weave_spell):
        caster_with_energy.learn(weave_spell)
        caster_with_energy.forget(weave_spell.name)
        assert len(caster_with_energy) == 0

    def test_forget_nonexistent(self, caster_with_energy, capsys):
        caster_with_energy.forget("НесуществующееЗаклинание")
        captured = capsys.readouterr()
        assert "не найдено" in captured.out

    def test_cast_known_spell(self, caster_with_energy, weave_spell):
        caster_with_energy.learn(weave_spell)
        result = caster_with_energy.cast(weave_spell.name, "Цель")
        assert isinstance(result, str)

    def test_cast_unknown_spell(self, caster_with_energy):
        result = caster_with_energy.cast("НетТакого", "Цель")
        assert "❌" in result

    def test_equip_artifact(self, caster_with_energy, crystal):
        caster_with_energy.equip(crystal)
        assert caster_with_energy.artifact is crystal

    def test_equip_replacement_warning(self, caster_with_energy, crystal, matrix, capsys):
        caster_with_energy.equip(crystal)
        caster_with_energy.equip(matrix)
        captured = capsys.readouterr()
        assert "заменяет" in captured.out

    def test_len_counts_spells(self, caster_with_energy, weave_spell, cut_spell):
        caster_with_energy.learn(weave_spell)
        caster_with_energy.learn(cut_spell)
        assert len(caster_with_energy) == 2

    def test_str_representation(self, caster_with_energy):
        s = str(caster_with_energy)
        assert "Тест-Маг" in s

    def test_repr(self, caster_with_energy):
        r = repr(caster_with_energy)
        assert "Caster" in r

    def test_get_spells_returns_list(self, caster_with_energy, weave_spell):
        caster_with_energy.learn(weave_spell)
        spells = caster_with_energy.get_spells()
        assert isinstance(spells, list)
        assert weave_spell in spells


class TestArcaneInterface:
    def test_spell_implements_protocol(self, weave_spell):
        assert isinstance(weave_spell, ArcaneInterface)

    def test_combined_implements_protocol(self, weave_spell, cut_spell):
        combo = CombinedSpell("C", [weave_spell, cut_spell])
        assert isinstance(combo, ArcaneInterface)


# ══════════════════════════════════════════════════════════════
#  ЧАСТЬ 5: Логирование ошибок
# ══════════════════════════════════════════════════════════════

class TestLogging:
    def test_invalid_frequency_logs_error(self):
        with patch('src.threads.logging') as mock_log:
            with pytest.raises(ValueError):
                Thread("t", frequency=-5, stability=0.5)
            mock_log.error.assert_called_once()

    def test_invalid_stability_logs_error(self):
        with patch('src.threads.logging') as mock_log:
            with pytest.raises(ValueError):
                Thread("t", frequency=10.0, stability=2.0)
            mock_log.error.assert_called_once()

    def test_log_message_content(self):
        with patch('src.threads.logging') as mock_log:
            with pytest.raises(ValueError):
                Thread("t", frequency=0.0, stability=0.5)
            args = mock_log.error.call_args[0][0]
            assert "0.0" in args


# ══════════════════════════════════════════════════════════════
#  ЧАСТЬ 6: Mock-тесты
# ══════════════════════════════════════════════════════════════

class TestMocks:
    def test_crystal_activate_mock(self, basic_thread):
        """patch заменяет реальный activate мок-объектом."""
        with patch.object(CrystalCore, 'activate') as mock_activate:
            mock_activate.return_value = 99.9
            c = CrystalCore()
            result = c.activate(basic_thread)
            assert result == 99.9
            mock_activate.assert_called_once_with(basic_thread)

    def test_magic_mock_cast_args(self, caster_with_energy):
        """MagicMock проверяет, что cast вызван с нужными аргументами."""
        mock_spell = MagicMock()
        mock_spell.name = "Mock-Заклинание"
        mock_spell.cast.return_value = "Успех!"
        caster_with_energy.learn(mock_spell)
        result = caster_with_energy.cast("Mock-Заклинание", "Враг")
        mock_spell.cast.assert_called_once_with(caster_with_energy, "Враг")

    def test_side_effect_raises_exception(self, basic_thread):
        """side_effect моделирует исключение от внешнего вызова."""
        with patch.object(CrystalCore, 'activate', side_effect=RuntimeError("Внешний сбой")):
            c = CrystalCore()
            with pytest.raises(RuntimeError, match="Внешний сбой"):
                c.activate(basic_thread)

    def test_store_mock_called(self, matrix, basic_thread):
        """Проверяем что store был вызван."""
        with patch.object(RuneMatrix, 'store', return_value=True) as mock_store:
            matrix.store(basic_thread)
            mock_store.assert_called_once_with(basic_thread)

    def test_mock_multiple_calls(self, caster_with_energy):
        """Проверяем количество вызовов."""
        mock_spell = MagicMock()
        mock_spell.name = "Спам"
        mock_spell.cast.return_value = "OK"
        caster_with_energy.learn(mock_spell)
        for _ in range(3):
            caster_with_energy.cast("Спам", "Цель")
        assert mock_spell.cast.call_count == 3
