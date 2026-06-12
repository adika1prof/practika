"""
Цветовые фильтры — реализованы вручную через попиксельный обход
"""

from PIL import Image, ImageDraw
import os

OUTPUT_DIR = "output/filters"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def create_cat_source_image(width=400, height=350):
    """Создаёт исходное цветное изображение кота для фильтров"""
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    # Фон — тёплый дом
    for y in range(height):
        t = y / height
        r = int(255 * (0.85 - 0.15*t))
        g = int(220 * (0.80 - 0.10*t))
        b = int(180 * (0.70 - 0.10*t))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Пол
    draw.rectangle([0, height*2//3, width, height], fill=(160, 120, 80))

    cx, cy = width//2, height//2 + 20

    # Тело кота (рыжий)
    draw.ellipse([cx-70, cy-30, cx+70, cy+70], fill=(210, 140, 60))
    # Полоски
    for i in range(3):
        draw.arc([cx-60+i*15, cy-20, cx-30+i*15, cy+60], start=200, end=340, fill=(170, 100, 30), width=4)

    # Голова
    draw.ellipse([cx-55, cy-130, cx+55, cy-20], fill=(220, 150, 70))
    # Уши
    draw.polygon([(cx-50, cy-120), (cx-70, cy-165), (cx-25, cy-130)], fill=(220, 150, 70))
    draw.polygon([(cx+50, cy-120), (cx+70, cy-165), (cx+25, cy-130)], fill=(220, 150, 70))
    draw.polygon([(cx-47, cy-123), (cx-63, cy-158), (cx-28, cy-128)], fill=(255, 180, 180))
    draw.polygon([(cx+47, cy-123), (cx+63, cy-158), (cx+28, cy-128)], fill=(255, 180, 180))

    # Мордочка
    draw.ellipse([cx-28, cy-88, cx+28, cy-50], fill=(245, 180, 100))
    # Глаза
    draw.ellipse([cx-32, cy-114, cx-12, cy-94], fill=(255, 255, 255))
    draw.ellipse([cx+12, cy-114, cx+32, cy-94], fill=(255, 255, 255))
    draw.ellipse([cx-28, cy-111, cx-16, cy-97], fill=(80, 200, 80))
    draw.ellipse([cx+16, cy-111, cx+28, cy-97], fill=(80, 200, 80))
    draw.ellipse([cx-25, cy-108, cx-19, cy-100], fill=(10, 10, 10))
    draw.ellipse([cx+19, cy-108, cx+25, cy-100], fill=(10, 10, 10))
    # Блик
    draw.ellipse([cx-22, cy-108, cx-20, cy-106], fill=(255,255,255))
    draw.ellipse([cx+20, cy-108, cx+22, cy-106], fill=(255,255,255))

    # Нос розовый
    draw.polygon([(cx, cy-74), (cx-7, cy-64), (cx+7, cy-64)], fill=(255, 120, 140))
    # Рот
    draw.arc([cx-12, cy-68, cx, cy-58], start=0, end=180, fill=(180, 100, 80), width=2)
    draw.arc([cx, cy-68, cx+12, cy-58], start=0, end=180, fill=(180, 100, 80), width=2)

    # Усы
    for dy in [-70, -64, -58]:
        draw.line([(cx-80, cy+dy), (cx-25, cy+dy+3)], fill=(240, 240, 240), width=2)
        draw.line([(cx+80, cy+dy), (cx+25, cy+dy+3)], fill=(240, 240, 240), width=2)

    # Лапки
    draw.ellipse([cx-80, cy+50, cx-30, cy+80], fill=(210, 140, 60))
    draw.ellipse([cx+30, cy+50, cx+80, cy+80], fill=(210, 140, 60))
    # Подушечки
    draw.ellipse([cx-65, cy+65, cx-40, cy+78], fill=(255, 160, 180))
    draw.ellipse([cx+40, cy+65, cx+65, cy+78], fill=(255, 160, 180))

    # Хвост
    draw.arc([cx+65, cy+10, cx+160, cy+90], start=180, end=90, fill=(210, 140, 60), width=14)

    # Мячик
    draw.ellipse([cx-150, cy+30, cx-100, cy+80], fill=(255, 80, 80))
    draw.arc([cx-145, cy+35, cx-105, cy+75], start=30, end=150, fill=(200, 50, 50), width=3)

    return img

# ───── ФИЛЬТРЫ (ПОПИКСЕЛЬНЫЙ ОБХОД) ─────

def grayscale(img):
    """Оттенки серого: среднеарифметическое RGB"""
    result = img.copy()
    pixels = result.load()
    width, height = result.size
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            gray = (r + g + b) // 3
            pixels[x, y] = (gray, gray, gray)
    return result

def grayscale_luminance(img):
    """Оттенки серого: взвешенная формула (воспринимаемая яркость)"""
    result = img.copy()
    pixels = result.load()
    width, height = result.size
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            # Rec.601 luminance
            gray = int(0.299*r + 0.587*g + 0.114*b)
            pixels[x, y] = (gray, gray, gray)
    return result

def inversion(img):
    """Инверсия: 255 - значение каждого канала"""
    result = img.copy()
    pixels = result.load()
    width, height = result.size
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            pixels[x, y] = (255 - r, 255 - g, 255 - b)
    return result

def sepia(img):
    """
    Сепия — классическая формула:
    R = 0.393*r + 0.769*g + 0.189*b
    G = 0.349*r + 0.686*g + 0.168*b
    B = 0.272*r + 0.534*g + 0.131*b
    Значения ограничиваются до 255, т.к. могут превысить максимум.
    """
    result = img.copy()
    pixels = result.load()
    width, height = result.size
    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            nr = min(255, int(0.393*r + 0.769*g + 0.189*b))
            ng = min(255, int(0.349*r + 0.686*g + 0.168*b))
            nb = min(255, int(0.272*r + 0.534*g + 0.131*b))
            pixels[x, y] = (nr, ng, nb)
    return result

def main():
    print("🎨 Генерация цветовых фильтров...")

    source = create_cat_source_image()
    source_path = f"{OUTPUT_DIR}/source_cat.png"
    source.save(source_path)
    print(f"  ✓ {source_path} (исходник)")

    filters = [
        ("grayscale_avg", grayscale, "Оттенки серого (среднее)"),
        ("grayscale_lum", grayscale_luminance, "Оттенки серого (яркость)"),
        ("inversion", inversion, "Инверсия"),
        ("sepia", sepia, "Сепия"),
    ]

    paths = [source_path]
    for name, func, label in filters:
        filtered = func(source)
        path = f"{OUTPUT_DIR}/{name}.png"
        filtered.save(path)
        paths.append(path)
        print(f"  ✓ {path} ({label})")

    print(f"✅ Создано {len(paths)} изображений с фильтрами")
    return paths, source

if __name__ == "__main__":
    main()
