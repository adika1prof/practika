# -*- coding: utf-8 -*-
"""
Анализ подозрительных аккаунтов в социальной сети
ПР-11: «Разоблачение фейков: анализ данных социальных сетей
для выявления подозрительных аккаунтов»

Запуск: положите файл fake_accounts_dataset.csv в ту же папку,
что и этот скрипт, и запустите его в VS Code (Run Python File).
Все графики (Рисунки 1-6) откроются по очереди и сохранятся в папку figures/.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay

# ========================================================
# Папка для сохранения графиков
# ========================================================
os.makedirs("figures", exist_ok=True)

# ========================================================
# 1. Создание / загрузка данных
# ========================================================
# Датасет сформирован программно (см. отчёт, п.4.1):
# 150 обычных аккаунтов и 50 подозрительных (фейковых)
# с характерными отличиями в ключевых признаках.
# Если файл fake_accounts_dataset.csv уже существует - он будет
# использован, иначе датасет будет сгенерирован и сохранён.

if os.path.exists("fake_accounts_dataset.csv"):
    df = pd.read_csv("fake_accounts_dataset.csv")
else:
    np.random.seed(42)

    # 150 обычных аккаунтов
    normal = pd.DataFrame({
        'account_age_days': np.random.randint(300, 2000, 150),
        'friends_count': np.random.randint(100, 200, 150),
        'posts_count': np.random.randint(50, 100, 150),
        'likes_received': np.random.randint(250, 360, 150),
        'avg_post_length': np.random.randint(80, 120, 150),
        'suspicious_tags_count': np.random.randint(0, 4, 150),
        'profile_picture': np.random.choice([0, 1], 150, p=[0.1, 0.9]),
        'suspicious': 0
    })

    # 50 фейков: молодые, много друзей/постов, мало лайков
    fake = pd.DataFrame({
        'account_age_days': np.random.randint(1, 90, 50),
        'friends_count': np.random.randint(300, 600, 50),
        'posts_count': np.random.randint(200, 500, 50),
        'likes_received': np.random.randint(0, 30, 50),
        'avg_post_length': np.random.randint(10, 40, 50),
        'suspicious_tags_count': np.random.randint(5, 12, 50),
        'profile_picture': np.random.choice([0, 1], 50, p=[0.7, 0.3]),
        'suspicious': 1
    })

    df = pd.concat([normal, fake]).sample(frac=1, random_state=42).reset_index(drop=True)
    df.insert(0, "user_id", ["user_" + str(i) for i in range(len(df))])
    df.to_csv("fake_accounts_dataset.csv", index=False)

print("Размер датасета:", df.shape)

# ========================================================
# 2. Первичный анализ
# ========================================================
print("\n--- Информация о таблице ---")
df.info()

print("\n--- Пропущенные значения ---")
print(df.isnull().sum())

print("\n--- Дубликаты ---")
print("Количество дублирующихся строк:", df.duplicated().sum())

print("\n--- Описательные статистики ---")
print(df.describe())

# ========================================================
# 3. Поиск подозрительных паттернов
# ========================================================

# Паттерн 1: новые аккаунты с огромным числом друзей
p1 = df[(df.account_age_days < 90) & (df.friends_count > 300)]

# Паттерн 2: много постов, но почти нет лайков
p2 = df[(df.posts_count > 150) & (df.likes_received < 50)]

# Паттерн 3: нет фото профиля + много спам-тегов
p3 = df[(df.profile_picture == 0) & (df.suspicious_tags_count > 5)]

print("\nПаттерн 1 (молодые + много друзей):")
print(p1[['user_id', 'account_age_days', 'friends_count', 'suspicious']])
print(f"Доля фейков в паттерне 1: {p1['suspicious'].mean():.2%} ({p1['suspicious'].sum()} из {len(p1)})")

print("\nПаттерн 2 (много постов, мало лайков):")
print(p2[['user_id', 'posts_count', 'likes_received', 'suspicious']])
print(f"Доля фейков в паттерне 2: {p2['suspicious'].mean():.2%} ({p2['suspicious'].sum()} из {len(p2)})")

print("\nПаттерн 3 (нет фото + спам-теги):")
print(p3[['user_id', 'profile_picture', 'suspicious_tags_count', 'suspicious']])

# ========================================================
# Рисунок 1 — Распределение возраста аккаунтов по классам
# ========================================================
plt.figure(figsize=(8, 5))
sns.histplot(data=df, x="account_age_days", hue="suspicious",
              palette={0: "blue", 1: "red"}, kde=True, bins=30)
plt.title("Рисунок 1. Распределение возраста аккаунтов по классам")
plt.xlabel("Возраст аккаунта (дни)")
plt.ylabel("Количество аккаунтов")
plt.tight_layout()
plt.savefig("figures/fig1_account_age_distribution.png", dpi=150)
plt.show()

# ========================================================
# Рисунок 2 — Количество друзей vs количество постов
# ========================================================
plt.figure(figsize=(8, 6))
sns.scatterplot(data=df, x="friends_count", y="posts_count",
                 hue="suspicious", palette={0: "blue", 1: "red"})
plt.title("Рисунок 2. Количество друзей vs количество постов")
plt.xlabel("Количество друзей")
plt.ylabel("Количество постов")
plt.legend(title="suspicious")
plt.tight_layout()
plt.savefig("figures/fig2_friends_vs_posts.png", dpi=150)
plt.show()

# ========================================================
# Рисунок 3 — Корреляционная матрица признаков
# ========================================================
plt.figure(figsize=(10, 6))
corr = df.drop(columns=["user_id"]).corr()
sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Рисунок 3. Корреляционная матрица признаков")
plt.tight_layout()
plt.savefig("figures/fig3_correlation_matrix.png", dpi=150)
plt.show()

# ========================================================
# 4. Гипотезы
# ========================================================
print("""
Гипотезы:
1. Подозрительные аккаунты имеют молодой возраст (менее 90 дней)
   в сочетании с аномально большим числом друзей (более 300).
