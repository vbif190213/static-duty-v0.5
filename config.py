from panda3d.core import loadPrcFileData, LColor

loadPrcFileData('', 'depth-bits 24')
loadPrcFileData('', 'color-bits 8 8 8')
loadPrcFileData('', 'multisamples 0')
loadPrcFileData('', 'framebuffer-multisample 0')

from ursina import *
import random
import math
import json
import os

SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'settings.json')
ACH_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'achievements.json')

DEFAULT_SETTINGS = {
    'fullscreen': False,
    'far_plane': 150,
    'fov': 85,
    'sens': 1.0,
    'invert_y': False,
    'flicker': True,
    'danger_overlay': True,
    'brightness': 'normal',
    'show_controls': True,
}

settings = dict(DEFAULT_SETTINGS)

ACHIEVEMENTS = [
    ('first_exit', 'НОЧНАЯ СМЕНА', 'Выехать из офиса «Эфир» в подъезд.'),
    ('office_ready', 'ПОЛНАЯ ЭКИПИРОВКА', 'Взять в офисе фонарь, батарейки, рацию и банки.'),
    ('no_flashlight', 'В ТЕМНОТЕ', 'Выйти на смену без фонаря.'),
    ('light_zone', 'ЭЛЕКТРИК', 'Включить свет хотя бы в одной зоне выключателем.'),
    ('survive_mimic', 'НЕ СМОТРЕТЬ В ГЛАЗОК', 'Пережить нападение Абонента в ЩИТОВОЙ.'),
    ('survive_glushilka', 'ВНЕ ЭФИРА', 'Переждать волну Глушилки в ЩИТОВОЙ.'),
    ('stun_montazhnik', 'КАБЕЛЬЩИК', 'Оглушить Монтажника брошенной банкой.'),
    ('director_banished', 'СИГНАЛ ПОТЕРЯН', 'Заставить Диктора исчезнуть в ЩИТОВОЙ.'),
    ('night_1', 'СМЕНА 1 ЗАКРЫТА', 'Закрыть первую ночную смену.'),
    ('night_2', 'СМЕНА 2 ЗАКРЫТА', 'Закрыть вторую ночную смену.'),
    ('night_3', 'СМЕНА 3 ЗАКРЫТА', 'Закрыть третью ночную смену.'),
    ('family_case', 'СЕМЕЙНОЕ ДЕЛО', 'Осмотреть фото, записку Ольги и рисунок Маши.'),
]

unlocked = set()


def load_settings():
    global settings
    try:
        if os.path.exists(SETTINGS_PATH):
            with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for k, v in DEFAULT_SETTINGS.items():
                    if k in data:
                        settings[k] = data[k]
        # полный экран на WGL отключён принудительно
        settings['fullscreen'] = False
    except Exception as e:
        print("[WARN] load_settings:", e)
    return settings


def save_settings():
    try:
        settings['fullscreen'] = False
        with open(SETTINGS_PATH, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[WARN] save_settings:", e)


def reset_settings():
    global settings
    settings = dict(DEFAULT_SETTINGS)
    settings['fullscreen'] = False
    save_settings()
    return settings


def load_achievements():
    global unlocked
    try:
        if os.path.exists(ACH_PATH):
            with open(ACH_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    unlocked = set(data)
    except Exception as e:
        print("[WARN] load_achievements:", e)
    return unlocked


def save_achievements():
    try:
        with open(ACH_PATH, 'w', encoding='utf-8') as f:
            json.dump(sorted(list(unlocked)), f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[WARN] save_achievements:", e)


def unlock_achievement(key):
    if key not in unlocked:
        unlocked.add(key)
        save_achievements()
        return True
    return False


def reset_achievements():
    global unlocked
    unlocked = set()
    save_achievements()


def clamp255(v):
    return max(0, min(255, int(v)))


def paint_static(ent, r, g, b, a=1.0, depth_test=True):
    rr = clamp255(r) / 255.0
    gg = clamp255(g) / 255.0
    bb = clamp255(b) / 255.0

    ent.setShaderOff(100)
    ent.setTextureOff(100)
    ent.setLightOff(100)
    ent.setMaterialOff(100)
    ent.setTransparency(True if a < 1.0 else False)
    ent.setColor(LColor(rr, gg, bb, a))
    ent.setColorScale(LColor(1.0, 1.0, 1.0, 1.0))

    if not depth_test:
        ent.setDepthTest(False)
        ent.setDepthWrite(False)


def set_scale_color(ent, k):
    ent.setColorScale(LColor(k, k, k, 1.0))


def E(rgb=(180, 180, 180), position=(0, 0, 0), scale=(1, 1, 1),
      rotation=(0, 0, 0), collider=None, parent=None, model='cube'):
    e = Entity(model=model, scale=scale)
    if parent is not None:
        e.parent = parent
    e.position = position
    e.rotation = rotation
    if collider is not None:
        e.collider = 'box'
    e._base_rgb = (clamp255(rgb[0]), clamp255(rgb[1]), clamp255(rgb[2]))
    paint_static(e, *rgb)
    return e