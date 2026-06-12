from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import math

app = Ursina()

# Лабиринт:
# D  — дверь 1 (основная, открывается ключами 1,2,3)
# d  — дверь 2 (открывается ключом 1)
# b  — дверь 3 (открывается ключом 2)
# T  — яма
# P  — шипы
# F  — огонь (новый тип ловушки — обжигает, нельзя наступать)
MAZE = [
    "###################",
    "#S        #       #",
    "# ####### # ##### #",
    "# #     # #     # #",
    "# # ### # ##### # #",
    "# # # 1 #   d   # #",
    "# # ### ####### # #",
    "# #         F   # #",
    "# ##### ##P## # # #",
    "#       #   # # T #",
    "####### # # # # # #",
    "#     # # #   # # #",
    "# ### # # ##### # #",
    "# # 2 #T# F b   # #",
    "# # ### # ####### #",
    "# #     # #       #",
    "# ##P## # # ##F## #",
    "#       3 D     # E",
    "###################",
]

CELL   = 3
WALL_H = 3
PIT_D  = 8

keys_collected = 0
KEYS_NEEDED    = 3
game_active    = True
_resetting     = False
t_elapsed      = 0.0

key_entities = []
door_ent     = None   # главная дверь (нужны все 3 ключа)
door2_ent    = None   # дверь 2 (нужен ключ 1)
door3_ent    = None   # дверь 3 (нужен ключ 2)
exit_ent     = None
trap_zones   = []
spike_tops   = []
fire_entities = []
start_pos    = Vec3(CELL, 2, CELL)

Sky()

dl = DirectionalLight()
dl.color = color.white
dl.look_at(Vec3(1, -1, 1))

dl2 = DirectionalLight()
dl2.color = color.blue
dl2.look_at(Vec3(-1, 1, -1))

pl = PointLight()
pl.color = color.yellow
pl.position = Vec3(CELL, 2, CELL)

# --- Звуки (генерируем простые beep-звуки программно через Audio) ---
# Ursina поддерживает Audio с синтезированными звуками через tone
def play_sound(freq=440, dur=0.15):
    """Простой звуковой сигнал через встроенный Audio Ursina."""
    try:
        a = Audio('coin', autoplay=True, volume=0.5)
    except Exception:
        pass  # Если звуковой файл не найден — молча пропускаем

def play_key_sound():
    try:
        Audio('coin', autoplay=True, volume=0.6)
    except Exception:
        pass

def play_door_sound():
    try:
        Audio('phaser', autoplay=True, volume=0.5)
    except Exception:
        pass

def play_trap_sound():
    try:
        Audio('hit', autoplay=True, volume=0.7)
    except Exception:
        pass

def play_win_sound():
    try:
        Audio('success', autoplay=True, volume=0.8)
    except Exception:
        pass

rows = len(MAZE)
cols = max(len(r) for r in MAZE)

pit_cells = set()
for ri, row in enumerate(MAZE):
    for ci, ch in enumerate(row):
        if ch == 'T':
            pit_cells.add((ri, ci))

