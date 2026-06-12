"""
Генератор аватарок — кошачий стиль
"""

from PIL import Image, ImageDraw, ImageFont
import random
import math
import os

OUTPUT_DIR = "output/avatars"
os.makedirs(OUTPUT_DIR, exist_ok=True)

CAT_NAMES = [
    ("МК", "Мурка К."),
    ("БВ", "Барсик В."),
    ("КН", "Котик Н."),
    ("ФС", "Феликс С."),
    ("ЛП", "Луна П."),
    ("ГТ", "Гром Т."),
]

PALETTES = [
    [(255, 140, 60), (255, 200, 100)],   # оранжевый
    [(100, 180, 255), (50, 120, 220)],    # синий
    [(180, 100, 255), (120, 60, 200)],    # фиолетовый
    [(80, 200, 120), (40, 150, 80)],      # зелёный
    [(255, 90, 120), (200, 50, 80)],      # красный
    [(255, 200, 50), (200, 150, 20)],     # жёлтый
]

def get_font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except:
        return ImageFont.load_default()

def basic_avatar(initials, color1, color2, size=256):
    """Базовая аватарка с инициалами и котиком"""
    img = Image.new("RGB", (size, size), color1)
    draw = ImageDraw.Draw(img)

    # Фоновый градиент (имитация через полосы)
    for i in range(size):
        t = i / size
        r = int(color1[0] * (1-t) + color2[0] * t)
        g = int(color1[1] * (1-t) + color2[1] * t)
        b = int(color1[2] * (1-t) + color2[2] * t)
        draw.line([(0, i), (size, i)], fill=(r, g, b))

    # Геометрическая фигура — круг
    margin = size // 8
    draw.ellipse([margin, margin, size-margin, size-margin],
                 fill=(255, 255, 255, 0), outline=(255, 255, 255), width=4)

    # Маленькие ушки кота поверх круга
    ear_size = size // 10
    cx, cy = size // 2, margin
    draw.polygon([(cx - ear_size*3, cy - ear_size//2),
                  (cx - ear_size*2, cy - ear_size*2),
                  (cx - ear_size, cy - ear_size//2)], fill=(255, 255, 255))
    draw.polygon([(cx + ear_size, cy - ear_size//2),
                  (cx + ear_size*2, cy - ear_size*2),
                  (cx + ear_size*3, cy - ear_size//2)], fill=(255, 255, 255))

    # Инициалы
    font = get_font(size // 3)
    draw.text((size//2, size//2), initials, font=font, fill=(255, 255, 255), anchor="mm")

    return img

def cyberpunk_avatar(initials, color1, color2, size=256):
    """Киберпанк аватарка"""
    img = Image.new("RGB", (size, size), (5, 0, 15))
    draw = ImageDraw.Draw(img)

    # Сетка
    for i in range(0, size, 20):
        draw.line([(i, 0), (i, size)], fill=(0, 40, 60), width=1)
        draw.line([(0, i), (size, i)], fill=(0, 40, 60), width=1)

    # Гексагон
    cx, cy, r = size//2, size//2, size//3
    hex_pts = [(cx + r * math.cos(math.radians(60*i-30)),
                cy + r * math.sin(math.radians(60*i-30))) for i in range(6)]
    draw.polygon(hex_pts, outline=color1, width=3)

    # Внутренний гексагон
    r2 = r * 0.7
    hex_pts2 = [(cx + r2 * math.cos(math.radians(60*i-30)),
                 cy + r2 * math.sin(math.radians(60*i-30))) for i in range(6)]
    draw.polygon(hex_pts2, outline=color2, width=2)

    # Котиные ушки неоновые
    draw.polygon([(cx-r, cy-r*0.5), (cx-r*1.3, cy-r*1.3), (cx-r*0.6, cy-r*0.6)], outline=color1, width=2)
    draw.polygon([(cx+r, cy-r*0.5), (cx+r*1.3, cy-r*1.3), (cx+r*0.6, cy-r*0.6)], outline=color1, width=2)

    font = get_font(size // 4)
    # Тень
    draw.text((size//2+2, size//2+2), initials, font=font, fill=(0, 0, 0), anchor="mm")
    draw.text((size//2, size//2), initials, font=font, fill=color1, anchor="mm")

    return img

def pixel_art_avatar(initials, color1, color2, size=256):
    """Pixel-art аватарка кота"""
    pixel_size = 16
    grid = size // pixel_size

    # Простой пиксельный кот 16x16
    pattern = [
        "................",
        "....##....##....",
        "...####..####...",
        "...##########...",
        "..############..",
        "..#.##########..",
        "..############..",
        "...##########...",
        "....##.##.##....",
        ".....######.....",
        "....##....##....",
        "...##......##...",
        "...#........#...",
        "................",
        "................",
        "................",
    ]

    img = Image.new("RGB", (size, size), color2)
    draw = ImageDraw.Draw(img)

    for row_i, row in enumerate(pattern):
        for col_i, ch in enumerate(row):
            if ch == "#":
                x1 = col_i * pixel_size
                y1 = row_i * pixel_size
                draw.rectangle([x1, y1, x1+pixel_size-1, y1+pixel_size-1], fill=color1)

    # Инициалы маленькие
    font = get_font(size // 8)
    draw.text((size//2, size - size//8), initials, font=font, fill=(255,255,255), anchor="mm")

    return img

def rpg_guild_avatar(initials, color1, color2, size=256):
    """RPG guild icon"""
    img = Image.new("RGB", (size, size), (30, 20, 10))
    draw = ImageDraw.Draw(img)

    # Щит
    shield = [(size//2, size-20),
              (size-20, size//3),
              (size-20, size//6),
              (size//2, 20),
              (20, size//6),
              (20, size//3)]
    draw.polygon(shield, fill=color2, outline=color1, width=4)

    # Узор щита
    inner = [(size//2, size-40),
             (size-40, size//3+10),
             (size-40, size//6+10),
             (size//2, 40),
             (40, size//6+10),
             (40, size//3+10)]
    draw.polygon(inner, outline=(255, 220, 150), width=2)

    # Котиные лапы скрещённые
    cx, cy = size//2, size//2 + 10
    draw.arc([cx-40, cy-25, cx, cy+25], start=0, end=180, fill=(255, 220, 150), width=6)
    draw.arc([cx, cy-25, cx+40, cy+25], start=0, end=180, fill=(255, 220, 150), width=6)

    font = get_font(size // 5)
    draw.text((size//2, size//2 + 30), initials, font=font, fill=(255, 220, 150), anchor="mm")

    return img

def main():
    print("🎭 Генерация аватарок...")
    paths = []
    styles = [
        ("basic", basic_avatar),
        ("cyberpunk", cyberpunk_avatar),
        ("pixel_art", pixel_art_avatar),
        ("rpg_guild", rpg_guild_avatar),
    ]

    for (initials, name), palette in zip(CAT_NAMES, PALETTES):
        style_name, style_func = random.choice(styles)
        img = style_func(initials, palette[0], palette[1])
        path = f"{OUTPUT_DIR}/avatar_{initials}_{style_name}.png"
        img.save(path)
        paths.append(path)
        print(f"  ✓ {path} ({name})")

    # По одной каждого стиля
    for style_name, style_func in styles:
        palette = random.choice(PALETTES)
        img = style_func("КТ", palette[0], palette[1])
        path = f"{OUTPUT_DIR}/avatar_demo_{style_name}.png"
        img.save(path)
        paths.append(path)
        print(f"  ✓ {path}")

    print(f"✅ Создано {len(paths)} аватарок")
    return paths

if __name__ == "__main__":
    main()
