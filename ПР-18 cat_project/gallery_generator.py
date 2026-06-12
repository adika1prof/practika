"""
Генератор HTML-галереи с котовыми изображениями
"""
import base64, os

OUTPUT_DIR = "output"

def img_to_b64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

def generate_gallery():
    sections = [
        ("memes",    "🐱 Мемы",       "output/memes",    "Котовые мемы с классическими фразами, deep-fried и ретро стилями"),
        ("textures", "🎨 Текстуры",   "output/textures", "Процедурные текстуры: шахматка, градиент, звёздное небо, киберпанк"),
        ("avatars",  "🏷️ Аватарки",   "output/avatars",  "Генератор аватарок: базовые, cyberpunk, pixel-art, RPG guild"),
        ("filters",  "🔮 Фильтры",    "output/filters",  "Цветовые фильтры реализованы через попиксельный обход"),
    ]

    label_map = {
        "meme_01.png": "Понедельник утром",
        "meme_02.png": "Диван никуда не делся",
        "meme_03.png": "Кот знает правду",
        "meme_04.png": "Ожидание vs реальность",
        "meme_05.png": "Дай мне поесть",
        "meme_06.png": "Это мой дом",
        "meme_deep_fried.png": "Deep Fried",
        "meme_retro.png": "Ретро-стиль",
        "checkerboard.png": "Шахматная доска",
        "gradient.png": "Градиент",
        "grid.png": "Клетчатая сетка",
        "starry_sky.png": "Звёздное небо",
        "cyberpunk_grid.png": "Киберпанк-сетка",
        "dungeon_map.png": "Dungeon Map",
        "source_cat.png": "Исходник",
        "grayscale_avg.png": "Серый (среднее)",
        "grayscale_lum.png": "Серый (яркость)",
        "inversion.png": "Инверсия",
        "sepia.png": "Сепия",
    }

    sections_html = ""
    for sec_id, sec_title, sec_dir, sec_desc in sections:
        files = sorted(f for f in os.listdir(sec_dir) if f.endswith(".png"))
        cards = ""
        for fname in files:
            fpath = os.path.join(sec_dir, fname)
            b64 = img_to_b64(fpath)
            label = label_map.get(fname, fname.replace(".png","").replace("_"," ").title())
            cards += f"""
            <div class="card">
                <div class="card-img-wrap">
                    <img src="data:image/png;base64,{b64}" alt="{label}" loading="lazy">
                    <div class="card-overlay"><span>🐾 {label}</span></div>
                </div>
                <div class="card-label">{label}</div>
            </div>"""

        sections_html += f"""
        <section class="section" id="{sec_id}">
            <div class="section-header">
                <h2>{sec_title}</h2>
                <p class="section-desc">{sec_desc}</p>
            </div>
            <div class="grid">{cards}
            </div>
        </section>"""

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🐱 Cat PIL Gallery</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@400;500&display=swap');

  :root {{
    --bg: #0d0a08;
    --surface: #1a1510;
    --surface2: #231c15;
    --accent: #e8a050;
    --accent2: #c8603a;
    --text: #f0e0c8;
    --text-muted: #9a8070;
    --border: #3a2e20;
    --card-radius: 14px;
    --shadow: 0 8px 32px rgba(0,0,0,0.6);
  }}

  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    background: var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
    min-height: 100vh;
    overflow-x: hidden;
  }}

  /* Stars bg */
  body::before {{
    content: '';
    position: fixed; inset: 0;
    background-image:
      radial-gradient(1px 1px at 15% 20%, rgba(255,200,100,.4) 0%, transparent 100%),
      radial-gradient(1px 1px at 75% 10%, rgba(255,200,100,.3) 0%, transparent 100%),
      radial-gradient(1px 1px at 45% 80%, rgba(255,200,100,.3) 0%, transparent 100%),
      radial-gradient(1px 1px at 85% 60%, rgba(255,200,100,.2) 0%, transparent 100%),
      radial-gradient(1px 1px at 25% 50%, rgba(255,200,100,.2) 0%, transparent 100%);
    pointer-events: none;
    z-index: 0;
  }}

  /* HEADER */
  header {{
    position: relative; z-index: 1;
    text-align: center;
    padding: 70px 20px 50px;
    background: linear-gradient(180deg, rgba(232,160,80,.08) 0%, transparent 100%);
    border-bottom: 1px solid var(--border);
  }}

  .hero-cat {{
    font-size: 72px;
    line-height: 1;
    margin-bottom: 16px;
    display: block;
    animation: float 3s ease-in-out infinite;
  }}

  @keyframes float {{
    0%,100% {{ transform: translateY(0); }}
    50% {{ transform: translateY(-10px); }}
  }}

  header h1 {{
    font-family: 'Playfair Display', serif;
    font-size: clamp(2.2rem, 6vw, 4rem);
    font-weight: 900;
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent2) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.02em;
  }}

  header p {{
    margin-top: 12px;
    color: var(--text-muted);
    font-size: 1.05rem;
    letter-spacing: 0.05em;
  }}

  /* NAV */
  nav {{
    position: sticky; top: 0; z-index: 100;
    display: flex; justify-content: center; gap: 8px;
    padding: 14px 20px;
    background: rgba(13,10,8,.92);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
    flex-wrap: wrap;
  }}

  nav a {{
    color: var(--text-muted);
    text-decoration: none;
    padding: 7px 18px;
    border-radius: 99px;
    font-size: .9rem;
    font-weight: 500;
    border: 1px solid transparent;
    transition: all .2s;
  }}

  nav a:hover {{
    color: var(--accent);
    border-color: var(--accent);
    background: rgba(232,160,80,.08);
  }}

  /* SECTIONS */
  .section {{
    position: relative; z-index: 1;
    max-width: 1400px;
    margin: 0 auto;
    padding: 60px 24px;
    border-bottom: 1px solid var(--border);
  }}

  .section-header {{
    margin-bottom: 32px;
  }}

  .section-header h2 {{
    font-family: 'Playfair Display', serif;
    font-size: clamp(1.6rem, 4vw, 2.4rem);
    color: var(--accent);
    font-weight: 700;
  }}

  .section-desc {{
    margin-top: 8px;
    color: var(--text-muted);
    font-size: .95rem;
  }}

  /* GRID */
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 20px;
  }}

  /* CARD */
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--card-radius);
    overflow: hidden;
    transition: transform .25s, box-shadow .25s, border-color .25s;
    cursor: pointer;
  }}

  .card:hover {{
    transform: translateY(-6px) scale(1.02);
    box-shadow: var(--shadow), 0 0 0 1px var(--accent);
    border-color: var(--accent);
  }}

  .card-img-wrap {{
    position: relative;
    overflow: hidden;
    aspect-ratio: 1;
    background: var(--surface2);
  }}

  .card-img-wrap img {{
    width: 100%; height: 100%;
    object-fit: cover;
    display: block;
    transition: transform .4s;
  }}

  .card:hover .card-img-wrap img {{
    transform: scale(1.08);
  }}

  .card-overlay {{
    position: absolute; inset: 0;
    background: rgba(232,160,80,.85);
    display: flex; align-items: center; justify-content: center;
    opacity: 0;
    transition: opacity .25s;
    font-weight: 700;
    font-size: 1rem;
    color: #1a1510;
  }}

  .card:hover .card-overlay {{ opacity: 1; }}

  .card-label {{
    padding: 10px 14px;
    font-size: .85rem;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  /* FOOTER */
  footer {{
    position: relative; z-index: 1;
    text-align: center;
    padding: 40px 20px;
    color: var(--text-muted);
    font-size: .85rem;
  }}

  footer span {{ color: var(--accent); }}

  /* Responsive */
  @media (max-width: 600px) {{
    .grid {{ grid-template-columns: repeat(2, 1fr); gap: 12px; }}
  }}

  /* Lightbox */
  #lightbox {{
    display: none;
    position: fixed; inset: 0; z-index: 999;
    background: rgba(0,0,0,.92);
    align-items: center; justify-content: center;
    cursor: zoom-out;
  }}
  #lightbox.open {{ display: flex; }}
  #lightbox img {{
    max-width: 90vw; max-height: 90vh;
    border-radius: 12px;
    box-shadow: 0 0 60px rgba(232,160,80,.3);
    animation: pop .2s ease;
  }}
  @keyframes pop {{
    from {{ transform: scale(.85); opacity: 0; }}
    to   {{ transform: scale(1);   opacity: 1; }}
  }}
