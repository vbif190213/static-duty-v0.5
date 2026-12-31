"""
HUD, диалог и меню без UI-квадов.
Кнопки/строки меню рисуются текстом с чёрной обводкой — видны на белом и тёмном фоне.
"""
from ursina import invoke, destroy, Text, Entity, color, camera
from config import (
    settings, save_settings, reset_settings,
    ACHIEVEMENTS, unlocked, reset_achievements
)


class OutlinedText:
    """Текст с чёрной обводкой (4 теневые копии) — читается на любом фоне."""
    def __init__(self, text='', parent=None, position=(0, 0, 0), origin=(0, 0),
                 scale=0.82, color_=color.white, z=-0.02):
        self._enabled = True
        self.shadows = []
        offs = [(-0.0045, -0.0045), (-0.0045, 0.0045),
                (0.0045, -0.0045), (0.0045, 0.0045)]
        for dx, dy in offs:
            s = Text(
                text=text, parent=parent,
                position=(position[0] + dx, position[1] + dy, 0.04),
                origin=origin, scale=scale,
                color=color.rgb(0, 0, 0), z=z + 0.01
            )
            self.shadows.append(s)
        self.main = Text(
            text=text, parent=parent,
            position=(position[0], position[1], 0.04),
            origin=origin, scale=scale, color=color_, z=z
        )

    @property
    def text(self):
        return self.main.text

    @text.setter
    def text(self, v):
        self.main.text = v
        for s in self.shadows:
            s.text = v

    @property
    def color(self):
        return self.main.color

    @color.setter
    def color(self, c):
        self.main.color = c

    @property
    def enabled(self):
        return self._enabled

    @enabled.setter
    def enabled(self, v):
        self._enabled = bool(v)
        self.main.enabled = bool(v)
        for s in self.shadows:
            s.enabled = bool(v)

    @property
    def visible(self):
        return self._enabled

    @visible.setter
    def visible(self, v):
        self.enabled = v

    def show(self):
        self.enabled = True
        self.main.show()
        for s in self.shadows:
            s.show()

    def hide(self):
        self.enabled = False
        self.main.hide()
        for s in self.shadows:
            s.hide()

    def destroy(self):
        try:
            destroy(self.main)
        except Exception:
            pass
        for s in self.shadows:
            try:
                destroy(s)
            except Exception:
                pass


class HUD:
    def __init__(self):
        # Заглушки вместо квадов
        self.top_bar = Entity(parent=camera.ui, enabled=False)
        self.top_bar.visible = False
        self.danger_quad = Entity(parent=camera.ui, enabled=False)
        self.danger_quad.visible = False

        self.signal_text = Text(
            text='СИГНАЛ: 15%', parent=camera.ui,
            position=(-0.85, 0.46), scale=1.0,
            color=color.rgb(90, 210, 120), z=-0.1
        )
        self.radio_text = Text(
            text='РАДИО: 81.0 FM', parent=camera.ui,
            position=(-0.85, 0.40), scale=0.95,
            color=color.rgb(90, 210, 120), z=-0.1
        )
        self.jobs_text = Text(
            text='КВ 0/12 | СМЕНА 1', parent=camera.ui,
            position=(0.46, 0.46), scale=0.9,
            color=color.rgb(185, 210, 180), z=-0.1
        )
        self.controls_text = Text(
            text='WASD — идти | Shift — бег | E — действие | F — фонарь | '
                 'G — банка | C — дыхание | J — Глушилка | ESC — меню',
            parent=camera.ui, position=(-0.85, -0.48), scale=0.75,
            color=color.rgb(165, 195, 155), z=-0.1
        )
        self.prompt_text = Text(
            text='', parent=camera.ui, origin=(0, 0),
            position=(0, -0.38), scale=1.1,
            color=color.rgb(190, 205, 120), z=-0.1
        )
        self.msg_text = Text(
            text='', parent=camera.ui, origin=(0, 0),
            position=(0, 0.22), scale=1.5,
            color=color.white, z=-0.1
        )
        self.crosshair = Text(
            '+', parent=camera.ui, origin=(0, 0),
            position=(0, 0), scale=1.0,
            color=color.rgba(210, 230, 205, 200), z=-0.15
        )

    def set_danger(self, alpha):
        pass

    def show_message(self, text, col=color.white, delay=2.8):
        self.msg_text.text = text
        self.msg_text.color = col
        invoke(setattr, self.msg_text, 'text', '', delay=delay)


