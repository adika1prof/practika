"""
Замер времени выполнения алгоритмов.
"""

import time
import statistics
import csv


def benchmark_function(func, *args, repeats=7):
    times = []

    for _ in range(repeats):

        start = time.perf_counter()

        func(*args)

        end = time.perf_counter()

        times.append(end - start)

    return statistics.median(times)


def save_results(filename, rows):

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow(["algorithm", "n", "time"])

        writer.writerows(rows)