</style>
</head>
<body>

<header>
  <span class="hero-cat">🐱</span>
  <h1>Cat PIL Gallery</h1>
  <p>Практическая работа — генерация изображений через Pillow</p>
</header>

<nav>
  <a href="#memes">🐱 Мемы</a>
  <a href="#textures">🎨 Текстуры</a>
  <a href="#avatars">🏷️ Аватарки</a>
  <a href="#filters">🔮 Фильтры</a>
</nav>

{sections_html}

<footer>
  Сделано с <span>♥</span> и Pillow &nbsp;|&nbsp; PIL Cat Project 2025
</footer>

<div id="lightbox">
  <img id="lb-img" src="" alt="">
</div>

<script>
  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lb-img');

  document.querySelectorAll('.card-img-wrap img').forEach(img => {{
    img.addEventListener('click', e => {{
      e.stopPropagation();
      lbImg.src = img.src;
      lb.classList.add('open');
    }});
  }});

  lb.addEventListener('click', () => lb.classList.remove('open'));
  document.addEventListener('keydown', e => {{ if(e.key==='Escape') lb.classList.remove('open'); }});
</script>

</body>
</html>"""

    path = f"{OUTPUT_DIR}/gallery.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ Галерея сохранена: {path}")
    return path

if __name__ == "__main__":
    generate_gallery()
