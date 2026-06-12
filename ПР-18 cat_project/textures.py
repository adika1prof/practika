"""
Процедурные текстуры на тему котов
"""

from PIL import Image, ImageDraw
import random
import math
import os

OUTPUT_DIR = "output/textures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def checkerboard(width=512, height=512):
    """Шахматная доска в цветах кошачьей шерсти"""
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    tile = 64
    colors = [(230, 200, 160), (90, 70, 50)]
    for y in range(0, height, tile):
        for x in range(0, width, tile):
            c = colors[((x // tile) + (y // tile)) % 2]
            draw.rectangle([x, y, x+tile, y+tile], fill=c)
    return img

def gradient(width=512, height=512):
    """Градиент — тёплые котовые цвета"""
    img = Image.new("RGB", (width, height))
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            t_x = x / width
            t_y = y / height
            r = int(255 * (0.9 - 0.4 * t_y))
            g = int(180 * (0.7 - 0.3 * t_x) * (1 - 0.2 * t_y))
            b = int(120 * t_x * 0.5 + 40)
            pixels[x, y] = (min(255,r), min(255,g), min(255,b))
    return img

def grid(width=512, height=512):
    """Клетчатая сетка как клетка для котов"""
    img = Image.new("RGB", (width, height), color=(240, 220, 180))
    draw = ImageDraw.Draw(img)
    step = 32
    for x in range(0, width, step):
        draw.line([(x, 0), (x, height)], fill=(180, 140, 100), width=2)
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=(180, 140, 100), width=2)
    # Лапки на пересечениях
    for y in range(step//2, height, step*4):
        for x in range(step//2, width, step*4):
            _draw_paw(draw, x, y, 10, (160, 120, 80))
    return img

def _draw_paw(draw, cx, cy, size, color):
    """Рисует лапку кота"""
    draw.ellipse([cx-size, cy-size, cx+size, cy+size], fill=color)
    for i, (dx, dy) in enumerate([(-size, -size*1.2), (0, -size*1.5), (size, -size*1.2)]):
        s = int(size * 0.55)
        draw.ellipse([cx+dx-s, cy+dy-s, cx+dx+s, cy+dy+s], fill=color)

def starry_sky(width=512, height=512):
    """Звёздное небо — кот смотрит в окно ночью"""
    img = Image.new("RGB", (width, height), color=(10, 8, 25))
    draw = ImageDraw.Draw(img)

    # Звёзды
    for _ in range(300):
        x = random.randint(0, width-1)
        y = random.randint(0, height//2)
        brightness = random.randint(150, 255)
        size = random.choice([1, 1, 1, 2, 2, 3])
        draw.ellipse([x-size, y-size, x+size, y+size],
                     fill=(brightness, brightness, int(brightness*0.9)))

    # Луна
    draw.ellipse([width-120, 20, width-40, 100], fill=(255, 250, 220))
    draw.ellipse([width-105, 25, width-45, 95], fill=(240, 235, 200))

    # Кот на подоконнике
    win_y = height - 160
    draw.rectangle([0, win_y, width, height], fill=(60, 45, 30))
    draw.rectangle([20, win_y-10, width-20, win_y+15], fill=(80, 60, 40))

    # Силуэт кота
    cat_x = width//2
    draw.ellipse([cat_x-50, win_y-100, cat_x+50, win_y+10], fill=(20, 15, 10))
    draw.ellipse([cat_x-40, win_y-180, cat_x+40, win_y-80], fill=(20, 15, 10))
    draw.polygon([(cat_x-35, win_y-170), (cat_x-55, win_y-220), (cat_x-15, win_y-175)], fill=(20, 15, 10))
    draw.polygon([(cat_x+35, win_y-170), (cat_x+55, win_y-220), (cat_x+15, win_y-175)], fill=(20, 15, 10))

    return img

def cyberpunk_grid(width=512, height=512):
    """Киберпанк-сетка с котовыми лапками"""
    img = Image.new("RGB", (width, height), color=(5, 0, 15))
    draw = ImageDraw.Draw(img)

    # Сетка перспективы
    horizon = height // 3
    for i in range(20):
        t = i / 19
        x = int(t * width)
        # Вертикальные линии перспективы
        alpha = int(80 + 120 * abs(t - 0.5))
        draw.line([(x, horizon), (int(width/2 + (x - width/2)*3), height)],
                  fill=(0, alpha, alpha//2), width=1)

    for j in range(15):
        t = j / 14
        y = int(horizon + (height - horizon) * (t**1.5))
        bright = int(40 + 120 * t)
        draw.line([(0, y), (width, y)], fill=(0, bright, bright//3), width=1)

    # Неоновые лапки
    for _ in range(8):
        x = random.randint(30, width-30)
        y = random.randint(horizon, height-30)
        col = random.choice([(255, 0, 200), (0, 255, 200), (200, 0, 255)])
        _draw_paw(draw, x, y, random.randint(8, 18), col)

    # Надпись
    try:
        from PIL import ImageFont
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except:
        font = ImageFont.load_default()

    draw.text((width//2, 20), "MEOW CITY 2077", font=font, fill=(255, 0, 200), anchor="mt")
    return img

def dungeon_map(width=512, height=512):
    """Процедурная карта подземелья — кот-авантюрист"""
    img = Image.new("RGB", (width, height), color=(30, 20, 10))
    draw = ImageDraw.Draw(img)

    # Комнаты
    rooms = []
    for _ in range(8):
        w = random.randint(60, 130)
        h = random.randint(60, 100)
        x = random.randint(20, width - w - 20)
        y = random.randint(20, height - h - 20)
        rooms.append((x, y, w, h))
        draw.rectangle([x, y, x+w, y+h], fill=(80, 65, 45), outline=(180, 150, 100), width=2)

    # Коридоры
    for i in range(len(rooms) - 1):
        x1 = rooms[i][0] + rooms[i][2]//2
        y1 = rooms[i][1] + rooms[i][3]//2
        x2 = rooms[i+1][0] + rooms[i+1][2]//2
        y2 = rooms[i+1][1] + rooms[i+1][3]//2
        draw.line([(x1, y1), (x2, y1)], fill=(80, 65, 45), width=16)
        draw.line([(x2, y1), (x2, y2)], fill=(80, 65, 45), width=16)
        draw.line([(x1, y1), (x2, y1)], fill=(120, 100, 70), width=2)
        draw.line([(x2, y1), (x2, y2)], fill=(120, 100, 70), width=2)

    # Кот-персонаж в первой комнате
    if rooms:
        rx, ry, rw, rh = rooms[0]
        cx, cy = rx + rw//2, ry + rh//2
        draw.ellipse([cx-10, cy-8, cx+10, cy+8], fill=(200, 170, 120))
        draw.ellipse([cx-8, cy-18, cx+8, cy-8], fill=(200, 170, 120))
        draw.polygon([(cx-7, cy-16), (cx-12, cy-24), (cx-3, cy-17)], fill=(200, 170, 120))
        draw.polygon([(cx+7, cy-16), (cx+12, cy-24), (cx+3, cy-17)], fill=(200, 170, 120))
        draw.text((cx, cy+15), "😺", anchor="mm")

    # Сокровища
    for i, (rx, ry, rw, rh) in enumerate(rooms[2:5], 1):
        cx, cy = rx + rw//2, ry + rh//2
        draw.ellipse([cx-8, cy-6, cx+8, cy+6], fill=(255, 200, 0), outline=(200, 150, 0), width=2)

    return img

def main():
    print("🎨 Генерация процедурных текстур...")
    textures = [
        ("checkerboard", checkerboard),
        ("gradient", gradient),
        ("grid", grid),
        ("starry_sky", starry_sky),
        ("cyberpunk_grid", cyberpunk_grid),
        ("dungeon_map", dungeon_map),
    ]
    paths = []
    for name, func in textures:
        img = func()
        path = f"{OUTPUT_DIR}/{name}.png"
        img.save(path)
        paths.append(path)
        print(f"  ✓ {path}")
    print(f"✅ Создано {len(paths)} текстур")
    return paths

if __name__ == "__main__":
    main()
