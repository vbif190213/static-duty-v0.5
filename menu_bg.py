"""
Фон главного меню: ночная дорога и едущий служебный фургон «Эфир-7».
Расположен далеко по X (MENU_X = 320), чтобы не пересекаться с коридором и офисом.
"""
import math
import random
from panda3d.core import LColor
from config import E, Entity, color, Vec3, destroy

MENU_X = 320.0


class MenuBackground:
    def __init__(self):
        self.root = Entity(position=(MENU_X, 0, 0), model=None)
        self.t = 0.0
        self.speed = 21.0
        self.dashes = []
        self.poles = []
        self.wheels = []
        self.beacon = None
        self.headlight_l = None
        self.headlight_r = None
        self.beam_l = None
        self.beam_r = None
        self.truck_root = None
        self._build()

    def _bx(self, rgb, pos, scale, parent=None, collider=None):
        p = (pos[0] + MENU_X, pos[1], pos[2]) if parent is None else pos
        e = E(rgb, p, scale, parent=parent, collider=collider)
        return e

    def _build(self):
        # --- ДОРОГА ---
        self._bx((14, 17, 20), (0, -0.12, 0), (14.0, 0.2, 190.0))
        # обочины
        self._bx((22, 28, 22), (-6.2, 0.02, 0), (1.4, 0.08, 190.0))
        self._bx((22, 28, 22), (6.2, 0.02, 0), (1.4, 0.08, 190.0))
        # сплошные боковые линии
        self._bx((90, 90, 82), (-4.4, 0.02, 0), (0.12, 0.02, 190.0))
        self._bx((90, 90, 82), (4.4, 0.02, 0), (0.12, 0.02, 190.0))

        # пунктирные линии (двигаются навстречу)
        for i in range(18):
            z = -72.0 + i * 8.0
            d1 = self._bx((135, 135, 120), (0.0, 0.025, z), (0.14, 0.02, 3.2))
            self.dashes.append(d1)

        # столбы и силуэты деревьев вдоль дороги
        for i in range(10):
            z = -68.0 + i * 14.0
            for side in (-1, 1):
                # столб
                pole = self._bx((28, 32, 30), (side * 6.0, 1.8, z), (0.16, 3.6, 0.16))
                # перекладина
                arm = self._bx((26, 30, 28), (side * 5.4, 3.4, z), (1.2, 0.10, 0.10))
                # тёмное дерево позади
                tree = self._bx((10, 18, 12), (side * 9.0, 2.2, z + 3.0), (1.4, 4.4, 1.4))
                self.poles.append((pole, 6.0, 1.8, 0.16, 3.6, 0.16))
                self.poles.append((arm, 5.4, 3.4, 1.2, 0.10, 0.10))
                self.poles.append((tree, 9.0, 2.2, 1.4, 4.4, 1.4))

        # ====================================================
        #  ГРУЗОВИК «ЭФИР-7» (смотрит вперёд по +Z)
        # ====================================================
        tr = Entity(position=(MENU_X, 0, 0), model=None)
        self.truck_root = tr

        # рама / шасси
        self._bx((36, 40, 44), (0, 0.56, 0), (1.92, 0.34, 4.45), parent=tr)
        # бамперы
        self._bx((88, 92, 94), (0, 0.55, 2.65), (2.0, 0.16, 0.16), parent=tr)
        self._bx((75, 78, 80), (0, 0.55, -2.28), (2.0, 0.16, 0.16), parent=tr)

        # грузовой кузов (будка)
        self._bx((198, 194, 170), (0, 1.82, -0.62), (2.16, 2.14, 3.05), parent=tr)
        # красная полоса на будке
        self._bx((158, 38, 36), (0, 1.58, -0.62), (2.19, 0.26, 3.08), parent=tr)
        # грязная крыша / ржавчина
        self._bx((120, 118, 104), (0, 2.90, -0.62), (2.0, 0.05, 2.85), parent=tr)
        self._bx((94, 84, 70), (0.5, 2.91, -1.1), (0.7, 0.06, 0.9), parent=tr)
        # задние двери
        self._bx((82, 76, 66), (0, 1.75, -2.16), (1.86, 1.86, 0.04), parent=tr)
        self._bx((26, 26, 28), (0, 1.75, -2.19), (0.04, 1.80, 0.03), parent=tr)
        # табличка «ЭФИР-7» на борту (светлая плашка + тёмные штрихи)
        self._bx((230, 226, 200), (1.095, 2.15, -0.4), (0.02, 0.34, 0.95), parent=tr)
        self._bx((140, 34, 34), (1.10, 2.15, -0.4), (0.025, 0.10, 0.78), parent=tr)

        # кабина
        self._bx((46, 68, 52), (0, 1.48, 1.52), (1.96, 1.66, 1.42), parent=tr)
        # капот
        self._bx((42, 62, 48), (0, 1.02, 2.32), (1.84, 0.86, 0.62), parent=tr)
        # решётка радиатора
        self._bx((22, 24, 24), (0, 1.04, 2.64), (1.1, 0.38, 0.04), parent=tr)
        # лобовое стекло
        self._bx((52, 92, 102), (0, 1.86, 2.19), (1.62, 0.54, 0.06), parent=tr)
        # боковые стёкла
        self._bx((44, 78, 88), (0.97, 1.86, 1.62), (0.04, 0.48, 0.66), parent=tr)
        self._bx((44, 78, 88), (-0.97, 1.86, 1.62), (0.04, 0.48, 0.66), parent=tr)

        # фары
        self.headlight_l = self._bx((255, 242, 168), (-0.68, 1.02, 2.64), (0.28, 0.20, 0.06), parent=tr)
        self.headlight_r = self._bx((255, 242, 168), (0.68, 1.02, 2.64), (0.28, 0.20, 0.06), parent=tr)
        # лучи света на асфальте
        self.beam_l = self._bx((76, 74, 46), (-0.68, 0.03, 5.2), (0.55, 0.02, 4.4), parent=tr)
        self.beam_r = self._bx((76, 74, 46), (0.68, 0.03, 5.2), (0.55, 0.02, 4.4), parent=tr)

        # задние фонари
        self._bx((210, 34, 34), (-0.82, 1.06, -2.18), (0.22, 0.22, 0.05), parent=tr)
        self._bx((210, 34, 34), (0.82, 1.06, -2.18), (0.22, 0.22, 0.05), parent=tr)

        # мигалка на крыше
        self.beacon = self._bx((240, 180, 45), (0, 2.98, 1.55), (0.34, 0.14, 0.34), parent=tr)
        # антенна
        self._bx((20, 20, 24), (-0.7, 2.65, 1.2), (0.03, 1.1, 0.03), parent=tr)

        # колёса (крутящиеся пивоты)
        wheel_positions = [
            (-1.03, 0.38, 1.58), (1.03, 0.38, 1.58),
            (-1.03, 0.38, -1.25), (1.03, 0.38, -1.25),
        ]
        for wx, wy, wz in wheel_positions:
            pivot = Entity(parent=tr, position=(wx, wy, wz), model=None)
            # шина
            E((20, 20, 22), (0, 0, 0), (0.26, 0.74, 0.74), parent=pivot)
            # диск + метка для видимого вращения
            E((92, 96, 98), (0, 0, 0), (0.28, 0.34, 0.34), parent=pivot)
            E((135, 140, 140), (0, 0, 0), (0.29, 0.12, 0.64), parent=pivot)
            self.wheels.append(pivot)

        # стартовая позиция камеры в меню
        self._place_camera(player=None)

    def _place_camera(self, player):
        if player is None:
            return
        t = self.t
        # фронтальный 3/4 ракурс: камера спереди-справа смотрит на кабину и фары
        cam_x = MENU_X + 4.3 + math.sin(t * 0.45) * 0.25
        cam_y = 1.95 + math.sin(t * 1.1) * 0.05
        cam_z = 6.4 + math.cos(t * 0.35) * 0.25

        target_x = MENU_X
        target_z = 0.35
        dx = target_x - cam_x
        dz = target_z - cam_z
        yaw = math.degrees(math.atan2(dx, dz))

        player.position = Vec3(cam_x, cam_y - 2.0, cam_z)
        player.rotation_y = yaw
        if hasattr(player, 'camera_pivot'):
            player.camera_pivot.rotation_x = -6.0

    def update(self, dt, player=None):
        self.t += dt
        move = self.speed * dt

        # бегущая разметка
        for d in self.dashes:
            z = d.z - move
            if z < -74.0:
                z += 144.0
            d.position = Vec3(MENU_X, 0.025, z)

        # бегущие столбы и деревья
        for item in self.poles:
            ent, ox, oy, sx, sy, sz = item
            z = ent.z - move
            if z < -76.0:
                z += 140.0
            ent.position = Vec3(MENU_X + ox, oy, z)

        # покачивание фургона
        if self.truck_root:
            bounce = math.sin(self.t * 13.0) * 0.025 + math.sin(self.t * 21.0) * 0.012
            self.truck_root.position = Vec3(MENU_X, bounce, 0.0)
            self.truck_root.rotation_z = math.sin(self.t * 2.2) * 1.2
            self.truck_root.rotation_x = math.sin(self.t * 1.8) * 0.8

        # вращение колёс
        for w in self.wheels:
            w.rotation_x = (w.rotation_x + 720.0 * dt) % 360.0

        # мигалка
        if self.beacon:
            phase = int(self.t * 4.0) % 2
            if phase == 0:
                self.beacon.setColor(LColor(0.96, 0.72, 0.18, 1.0))
            else:
                self.beacon.setColor(LColor(0.25, 0.16, 0.04, 1.0))

        # лёгкое мерцание фар
        if self.headlight_l and self.headlight_r:
            k = 0.88 + 0.12 * math.sin(self.t * 27.0)
            try:
                self.headlight_l.setColor(LColor(1.0 * k, 0.95 * k, 0.66 * k, 1.0))
                self.headlight_r.setColor(LColor(1.0 * k, 0.95 * k, 0.66 * k, 1.0))
            except Exception:
                pass

        self._place_camera(player)