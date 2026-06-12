"""
Мем-генератор на тему котов
Генерирует мемы с классическими котовыми фразами
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
import os

OUTPUT_DIR = "output/memes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

CAT_MEMES = [
    {"top": "ПОНЕДЕЛЬНИК УТРОМ", "bottom": "Я И МОЙ КОФЕ"},
    {"top": "КОГДА ХОЗЯИН УШЁЛ", "bottom": "А ДИВАН НИКУДА НЕ ДЕЛСЯ"},
    {"top": "ТЫ ГОВОРИШЬ, ЧТО ЗАНЯТ", "bottom": "НО КОТ ЗНАЕТ ПРАВДУ"},
    {"top": "ОЖИДАНИЕ:", "bottom": "КОТ БУДЕТ ТИХИМ"},
    {"top": "5 МИНУТ НАЗАД:", "bottom": "ДАЙ МНЕ ПОЕСТЬ"},
    {"top": "ЭТО МОЙ ДОМ", "bottom": "ВЫ ПРОСТО ТУТ ЖИВЁТЕ"},
]

def draw_text_with_outline(draw, text, position, font, fill=(255,255,255), outline=(0,0,0), outline_width=3):
    x, y = position
    for dx in range(-outline_width, outline_width+1):
        for dy in range(-outline_width, outline_width+1):
            if dx != 0 or dy != 0:
                draw.text((x+dx, y+dy), text, font=font, fill=outline, anchor="mm")
    draw.text((x, y), text, font=font, fill=fill, anchor="mm")

def generate_cat_base_image(width=600, height=500):
    """Генерирует базовое изображение кота из ASCII-арта через PIL"""
    img = Image.new("RGB", (width, height), color=(245, 230, 200))
    draw = ImageDraw.Draw(img)

    # Фон — уютная комната
    draw.rectangle([0, height//2, width, height], fill=(180, 140, 100))  # пол
    draw.rectangle([0, 0, width, height//2], fill=(220, 200, 170))  # стена

    # Плинтус
    draw.rectangle([0, height//2-5, width, height//2+10], fill=(160, 120, 80))

    # Диван/подушка
    draw.rounded_rectangle([100, height//2-60, width-100, height-60], radius=20, fill=(180, 80, 80))
    draw.rounded_rectangle([120, height//2-40, width-120, height-80], radius=15, fill=(200, 100, 100))

    # Кот — тело
    cat_x, cat_y = width//2, height//2 - 20
    # Тело
    draw.ellipse([cat_x-80, cat_y-40, cat_x+80, cat_y+80], fill=(100, 80, 60))
    # Голова
    draw.ellipse([cat_x-60, cat_y-130, cat_x+60, cat_y-20], fill=(110, 90, 70))
    # Уши
    draw.polygon([(cat_x-55, cat_y-120), (cat_x-70, cat_y-160), (cat_x-30, cat_y-130)], fill=(110, 90, 70))
    draw.polygon([(cat_x+55, cat_y-120), (cat_x+70, cat_y-160), (cat_x+30, cat_y-130)], fill=(110, 90, 70))
    # Внутренность ушей
    draw.polygon([(cat_x-52, cat_y-122), (cat_x-65, cat_y-155), (cat_x-33, cat_y-128)], fill=(200, 150, 150))
    draw.polygon([(cat_x+52, cat_y-122), (cat_x+65, cat_y-155), (cat_x+33, cat_y-128)], fill=(200, 150, 150))
    # Мордочка
    draw.ellipse([cat_x-30, cat_y-85, cat_x+30, cat_y-45], fill=(140, 110, 90))
    # Глаза
    draw.ellipse([cat_x-35, cat_y-110, cat_x-15, cat_y-90], fill=(255, 255, 255))
    draw.ellipse([cat_x+15, cat_y-110, cat_x+35, cat_y-90], fill=(255, 255, 255))
    draw.ellipse([cat_x-30, cat_y-107, cat_x-20, cat_y-93], fill=(50, 150, 50))
    draw.ellipse([cat_x+20, cat_y-107, cat_x+30, cat_y-93], fill=(50, 150, 50))
    draw.ellipse([cat_x-27, cat_y-104, cat_x-23, cat_y-96], fill=(0, 0, 0))
    draw.ellipse([cat_x+23, cat_y-104, cat_x+27, cat_y-96], fill=(0, 0, 0))
    # Нос
    draw.polygon([(cat_x, cat_y-75), (cat_x-8, cat_y-65), (cat_x+8, cat_y-65)], fill=(220, 100, 120))
    # Усы
    for i, dy in enumerate([-68, -62, -56]):
        draw.line([(cat_x-70, cat_y+dy), (cat_x-25, cat_y+dy-5)], fill=(200, 200, 200), width=2)
        draw.line([(cat_x+70, cat_y+dy), (cat_x+25, cat_y+dy-5)], fill=(200, 200, 200), width=2)
    # Хвост
    draw.arc([cat_x+60, cat_y+20, cat_x+160, cat_y+100], start=180, end=90, fill=(100, 80, 60), width=12)

    return img

def add_meme_text(img, top_text, bottom_text):
    draw = ImageDraw.Draw(img)
    width, height = img.size

    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except:
        font_large = ImageFont.load_default()
        font_small = font_large

    draw_text_with_outline(draw, top_text, (width//2, 35), font_large)
    draw_text_with_outline(draw, bottom_text, (width//2, height-35), font_small)
    return img

def generate_deep_fried(img):
    """Deep fried эффект"""
    img = img.copy()
    # Пересыщение
    from PIL import ImageEnhance
    img = ImageEnhance.Color(img).enhance(3.0)
    img = ImageEnhance.Contrast(img).enhance(2.5)
    img = ImageEnhance.Sharpness(img).enhance(5.0)
    # Шум
    import random
    pixels = img.load()
    w, h = img.size
    for _ in range(5000):
        x, y = random.randint(0, w-1), random.randint(0, h-1)
        r, g, b = pixels[x, y]
        pixels[x, y] = (min(255, r+random.randint(-50, 80)),
                        min(255, g+random.randint(-30, 30)),
                        min(255, b+random.randint(-30, 30)))
    return img

def generate_retro(img):
    """Ретро-стиль: сепия + виньетка"""
    from PIL import ImageEnhance
    img = img.convert("L").convert("RGB")
    pixels = img.load()
    w, h = img.size
    for x in range(w):
        for y in range(h):
            r, g, b = pixels[x, y]
            nr = min(255, int(r*0.393 + g*0.769 + b*0.189))
            ng = min(255, int(r*0.349 + g*0.686 + b*0.168))
            nb = min(255, int(r*0.272 + g*0.534 + b*0.131))
            pixels[x, y] = (nr, ng, nb)
    return img

def main():
    print("🐱 Генерация котовых мемов...")
    paths = []

    for i, meme_data in enumerate(CAT_MEMES):
        base = generate_cat_base_image()
        meme = add_meme_text(base, meme_data["top"], meme_data["bottom"])
        path = f"{OUTPUT_DIR}/meme_{i+1:02d}.png"
        meme.save(path)
        paths.append(path)
        print(f"  ✓ {path}")

    # Deep fried версия
    base = generate_cat_base_image()
    meme = add_meme_text(base, "ЖАРЕНО-КОТОВЫЙ МЕМ", "100% КОТЕНТЕНТ")
    fried = generate_deep_fried(meme)
    path = f"{OUTPUT_DIR}/meme_deep_fried.png"
    fried.save(path)
    paths.append(path)
    print(f"  ✓ {path}")

    # Ретро версия
    base = generate_cat_base_image()
    meme = add_meme_text(base, "ОЛДСКУЛ КОТ", "С ФОРУМОВ 2007 ГОДА")
    retro = generate_retro(meme)
    path = f"{OUTPUT_DIR}/meme_retro.png"
    retro.save(path)
    paths.append(path)
    print(f"  ✓ {path}")

    print(f"✅ Создано {len(paths)} мемов")
    return paths

if __name__ == "__main__":
    main()
