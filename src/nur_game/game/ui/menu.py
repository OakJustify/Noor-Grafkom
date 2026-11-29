"""The atlas index and a live gallery of rooted Pycairo islands."""

from functools import lru_cache

import pygame

from ... import config
from ...art import islands
from . import layout
from .paper import PaperMixin
from .theme import CREAM, CREAM_SOFT, EDGE, GOLD, NIGHT


DIFFICULTIES = {"easy": "Mudah", "medium": "Sedang", "hard": "Sulit"}


@lru_cache(maxsize=3)
def _difficulty_brain(name):
    path = config.ROOT / "cairo" / "assets" / "difficulty" / f"{name}.png"
    try:
        return pygame.image.load(str(path)).convert_alpha()
    except (OSError, pygame.error):
        return None


class MenuScreens(PaperMixin):
    def _ui_backdrop(self):
        picture = islands.image("preview/memory_passage")
        if picture is None:
            picture = islands.image("background/dreamlike_sky")
        self.canvas.fill(NIGHT)
        if picture is not None:
            self.canvas.blit(picture, (0, 0))

    def _draw_menu(self):
        self.art.draw_background(self.canvas, 0, self.room, self.visual_time, drift_time=self.motion_time)
        self._draw_gallery()
        pygame.draw.rect(self.canvas, NIGHT, layout.MENU_PANEL)
        pygame.draw.line(self.canvas, EDGE, (375, 0), (375, 540))
        self._ui_text("NUR", 39, 13, 77, CREAM, title=True)
        self._ui_text("The Long Way Home", 43, 93, 18, CREAM_SOFT)
        self._ui_divider(42, 122, 284)

        saved = self._menu_enabled(1)
        entries = (
            ("Mulai perjalanan", "Dari awal", "flame"),
            ("Lanjutkan", "Dari checkpoint terakhir" if saved else "Belum ada checkpoint", "thread"),
            ("Kesulitan", DIFFICULTIES[self.difficulty], "path"),
            ("Pengaturan", "Suara dan gerak lingkungan", "gear"),
            ("Keluar", "Tutup gim", "door"),
        )
        for index, (rect, (label, sub, icon)) in enumerate(zip(layout.menu_cards(), entries)):
            colour = self._ui_card(rect, index)
            self._ui_icon(icon, rect.x + 32, rect.centery, 19, colour)
            self._ui_text(label, rect.x + 56, rect.y + 6, 22, colour, title=True)
            self._ui_text(sub, rect.x + 56, rect.y + 33, 14, CREAM_SOFT if self._menu_enabled(index) else colour)

        self._ui_text("Tab / ↑ ↓ pilih   ·   Enter buka   ·   Esc keluar", 42, 466, 13, CREAM_SOFT)
        if self.notice_timer > 0:
            self._ui_paragraph(self.notice, 42, 488, 14, GOLD, 286, line_gap=3)
        elif saved:
            self._ui_text("C  ·  Muat checkpoint", 42, 489, 14, CREAM_SOFT)

    def _draw_gallery(self):
        styles = islands.available_islets()
        self._ui_panel(pygame.Rect(415, 32, 283, 73), NIGHT)
        label = "Pulau Ingatan"
        if styles:
            style = styles[self.preview_index % len(styles)]
            label = islands.ISLETS[style][0]
            bob, sway = islands.breeze(self.motion_time, height=9)
            sprite = islands.islet_sprite(style, sway, 3)
            if sprite is not None:
                self.canvas.blit(sprite, (492, 105 + bob))
        self._ui_text(label, 434, 40, 29, CREAM, title=True)
        state = "Nyala" if self.ambient_motion else "Mati"
        self._ui_text(f"Gerak: {state}  ·  V ubah", 435, 77, 16, CREAM_SOFT)

        button = layout.preview_button()
        colour = self._ui_card(button, layout.PREVIEW_INDEX)
        self._ui_text("Pulau berikutnya", button.x + 25, button.y + 6, 22, colour, title=True)
        detail = f"{self.preview_index % len(styles) + 1} dari {len(styles)} pulau" if styles else "Aset tidak tersedia"
        self._ui_text(detail, button.x + 25, button.y + 33, 14, CREAM_SOFT)

    def _draw_difficulty(self):
        self._ui_backdrop()
        self._ui_scrim()
        self._ui_panel(pygame.Rect(72, 35, 816, 469), NIGHT)
        self._ui_text("Kesulitan perjalanan", 100, 45, 43, CREAM, title=True)
        if self._difficulty_then_start and self.persist and config.SAVE_PATH.is_file():
            prompt = "Memilih tingkat akan memulai ulang dan mengganti checkpoint lama."
        else:
            prompt = "Pilih seberapa lama cahaya dan napas bertahan."
        self._ui_text(prompt, 102, 103, 16, CREAM_SOFT)
        self._ui_divider(100, 134, 760)

        options = (
            ("normal_brain", "Cahaya dan napas bertahan lebih lama."),
            ("moderate_alzheimer_brain", "Cahaya dan napas bertahan pada laju standar."),
            ("severe_alzheimer_brain", "Cahaya dan napas lebih cepat habis."),
        )
        for index, (rect, (level, label), (name, description)) in enumerate(
            zip(layout.difficulty_cards(), DIFFICULTIES.items(), options)
        ):
            colour = self._ui_card(rect, index)
            art = _difficulty_brain(name)
            if art is not None:
                self.canvas.blit(art, art.get_rect(center=(rect.centerx, rect.y + 73)))
            else:
                self._ui_text("Ilustrasi tidak tersedia", rect.centerx, rect.y + 63, 16, CREAM_SOFT, center=True)
            self._ui_text(label, rect.x + 22, rect.y + 130, 32, colour, title=True)
            self._ui_divider(rect.x + 22, rect.y + 179, rect.w - 44)
            self._ui_paragraph(description, rect.x + 22, rect.y + 191, 16, CREAM_SOFT,
                               rect.w - 44, line_gap=4)
            if level == self.difficulty:
                self._ui_text("Tingkat saat ini", rect.x + 22, rect.bottom - 34, 14, GOLD)
        action = "mulai" if self._difficulty_then_start else "terapkan"
        self._ui_text(f"Tab / ← → pilih   ·   Enter {action}   ·   Esc kembali", 480, 469, 15, CREAM_SOFT, center=True)