class DialogWindow:
    def __init__(self):
        self.root = Entity(parent=camera.ui, enabled=False)
        self.root.visible = False
        self.bg = Entity(parent=self.root, enabled=False)
        self.bg.visible = False

        self.text = OutlinedText(
            text='', parent=self.root,
            position=(-0.70, 0.06, 0.04), origin=(-0.5, 0.5),
            scale=0.95, color_=color.rgb(225, 240, 215), z=-0.15
        )
        self._opened = False
        self.close()

    @property
    def is_open(self):
        return self._opened

    def open(self, text):
        self._opened = True
        self.root.enabled = True
        self.root.visible = True
        self.root.show()
        self.text.enabled = True
        self.text.show()
        self.text.text = text

    def close(self):
        self._opened = False
        self.text.text = ''
        self.text.hide()
        self.root.enabled = False
        self.root.visible = False
        self.root.hide()


class MenuSystem:
    def __init__(self, on_continue, on_new_game, on_restart,
                 on_main_menu, on_quit, on_apply_settings):
        self.on_continue = on_continue
        self.on_new_game = on_new_game
        self.on_restart = on_restart
        self.on_main_menu = on_main_menu
        self.on_quit = on_quit
        self.on_apply_settings = on_apply_settings

        self.is_open = False
        self.in_main_menu = True
        self.mode = 'MAIN'
        self.selected = 0
        self._status_provider = None
        self.rows = []

        self.root = Entity(parent=camera.ui, enabled=False)
        self.root.visible = False

        self.title_text = OutlinedText(
            text='КАНАЛ 0 — ЗАРЕЧНЫЙ-7', parent=self.root,
            position=(0, 0.36, 0.04), origin=(0, 0),
            scale=1.25, color_=color.rgb(255, 245, 170), z=-0.05
        )
        self.subtitle_text = OutlinedText(
            text='', parent=self.root,
            position=(0, 0.30, 0.04), origin=(0, 0),
            scale=0.82, color_=color.rgb(180, 235, 190), z=-0.05
        )
        self.footer_text = OutlinedText(
            text='', parent=self.root,
            position=(0, -0.41, 0.04), origin=(0, 0),
            scale=0.72, color_=color.rgb(200, 230, 195), z=-0.05
        )

        self._build_main()
        self.close()

    def set_status_provider(self, fn):
        self._status_provider = fn

    def _clear_rows(self):
        for r in self.rows:
            for key in ('label', 'value'):
                try:
                    r[key].destroy()
                except Exception:
                    pass
        self.rows = []

    def _add_row(self, y, label, value, callback):
        label_t = OutlinedText(
            text=label, parent=self.root,
            position=(-0.50, y, 0.04), origin=(-0.5, 0),
            scale=0.82, color_=color.rgb(215, 240, 205), z=-0.02
        )
        value_t = OutlinedText(
            text=value, parent=self.root,
            position=(0.50, y, 0.04), origin=(0.5, 0),
            scale=0.82, color_=color.rgb(255, 225, 120), z=-0.02
        )
        self.rows.append({'label': label_t, 'value': value_t, 'activate': callback})
        return label_t

    def _build_main(self):
        self._clear_rows()
        self.mode = 'MAIN'
        self.selected = 0
        self.title_text.text = 'КАНАЛ 0 — ЗАРЕЧНЫЙ-7'

        if self.in_main_menu:
            self.subtitle_text.text = 'ЗАРЕЧНЫЙ-7 · НОЯБРЬ 1998 · СЛУЖБА «ЭФИР»'
            y0 = 0.14
            dy = 0.072
            self._add_row(y0,          'НАЧАТЬ СМЕНУ', 'ENTER', self._act_new_game)
            self._add_row(y0 - dy * 1, 'НАСТРОЙКИ', '>>', self._open_settings)
            self._add_row(y0 - dy * 2, 'ДОСТИЖЕНИЯ', f'{len(unlocked)}/{len(ACHIEVEMENTS)}', self._open_achievements)
            self._add_row(y0 - dy * 3, 'ВЫХОД ИЗ ИГРЫ', 'F10', self._act_quit)
        else:
            status = ''
            if self._status_provider:
                try:
                    status = self._status_provider()
                except Exception:
                    status = ''
            self.subtitle_text.text = status or 'ПАУЗА'
            y0 = 0.17
            dy = 0.060
            self._add_row(y0,          'ПРОДОЛЖИТЬ', '', self._act_continue)
            self._add_row(y0 - dy * 1, 'НАСТРОЙКИ', '>>', self._open_settings)
            self._add_row(y0 - dy * 2, 'ДОСТИЖЕНИЯ', f'{len(unlocked)}/{len(ACHIEVEMENTS)}', self._open_achievements)
            self._add_row(y0 - dy * 3, 'НАЧАТЬ ЗАНОВО (В ОФИС)', '', self._act_restart)
            self._add_row(y0 - dy * 4, 'В ГЛАВНОЕ МЕНЮ', '', self._act_main_menu)
            self._add_row(y0 - dy * 5, 'ВЫХОД ИЗ ИГРЫ', 'F10', self._act_quit)

        self.footer_text.text = 'W/S — выбор   |   ENTER — подтвердить   |   ESC — назад/продолжить'
        self._refresh_selection()

    def _open_settings(self):
        self._clear_rows()
        self.mode = 'SETTINGS'
        self.selected = 0
        self.title_text.text = 'НАСТРОЙКИ'
        self.subtitle_text.text = 'ГРАФИКА · ЧУВСТВИТЕЛЬНОСТЬ · УПРАВЛЕНИЕ'

        y0 = 0.20
        dy = 0.048
        self._add_row(y0 - dy * 0, 'ПОЛНЫЙ ЭКРАН (WGL)', self._val_fullscreen(), self._toggle_fullscreen)
        self._add_row(y0 - dy * 1, 'ДАЛЬНОСТЬ ПРОРИСОВКИ', self._val_far_plane(), self._cycle_far_plane)
        self._add_row(y0 - dy * 2, 'УГОЛ ОБЗОРА (FOV)', self._val_fov(), self._cycle_fov)
        self._add_row(y0 - dy * 3, 'ЧУВСТВИТЕЛЬНОСТЬ МЫШИ', self._val_sens(), self._cycle_sens)
        self._add_row(y0 - dy * 4, 'ИНВЕРСИЯ ОСИ Y', self._val_invert(), self._toggle_invert)
        self._add_row(y0 - dy * 5, 'МЕРЦАНИЕ ЛАМП И ТВ', self._val_flicker(), self._toggle_flicker)
        self._add_row(y0 - dy * 6, 'КРАСНАЯ ПЕЛЕНА ПРИ ПОГОНЕ', self._val_danger(), self._toggle_danger)
        self._add_row(y0 - dy * 7, 'ЯРКОСТЬ ПОДЪЕЗДА', self._val_brightness(), self._cycle_brightness)
        self._add_row(y0 - dy * 8, 'ПОДСКАЗКИ ВНИЗУ ЭКРАНА', self._val_controls(), self._toggle_controls)
        self._add_row(y0 - dy * 9, 'СБРОСИТЬ НАСТРОЙКИ', '', self._act_reset_settings)
        self._add_row(y0 - dy * 10, 'НАЗАД В МЕНЮ', '', self._back_to_main)

        self.footer_text.text = 'W/S — выбор   |   A/D — изменить   |   ENTER — применить/назад   |   ESC — назад'
        self._refresh_selection()

    def _open_achievements(self):
        self._clear_rows()
        self.mode = 'ACHIEVEMENTS'
        self.selected = 0
        self.title_text.text = 'ДОСТИЖЕНИЯ'
        self.subtitle_text.text = 'ВЫБЕРИ ДОСТИЖЕНИЕ, ЧТОБЫ ПРОЧИТАТЬ ОПИСАНИЕ'

        y0 = 0.21
        dy = 0.039
        for i, (key, title, desc) in enumerate(ACHIEVEMENTS):
            got = key in unlocked
            val = 'ПОЛУЧЕНО' if got else '—'
            self._add_row(y0 - dy * i, title, val, lambda: None)

        self._add_row(y0 - dy * len(ACHIEVEMENTS), 'СБРОСИТЬ ДОСТИЖЕНИЯ',
                      '', self._act_reset_achievements)
        self._add_row(y0 - dy * (len(ACHIEVEMENTS) + 1), 'НАЗАД В МЕНЮ',
                      '', self._back_to_main)

        self.footer_text.text = (
            'W/S — выбор   |   ENTER — назад   |   ESC — назад   |   ПОЛУЧЕНО: '
            f'{len(unlocked)}/{len(ACHIEVEMENTS)}'
        )
        self._refresh_selection()
        self._refresh_achievement_desc()

    def _refresh_achievement_desc(self):
        if self.mode != 'ACHIEVEMENTS':
            return
        if 0 <= self.selected < len(ACHIEVEMENTS):
            key, title, desc = ACHIEVEMENTS[self.selected]
            status = 'ПОЛУЧЕНО' if key in unlocked else 'НЕ ПОЛУЧЕНО'
            self.subtitle_text.text = f'{title} [{status}]: {desc}'
        else:
            self.subtitle_text.text = 'СБРОС ИЛИ ВОЗВРАТ В МЕНЮ'

    def _val_fullscreen(self):
        return 'ОКНО (WGL)'

    def _val_far_plane(self):
        return f"{settings['far_plane']} м"

    def _val_fov(self):
        return f"{settings['fov']}°"

    def _val_sens(self):
        return f"{settings['sens']:.1f}x"

    def _val_invert(self):
        return 'ВКЛ' if settings['invert_y'] else 'ВЫКЛ'

    def _val_flicker(self):
        return 'ВКЛ' if settings['flicker'] else 'ВЫКЛ'

    def _val_danger(self):
        return 'ВКЛ' if settings['danger_overlay'] else 'ВЫКЛ'

    def _val_brightness(self):
        return {'dark': 'ТЁМНАЯ', 'normal': 'НОРМА', 'bright': 'СВЕТЛАЯ'}.get(
            settings['brightness'], 'НОРМА')

    def _val_controls(self):
        return 'ВКЛ' if settings['show_controls'] else 'ВЫКЛ'

    def _refresh_values(self):
        if self.mode != 'SETTINGS':
            return
        vals = [
            self._val_fullscreen(), self._val_far_plane(), self._val_fov(),
            self._val_sens(), self._val_invert(), self._val_flicker(),
            self._val_danger(), self._val_brightness(), self._val_controls(),
            '', '',
        ]
        for i, r in enumerate(self.rows):
            if i < len(vals):
                r['value'].text = vals[i]

    def _refresh_selection(self):
        for i, r in enumerate(self.rows):
            sel = (i == self.selected)
            r['label'].color = color.rgb(255, 245, 120) if sel else color.rgb(215, 240, 205)
            r['value'].color = color.rgb(255, 215, 90) if sel else color.rgb(255, 225, 120)
            if self.mode == 'ACHIEVEMENTS' and i < len(ACHIEVEMENTS):
                got = ACHIEVEMENTS[i][0] in unlocked
                r['value'].color = color.rgb(130, 255, 150) if got else color.rgb(190, 190, 180)
        if self.mode == 'ACHIEVEMENTS':
            self._refresh_achievement_desc()

    def _after_change(self):
        save_settings()
        self._refresh_values()
        if self.on_apply_settings:
            self.on_apply_settings()

    def _act_continue(self):
        if self.on_continue:
            self.on_continue()

    def _act_new_game(self):
        if self.on_new_game:
            self.on_new_game()

    def _act_restart(self):
        if self.on_restart:
            self.on_restart()

    def _act_main_menu(self):
        if self.on_main_menu:
            self.on_main_menu()

    def _act_quit(self):
        if self.on_quit:
            self.on_quit()

    def _back_to_main(self):
        self._build_main()

    def _act_reset_settings(self):
        reset_settings()
        self._after_change()
        sel = self.selected
        self._open_settings()
        self.selected = min(sel, len(self.rows) - 1)
        self._refresh_selection()

    def _act_reset_achievements(self):
        reset_achievements()
        self._open_achievements()

    def _toggle_fullscreen(self):
        settings['fullscreen'] = False
        self._after_change()

    def _cycle_far_plane(self, step=1):
        opts = [80, 150, 220]
        try:
            idx = opts.index(settings['far_plane'])
        except ValueError:
            idx = 1
        settings['far_plane'] = opts[(idx + step) % len(opts)]
        self._after_change()

    def _cycle_fov(self, step=1):
        opts = [65, 75, 85, 95]
        try:
            idx = opts.index(settings['fov'])
        except ValueError:
            idx = 2
        settings['fov'] = opts[(idx + step) % len(opts)]
        self._after_change()

    def _cycle_sens(self, step=1):
        v = round(settings['sens'] + step * 0.1, 1)
        v = max(0.4, min(2.4, v))
        settings['sens'] = v
        self._after_change()

    def _toggle_invert(self):
        settings['invert_y'] = not settings['invert_y']
        self._after_change()

    def _toggle_flicker(self):
        settings['flicker'] = not settings['flicker']
        self._after_change()

    def _toggle_danger(self):
        settings['danger_overlay'] = not settings['danger_overlay']
        self._after_change()

    def _cycle_brightness(self, step=1):
        opts = ['dark', 'normal', 'bright']
        try:
            idx = opts.index(settings['brightness'])
        except ValueError:
            idx = 1
        settings['brightness'] = opts[(idx + step) % len(opts)]
        self._after_change()

    def _toggle_controls(self):
        settings['show_controls'] = not settings['show_controls']
        self._after_change()

    def open(self, mode='MAIN', main_menu=False):
        self.is_open = True
        self.in_main_menu = bool(main_menu)
        self.root.enabled = True
        self.root.visible = True
        self.root.show()
        for t in (self.title_text, self.subtitle_text, self.footer_text):
            t.enabled = True
            t.show()
        if mode == 'SETTINGS':
            self._open_settings()
        elif mode == 'ACHIEVEMENTS':
            self._open_achievements()
        else:
            self._build_main()
        self._refresh_selection()

    def close(self):
        self.is_open = False
        self._clear_rows()
        for t in (self.title_text, self.subtitle_text, self.footer_text):
            t.enabled = False
            t.hide()
        self.root.enabled = False
        self.root.visible = False
        self.root.hide()

    def handle_key(self, key):
        if not self.is_open:
            return

        if key in ('w', 'up arrow', 'ц'):
            self.selected = (self.selected - 1) % max(1, len(self.rows))
            self._refresh_selection()
            return
        if key in ('s', 'down arrow', 'ы'):
            self.selected = (self.selected + 1) % max(1, len(self.rows))
            self._refresh_selection()
            return

        if self.mode == 'SETTINGS' and key in ('a', 'left arrow', 'ф', 'd', 'right arrow', 'в'):
            step = -1 if key in ('a', 'left arrow', 'ф') else 1
            self._adjust_selected(step)
            return

        if key in ('enter', 'space', 'return'):
            if 0 <= self.selected < len(self.rows):
                cb = self.rows[self.selected]['activate']
                if cb:
                    cb()
                elif self.mode == 'ACHIEVEMENTS':
                    self._back_to_main()
            return

        if key in ('escape', 'backspace'):
            if self.mode in ('SETTINGS', 'ACHIEVEMENTS'):
                self._back_to_main()
            else:
                if not self.in_main_menu:
                    if self.on_continue:
                        self.on_continue()
            return

    def _adjust_selected(self, step):
        if self.selected == 1:
            self._cycle_far_plane(step)
        elif self.selected == 2:
            self._cycle_fov(step)
        elif self.selected == 3:
            self._cycle_sens(step)
        elif self.selected == 7:
            self._cycle_brightness(step)
        elif self.selected in (0, 4, 5, 6, 8):
            cb = self.rows[self.selected]['activate']
            if cb:
                cb()