2. Фейковые аккаунты публикуют много постов (более 150),
   но получают мало лайков (менее 30) — признак неорганической
   автоматической активности.
""")

# ========================================================
# Рисунок 4 — Проверка гипотез: боксплоты по классам
# ========================================================
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

sns.boxplot(data=df, x="suspicious", y="account_age_days", ax=axes[0],
            hue="suspicious", palette={0: "blue", 1: "red"}, legend=False)
axes[0].set_title("Возраст аккаунта по классам")
axes[0].set_xlabel("suspicious (0 - обычный, 1 - фейк)")
axes[0].set_ylabel("account_age_days")

sns.boxplot(data=df, x="suspicious", y="likes_received", ax=axes[1],
            hue="suspicious", palette={0: "blue", 1: "red"}, legend=False)
axes[1].set_title("Количество лайков по классам")
axes[1].set_xlabel("suspicious (0 - обычный, 1 - фейк)")
axes[1].set_ylabel("likes_received")

plt.suptitle("Рисунок 4. Проверка гипотез: боксплоты по классам")
plt.tight_layout()
plt.savefig("figures/fig4_hypothesis_boxplots.png", dpi=150)
plt.show()

# ========================================================
# 5. Подготовка данных и обучение моделей
# ========================================================
features = ["account_age_days", "friends_count", "posts_count", "likes_received",
            "avg_post_length", "suspicious_tags_count", "profile_picture"]
X = df[features]
y = df["suspicious"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# --- Логистическая регрессия ---
log_model = LogisticRegression(max_iter=1000)
log_model.fit(X_train, y_train)
y_pred_log = log_model.predict(X_test)

print("\n=== Логистическая регрессия ===")
print("Матрица ошибок:")
print(confusion_matrix(y_test, y_pred_log))
print("\nОтчёт классификации:")
print(classification_report(y_test, y_pred_log))

# --- Дерево решений (глубина 4) ---
tree_model = DecisionTreeClassifier(max_depth=4, random_state=42)
tree_model.fit(X_train, y_train)
y_pred_tree = tree_model.predict(X_test)

print("\n=== Дерево решений (max_depth=4) ===")
print("Матрица ошибок:")
print(confusion_matrix(y_test, y_pred_tree))
print("\nОтчёт классификации:")
print(classification_report(y_test, y_pred_tree))

# ========================================================
# Рисунок 5 — Матрица ошибок логистической регрессии
# ========================================================
plt.figure(figsize=(6, 5))
cm = confusion_matrix(y_test, y_pred_log)
disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                               display_labels=["Обычный", "Подозрительный"])
disp.plot(cmap="Blues", values_format="d")
plt.title("Рисунок 5. Матрица ошибок логистической регрессии")
plt.tight_layout()
plt.savefig("figures/fig5_confusion_matrix.png", dpi=150)
plt.show()

# ========================================================
# Рисунок 6 — Коэффициенты логистической регрессии
# ========================================================
coefs = pd.Series(log_model.coef_[0], index=features).sort_values()

plt.figure(figsize=(8, 5))
colors = ["red" if c < 0 else "green" for c in coefs]
coefs.plot(kind="barh", color=colors)
plt.title("Рисунок 6. Коэффициенты логистической регрессии")
plt.xlabel("Значение коэффициента")
plt.axvline(0, color="black", linewidth=0.8)
plt.tight_layout()
plt.savefig("figures/fig6_logreg_coefficients.png", dpi=150)
plt.show()

print("\nКоэффициенты модели:")
print(coefs.sort_values(ascending=False))

# ========================================================
# 6. Интерпретация результатов
# ========================================================
print("""
Интерпретация:
Наиболее значимыми признаками оказались account_age_days,
friends_count, posts_count и likes_received - именно они
сильнее всего коррелируют с целевой переменной suspicious
(см. Рисунок 3) и имеют наибольшие по модулю коэффициенты
в логистической регрессии (см. Рисунок 6).

Обе модели (логистическая регрессия и дерево решений) показали
точность 100% на тестовой выборке - ошибок I и II рода не выявлено.
Высокое качество объясняется чётким искусственным разделением
классов в синтетическом датасете.
""")

# ========================================================
# 7. Выводы и предложения
# ========================================================
print("""
Выводы:
В реальных условиях границы между классами не будут такими чёткими,
поэтому потребуются более сложные модели (Random Forest, XGBoost)
и дополнительные признаки: динамика активности во времени,
сетевой анализ связей, NLP-анализ текстов постов.
Ошибка II рода (пропуск фейка) опаснее ошибки I рода (ложная блокировка),
поэтому при настройке порога классификации стоит ориентироваться
на максимизацию Recall.
""")