for ri, row in enumerate(MAZE):
    for ci, ch in enumerate(row):
        x = ci * CELL
        z = ri * CELL

        # Пол под всеми клетками кроме ям
        if ch != '#' and (ri, ci) not in pit_cells:
            tile_color = color.dark_gray if (ri + ci) % 2 == 0 else color.brown
            Entity(model='cube', color=tile_color,
                   scale=(CELL, 0.2, CELL),
                   position=(x, 0, z), collider='box')

        if ch == '#':
            wall_color = color.gray if ri % 2 == 0 else color.dark_gray
            Entity(model='cube', color=wall_color,
                   scale=(CELL, WALL_H, CELL),
                   position=(x, WALL_H/2, z), collider='box')

        elif ch == 'S':
            start_pos = Vec3(x, 2, z)
            Entity(model='cube', color=color.lime,
                   scale=(CELL, 0.25, CELL),
                   position=(x, 0.02, z))

        elif ch in ('1', '2', '3'):
            idx = int(ch) - 1
            clr = [color.yellow, color.cyan, color.magenta][idx]
            Entity(model='cube', color=color.orange,
                   scale=(CELL*0.85, 0.18, CELL*0.85),
                   position=(x, 0.12, z))
            k = Entity(model='cube', color=clr,
                       scale=0.55, position=(x, 1.35, z),
                       collider='sphere')
            k.key_index = idx
            key_entities.append(k)

        elif ch == 'D':
            # Главная дверь — нужны все 3 ключа
            door_ent = Entity(model='cube', color=color.orange,
                              scale=(0.4, WALL_H, CELL),
                              position=(x, WALL_H/2, z), collider='box')
            door_ent.door_type = 'main'

        elif ch == 'd':
            # Дверь 2 — открывается ключом 1
            door2_ent = Entity(model='cube', color=color.yellow,
                               scale=(0.4, WALL_H, CELL),
                               position=(x, WALL_H/2, z), collider='box')
            door2_ent.door_type = 'key1'
            # Подсказка над дверью
            Entity(model='cube', color=color.yellow,
                   scale=(CELL*0.5, 0.15, 0.2),
                   position=(x, WALL_H+0.3, z))

        elif ch == 'b':
            # Дверь 3 — открывается ключом 2
            door3_ent = Entity(model='cube', color=color.cyan,
                               scale=(0.4, WALL_H, CELL),
                               position=(x, WALL_H/2, z), collider='box')
            door3_ent.door_type = 'key2'
            Entity(model='cube', color=color.cyan,
                   scale=(CELL*0.5, 0.15, 0.2),
                   position=(x, WALL_H+0.3, z))

        elif ch == 'E':
            exit_ent = Entity(model='cube', color=color.green,
                              scale=(CELL, WALL_H, CELL),
                              position=(x, WALL_H/2, z),
                              collider='box', alpha=0.5)
            Entity(model='cube', color=color.lime,
                   scale=(CELL, 0.25, CELL),
                   position=(x, 0.02, z))

        elif ch == 'T':
            # Ловушка-яма
            Entity(model='cube', color=color.black,
                   scale=(CELL, PIT_D, CELL),
                   position=(x, -PIT_D/2, z))
            Entity(model='cube', color=color.red,
                   scale=(CELL, 0.25, CELL),
                   position=(x, -PIT_D+0.15, z))
            trap_zones.append((x, z, 'pit'))

        elif ch == 'P':
            # Ловушка-шипы
            Entity(model='cube', color=color.red,
                   scale=(CELL, 0.06, CELL),
                   position=(x, 0.22, z))
            for sx, sz in [(-0.7, 0), (0, 0), (0.7, 0)]:
                Entity(model='cube', color=color.light_gray,
                       scale=(0.28, 0.7, 0.28),
                       position=(x+sx, 0.55, z+sz))
                top = Entity(model='cube', color=color.red,
                             scale=(0.15, 0.2, 0.15),
                             position=(x+sx, 1.0, z+sz))
                spike_tops.append(top)
            trap_zones.append((x, z, 'spike'))

        elif ch == 'F':
            # Ловушка-огонь (новый тип)
            # Основание — тёмное
            Entity(model='cube', color=color.black,
                   scale=(CELL, 0.15, CELL),
                   position=(x, 0.1, z))
            # Три "языка" пламени
            for fx, fz in [(-0.5, 0), (0.5, 0), (0, -0.5)]:
                flame = Entity(model='cube', color=color.orange,
                               scale=(0.4, 1.1, 0.4),
                               position=(x+fx, 0.75, z+fz))
                tip = Entity(model='cube', color=color.yellow,
                             scale=(0.2, 0.5, 0.2),
                             position=(x+fx, 1.45, z+fz))
                fire_entities.append((flame, tip))
            trap_zones.append((x, z, 'fire'))

