"""
🐱 CAT PIL PROJECT — Главный запускатор
Генерирует все изображения проекта
"""

import os
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 50)
print("🐱  CAT PIL PROJECT — Генератор котовых изображений")
print("=" * 50)

from meme_generator import main as gen_memes
from textures import main as gen_textures
from avatar_generator import main as gen_avatars
from filters import main as gen_filters

print("\n📁 ЧАСТЬ 1: Мемы")
meme_paths = gen_memes()

print("\n📁 ЧАСТЬ 1: Текстуры")
texture_paths = gen_textures()

print("\n📁 ЧАСТЬ 2: Аватарки")
avatar_paths = gen_avatars()

print("\n📁 ЧАСТЬ 2: Фильтры")
filter_paths, _ = gen_filters()

print("\n" + "=" * 50)
print("✅ Все изображения сгенерированы!")
print(f"   Мемов:    {len(meme_paths)}")
print(f"   Текстур:  {len(texture_paths)}")
print(f"   Аватарок: {len(avatar_paths)}")
print(f"   Фильтров: {len(filter_paths)}")
print("=" * 50)
