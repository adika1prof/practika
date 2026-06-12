"""
Построение графиков.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors


def plot_linear(df, path="results/plot1_linear.png"):
    """График 1 — линейная шкала: все алгоритмы кроме тяжёлых."""
    exclude = {"bubble_sort", "insertion_sort", "matrix_multiply", "fibonacci"}

    plt.figure(figsize=(12, 6))

    for algo in df["algorithm"].unique():
        if algo in exclude:
            continue
        subset = df[df["algorithm"] == algo]
        plt.plot(subset["n"], subset["time"] * 1000, marker="o", label=algo)

    plt.xlabel("Размер входа n")
    plt.ylabel("Время (мс)")
    plt.title("График 1 — Линейная шкала: время vs размер входа")
    plt.legend()
    plt.grid(True, alpha=0.4)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ {path}")


def plot_loglog(df, path="results/plot2_loglog.png"):
    """График 2 — log-log: наклон = показатель степени сложности."""
    exclude = {"fibonacci"}

    plt.figure(figsize=(12, 6))

    for algo in df["algorithm"].unique():
        if algo in exclude:
            continue
        subset = df[df["algorithm"] == algo]
        subset = subset[subset["time"] > 1e-9]
        if len(subset) < 3:
            continue
        plt.loglog(subset["n"], subset["time"], marker="o", label=algo)

    plt.xlabel("n (log)")
    plt.ylabel("Время, с (log)")
    plt.title("График 2 — Log-Log: наклон = показатель степени сложности")
    plt.legend()
    plt.grid(True, which="both", alpha=0.4)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ {path}")


def plot_cases(df_cases, path="results/plot3_cases.png"):
    """График 3 — лучший/средний/худший для bubble_sort и merge_sort."""
    profile_colors = {
        "sorted":   ("#2ecc71", "Лучший (sorted)"),
        "random":   ("#3498db", "Средний (random)"),
        "reversed": ("#e74c3c", "Худший (reversed)"),
    }

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    for ax, algo in zip(axes, ["bubble_sort", "merge_sort"]):
        for profile, (color, label) in profile_colors.items():
            subset = df_cases[(df_cases["algorithm"] == algo) &
                              (df_cases["profile"] == profile)]
            if subset.empty:
                continue
            ax.plot(subset["n"], subset["time"] * 1000,
                    marker="o", color=color, label=label, linewidth=2)
        ax.set_title(algo, fontsize=13)
        ax.set_xlabel("n")
        ax.set_ylabel("Время (мс)")
        ax.legend()
        ax.grid(True, alpha=0.4)

    fig.suptitle("График 3 — Лучший / Средний / Худший случай", fontsize=15)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ {path}")


def plot_heatmap(df_matrix, path="results/plot4_heatmap.png"):
    """График 4 — тепловая карта matrix_multiply."""
    subset = df_matrix[df_matrix["algorithm"] == "matrix_multiply"].sort_values("n")
    ns = subset["n"].tolist()
    times_ms = (subset["time"] * 1000).tolist()

    matrix = np.array(times_ms).reshape(1, -1)

    fig, ax = plt.subplots(figsize=(14, 3))
    im = ax.imshow(matrix, aspect="auto", cmap="plasma",
                   norm=mcolors.PowerNorm(gamma=0.5))

    ax.set_yticks([])
    ax.set_xticks(range(len(ns)))
    ax.set_xticklabels([str(n) for n in ns], rotation=45, ha="right", fontsize=9)
    ax.set_xlabel("Размер матрицы n")
    ax.set_title("График 4 — Тепловая карта: время matrix_multiply (мс)")

    cbar = fig.colorbar(im, ax=ax, orientation="vertical", pad=0.02)
    cbar.set_label("Время (мс)")

    for i, t in enumerate(times_ms):
        ax.text(i, 0, f"{t:.1f}", ha="center", va="center",
                fontsize=7.5, color="white", fontweight="bold")

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ {path}")


def plot_fib(df, path="results/plot5_fib.png"):
    """График 5 — полулогарифмический для O(2ⁿ) fibonacci."""
    subset = df[df["algorithm"] == "fibonacci"].sort_values("n")

    plt.figure(figsize=(10, 5))
    plt.semilogy(subset["n"], subset["time"], marker="o", color="#795548", linewidth=2)
    plt.xlabel("n")
    plt.ylabel("Время (с, log)")
    plt.title("График 5 — O(2ⁿ): полулогарифмический (fibonacci)")
    plt.grid(True, which="both", alpha=0.4)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ {path}")


def fit_exponent(ns, ts):
    """Подбор показателя k методом МНК в log-log пространстве: t ~ C * n^k."""
    ns = np.array(ns, dtype=float)
    ts = np.array(ts, dtype=float)
    mask = ts > 1e-9
    if mask.sum() < 3:
        return float("nan")
    coeffs = np.polyfit(np.log(ns[mask]), np.log(ts[mask]), 1)
    return coeffs[0]


def summary_table(df):
    """Итоговая таблица: теория vs эмпирика."""
    theory = {
        "constant_access": 0.0,
        "binary_search":   0.0,  # log n — не степенной
        "linear_search":   1.0,
        "sum_elements":    1.0,
        "merge_sort":      1.0,
        "bubble_sort":     2.0,
        "insertion_sort":  2.0,
        "matrix_multiply": 3.0,
    }

    print("\n" + "=" * 70)
    print(f"{'Алгоритм':<22} {'Теория':>7} {'Эмпирика':>9} {'|Δk|':>6}  Оценка")
    print("-" * 70)

    for algo, k_theory in theory.items():
        subset = df[df["algorithm"] == algo].sort_values("n")
        if subset.empty:
            continue
        k_emp = fit_exponent(subset["n"].tolist(), subset["time"].tolist())
        delta = abs(k_emp - k_theory)
        grade = "✅ хорошо" if delta < 0.15 else "⚠ отклонение"
        print(f"{algo:<22} {k_theory:>7.1f} {k_emp:>9.2f} {delta:>6.2f}  {grade}")

    print("=" * 70)
