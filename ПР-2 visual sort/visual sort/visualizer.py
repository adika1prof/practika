import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

COLOR_DEFAULT = '#4C9BE8'   # синий — обычный столбец
COLOR_COMPARE = '#E85C4C'   # красный — сравниваемые элементы
COLOR_SORTED  = '#4CE87A'   # зелёный — элемент на своём месте

DELAY = 0.0
SKIP_FRAMES = 20  # рисовать каждый 20-й кадр

def draw(array, comparing=[], sorted_indices=[], title="", step_count=0):
    is_final = len(sorted_indices) == len(array)
    if step_count % SKIP_FRAMES != 0 and not is_final:
        return

    plt.cla()  # стоит ПОСЛЕ проверки, не до return

    n = len(array)

    colors = []
    for i in range(n):
        if i in comparing:
            colors.append(COLOR_COMPARE)
        elif i in sorted_indices:
            colors.append(COLOR_SORTED)
        else:
            colors.append(COLOR_DEFAULT)

    bars = plt.bar(range(n), array, color=colors, edgecolor='white', linewidth=0.5)

    if n <= 20:
        for bar, val in zip(bars, array):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.5,
                str(val),
                ha='center', va='bottom',
                fontsize=8, color='white'
            )

    plt.title(f'{title}', fontsize=14, color='white', pad=10)
    plt.xlabel(f'Шагов: {step_count}', fontsize=11, color='#aaaaaa')

    plt.xticks([])
    plt.yticks([])
    plt.ylim(0, max(array) + 10)

    legend = [
        mpatches.Patch(color=COLOR_DEFAULT, label='Обычный'),
        mpatches.Patch(color=COLOR_COMPARE, label='Сравнение'),
        mpatches.Patch(color=COLOR_SORTED,  label='На месте'),
    ]
    plt.legend(handles=legend, loc='upper left',
               facecolor='#2a2a2a', edgecolor='#555', labelcolor='white', fontsize=9)

    plt.pause(0.001)  # минимальная пауза чтобы окно не зависало


def setup_figure(title="Визуальная сортировка"):
    plt.figure(figsize=(12, 6))
    plt.gcf().patch.set_facecolor('#1a1a2e')
    plt.gca().set_facecolor('#16213e')
    plt.ion()
    plt.tight_layout()


def finish():
    plt.ioff()
    plt.show()