Entity(model='plane', color=color.dark_gray,
       scale=(cols*CELL, 1, rows*CELL),
       position=(cols*CELL//2, WALL_H, rows*CELL//2),
       rotation=(180, 0, 0))

player = FirstPersonController(
    position=start_pos,
    speed=6, jump_height=4, gravity=1,
)

keys_txt = Text(text='Ключи: 0 / 3',
                position=(-0.85, 0.45), scale=1.6, color=color.white)
Text(text='WASD движение  |  Пробел — прыжок через шипы  |  E — дверь  |  R — возродиться',
     position=(0, -0.46), origin=(0, 0), scale=1.1, color=color.white)

# Подсказки о дверях
hint_txt = Text(text='Жёлтая дверь: ключ 1  |  Голубая дверь: ключ 2  |  Оранжевая дверь: все ключи',
                position=(0, -0.42), origin=(0, 0), scale=0.9, color=color.light_gray)

msg_txt = Text(text='', origin=(0, 0), scale=2.5,
               color=color.white, visible=False)

def show_msg(text, col, dur=2.5):
    msg_txt.text    = text
    msg_txt.color   = col
    msg_txt.visible = True
    invoke(lambda: setattr(msg_txt, 'visible', False), delay=dur)


def update():
    global keys_collected, game_active, _resetting, t_elapsed

    if not game_active or _resetting:
        return

    t_elapsed += time.dt

    # Анимация ключей
    for k in key_entities:
        if k.enabled:
            k.rotation_y += 90 * time.dt
            k.y = 1.35 + math.sin(t_elapsed * 2 + k.key_index) * 0.13

    # Мерцание острий шипов
    for i, top in enumerate(spike_tops):
        top.color = color.red if math.sin(t_elapsed * 4 + i) > 0 else color.orange

    # Анимация огня — мерцание и покачивание
    for i, (flame, tip) in enumerate(fire_entities):
        phase = math.sin(t_elapsed * 6 + i * 1.3)
        flame.color = color.orange if phase > 0 else color.red
        tip.color   = color.yellow if phase > 0 else color.orange
        flame.scale_y = 1.1 + phase * 0.2
        tip.scale_y   = 0.5 + phase * 0.1

    # Подбор ключей
    for k in key_entities:
        if not k.enabled:
            continue
        dx = player.x - k.x
        dz = player.z - k.z
        if dx*dx + dz*dz < 2.5**2:
            keys_collected += 1
            k.enabled = False
            keys_txt.text  = f'Ключи: {keys_collected} / 3'
            keys_txt.color = color.yellow
            play_key_sound()
            msgs = [
                'Ключ 1 подобран!\nТеперь можешь открыть ЖЁЛТУЮ дверь!\nЕщё 2 ключа осталось!',
                'Ключ 2 подобран!\nТеперь можешь открыть ГОЛУБУЮ дверь!\nОстался последний ключ!',
                'Все 3 ключа собраны!\nНайди ОРАНЖЕВУЮ дверь и нажми E!',
            ]
            show_msg(msgs[keys_collected - 1], color.yellow, 3.5)
            break

    # --- Открытие дверей ---
    # Дверь 2 (жёлтая) — нужен хотя бы ключ 1 (keys_collected >= 1)
    if door2_ent and door2_ent.enabled:
        dx = player.x - door2_ent.x
        dz = player.z - door2_ent.z
        if dx*dx + dz*dz < 3.5**2 and held_keys['e']:
            if keys_collected >= 1:
                door2_ent.enabled = False
                play_door_sound()
                show_msg('Жёлтая дверь открыта!', color.yellow, 2)
            else:
                show_msg('Нужен хотя бы 1 ключ!', color.red, 2)

    # Дверь 3 (голубая) — нужны хотя бы 2 ключа
    if door3_ent and door3_ent.enabled:
        dx = player.x - door3_ent.x
        dz = player.z - door3_ent.z
        if dx*dx + dz*dz < 3.5**2 and held_keys['e']:
            if keys_collected >= 2:
                door3_ent.enabled = False
                play_door_sound()
                show_msg('Голубая дверь открыта!', color.cyan, 2)
            else:
                need = 2 - keys_collected
                show_msg(f'Нужно ещё {need} ключей!', color.red, 2)

    # Главная дверь (оранжевая) — нужны все 3 ключа
    if door_ent and door_ent.enabled:
        dx = player.x - door_ent.x
        dz = player.z - door_ent.z
        if dx*dx + dz*dz < 3.5**2 and held_keys['e']:
            if keys_collected >= KEYS_NEEDED:
                door_ent.enabled = False
                play_door_sound()
                show_msg('Главная дверь открыта!\nИди к зелёному выходу!', color.orange, 3)
            else:
                need = KEYS_NEEDED - keys_collected
                show_msg(f'Нужно ещё {need} ключей!', color.red, 2)

    # Победа
    if exit_ent and exit_ent.enabled:
        dx = player.x - exit_ent.x
        dz = player.z - exit_ent.z
        if dx*dx + dz*dz < CELL**2:
            do_win()

    # Ямы
    if player.y < -0.5:
        for (tx, tz, ttype) in trap_zones:
            if ttype == 'pit':
                if abs(player.x-tx) < CELL*0.6 and abs(player.z-tz) < CELL*0.6:
                    do_trap('pit')
                    return
        if player.y < -PIT_D + 2:
            do_trap('pit')

    # Шипы — урон только если игрок на земле (y < 1.2)
    for (tx, tz, ttype) in trap_zones:
        if ttype == 'spike':
            if abs(player.x - tx) < CELL * 0.4 and abs(player.z - tz) < CELL * 0.4:
                if player.y < 1.2:
                    do_trap('spike')
                    return

    # Огонь — урон при любом касании (нельзя перепрыгнуть, нужно обходить)
    for (tx, tz, ttype) in trap_zones:
        if ttype == 'fire':
            if abs(player.x - tx) < CELL * 0.45 and abs(player.z - tz) < CELL * 0.45:
                if player.y < 2.0:
                    do_trap('fire')
                    return


def do_win():
    global game_active
    game_active     = False
    player.enabled  = False
    play_win_sound()
    msg_txt.text    = 'ПОБЕДА!\nВы вышли из лабиринта!'
    msg_txt.color   = color.yellow
    msg_txt.visible = True


def do_trap(ttype='pit'):
    global _resetting
    if _resetting:
        return
    _resetting = True
    play_trap_sound()
    texts = {
        'pit':   ('Вы упали в яму!\nR — возродиться', color.red),
        'spike': ('Вы напоролись на шипы!\nЧерез шипы надо ПРЫГАТЬ (Пробел)!\nR — возродиться', color.orange),
        'fire':  ('Вы сгорели в огне!\nОгонь нужно ОБХОДИТЬ стороной!\nR — возродиться', color.orange),
    }
    t, c = texts[ttype]
    msg_txt.text    = t
    msg_txt.color   = c
    msg_txt.visible = True


def input(key):
    global _resetting
    if key == 'r' and _resetting:
        msg_txt.visible = False
        player.position = start_pos
        _resetting      = False
    if key == 'escape':
        application.quit()


app.run()