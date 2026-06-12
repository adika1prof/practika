"""
Главный файл проекта.
"""

import os
import pandas as pd
from tqdm import tqdm

from algorithms import (
    constant_access, binary_search, linear_search, sum_elements,
    merge_sort, bubble_sort, insertion_sort, matrix_multiply, fibonacci
)
from data_gen import (
    sizes_full, sizes_quad, sizes_matrix, sizes_fib,
    random_array, sorted_array, reversed_array, random_matrix
)
from benchmark import benchmark_function, save_results
from plots import (
    plot_linear, plot_loglog, plot_cases,
    plot_heatmap, plot_fib, summary_table
)

os.makedirs("results", exist_ok=True)

rows = []        # основные замеры
rows_cases = []  # для графика лучший/средний/худший
rows_matrix = [] # для тепловой карты

# ── O(1), O(log n), O(n), O(n log n) ────────────────────────────────────────
print("▶ O(1) / O(log n) / O(n) / O(n log n)")
for n in tqdm(sizes_full):
    arr_random = random_array(n)
    arr_sorted = sorted_array(n)

    t = benchmark_function(constant_access, arr_random, n // 2)
    rows.append(["constant_access", n, t])

    t = benchmark_function(binary_search, arr_sorted, n // 2)
    rows.append(["binary_search", n, t])

    t = benchmark_function(linear_search, arr_random, -1)
    rows.append(["linear_search", n, t])

    t = benchmark_function(sum_elements, arr_random)
    rows.append(["sum_elements", n, t])

    t = benchmark_function(merge_sort, arr_random)
    rows.append(["merge_sort", n, t])

# ── O(n²): bubble_sort и insertion_sort — все три профиля ───────────────────
print("▶ O(n²) bubble_sort — random / sorted / reversed")
for n in tqdm(sizes_quad):
    for profile, gen in [("random", random_array),
                         ("sorted", sorted_array),
                         ("reversed", reversed_array)]:
        arr = gen(n)
        t = benchmark_function(bubble_sort, arr)
        rows_cases.append(["bubble_sort", n, profile, t])
        rows.append(["bubble_sort", n, t])

print("▶ O(n²) merge_sort — random / sorted / reversed")
for n in tqdm(sizes_quad):
    for profile, gen in [("random", random_array),
                         ("sorted", sorted_array),
                         ("reversed", reversed_array)]:
        arr = gen(n)
        t = benchmark_function(merge_sort, arr)
        rows_cases.append(["merge_sort", n, profile, t])

print("▶ O(n²) insertion_sort")
for n in tqdm(sizes_quad):
    arr = random_array(n)
    t = benchmark_function(insertion_sort, arr)
    rows.append(["insertion_sort", n, t])

# ── O(n³) matrix_multiply ───────────────────────────────────────────────────
print("▶ O(n³) matrix_multiply")
for n in tqdm(sizes_matrix):
    A, B = random_matrix(n)
    t = benchmark_function(matrix_multiply, A, B)
    rows.append(["matrix_multiply", n, t])
    rows_matrix.append(["matrix_multiply", n, t])

# ── O(2ⁿ) fibonacci ─────────────────────────────────────────────────────────
print("▶ O(2ⁿ) fibonacci (n≤30)")
for n in tqdm(sizes_fib):
    t = benchmark_function(fibonacci, n)
    rows.append(["fibonacci", n, t])

# ── Сохранение CSV ──────────────────────────────────────────────────────────
save_results("results/benchmark_results.csv", rows)

df        = pd.DataFrame(rows,        columns=["algorithm", "n", "time"])
df_cases  = pd.DataFrame(rows_cases,  columns=["algorithm", "n", "profile", "time"])
df_matrix = pd.DataFrame(rows_matrix, columns=["algorithm", "n", "time"])

# ── Графики ─────────────────────────────────────────────────────────────────
print("\n📊 Построение графиков…")
plot_linear(df)
plot_loglog(df)
plot_cases(df_cases)
plot_heatmap(df_matrix)
plot_fib(df)

# ── Итоговая таблица ─────────────────────────────────────────────────────────
summary_table(df)

print("\n🎉 Готово! Все файлы сохранены в папке results/")
