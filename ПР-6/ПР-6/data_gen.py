"""
Генерация тестовых данных.
"""

import numpy as np

np.random.seed(42)

n1 = 100
n2 = 15000
n3 = 50000
n4 = 100000

sizes = [n1, n2, n3, n4]

# Логарифмическая шкала для качественных графиков
sizes_full = [100, 300, 700, 1000, 3000, 7000, 15000, 30000, 50000, 70000, 100000]

# Для O(n²) — ограничиваем, иначе слишком долго
sizes_quad = [100, 300, 700, 1000, 2000, 3000, 5000, 7000, 10000]

# Для O(n³) матричное умножение
sizes_matrix = [10, 20, 40, 60, 80, 100, 120, 150, 175, 200]

# Для O(2ⁿ) — не более 30
sizes_fib = list(range(5, 31, 2))


def random_array(n):
    return np.random.randint(0, 100000, size=n).tolist()


def sorted_array(n):
    return list(range(n))


def reversed_array(n):
    return list(range(n, 0, -1))


def random_matrix(n):
    A = np.random.randint(0, 100, (n, n)).tolist()
    B = np.random.randint(0, 100, (n, n)).tolist()
    return A, B
