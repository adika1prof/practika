from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User


class CoffeeEntry(models.Model):
    """
    Запись в кофейном дневнике.
    Каждая запись принадлежит одному пользователю.
    """
    COFFEE_TYPE_CHOICES = [
        ('espresso',       'Эспрессо'),
        ('americano',      'Американо'),
        ('cappuccino',     'Капучино'),
        ('latte',          'Латте'),
        ('flat_white',     'Флэт уайт'),
        ('raf',            'Раф'),
        ('mocha',          'Мокко (Мокачино)'),
        ('glace',          'Глясе'),
        ('bumble',         'Бамбл'),
        ('frappuccino',    'Фраппучино'),
        ('ice_latte',      'Айс-латте'),
        ('espresso_tonic', 'Эспрессо-тоник'),
        ('cold_brew',      'Колд брю'),
        ('ice_americano',  'Айс-американо'),
    ]

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='coffee_entries',
        verbose_name='Владелец',
    )
    coffee_name = models.CharField(max_length=200, verbose_name='Название кофе')
    coffee_type = models.CharField(max_length=20, choices=COFFEE_TYPE_CHOICES, verbose_name='Тип кофе')
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name='Оценка (1–10)',
    )
    caffeine_level = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Уровень кофеина (1–5)',
    )
    favorite = models.BooleanField(default=False, verbose_name='Любимый напиток')
    notes = models.TextField(blank=True, verbose_name='Заметки')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Запись кофейного дневника'
        verbose_name_plural = 'Записи кофейного дневника'

    def __str__(self):
        return f'{self.owner.username}: {self.coffee_name} — {self.rating}/10'
