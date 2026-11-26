"""Menu and difficulty screens drawn as warm paper cards."""

from __future__ import annotations

import math
import random

import pygame

from ... import config
from . import layout
from .paper import (
    CREAM,
    CREAM_SOFT,
    GOLD,
    GOLD_LIGHT,
    INK,
    INK_FAINT,
    INK_SOFT,
    NIGHT,
    PaperMixin,
)


class MenuScreens(PaperMixin):
    # ---------------------------------------------------------------- backdrop
    def _ui_backdrop(self) -> pygame.Surface:
        cached = getattr(self, "_ui_backdrop_surface", None)
        if cached is not None:
            return cached
        # Build the veil at low resolution (edge-to-edge gradient + vignette),
        # then scale it up.  Drawing translucent lines directly on a surface
        # would overwrite alpha instead of blending, which made the world show
        # through in bright bands.
        small = pygame.Surface((240, 135), pygame.SRCALPHA)
        for y in range(135):
            for x in range(240):
                dx = (x - 120) / 120
                dy = (y - 67.5) / 67.5
                edge = min(1.0, math.hypot(dx, dy) / 1.18)
                alpha = round(228 + 24 * edge ** 1.8)
                small.set_at((x, y), (*NIGHT, alpha))
        surface = pygame.transform.smoothscale(small, config.SIZE)
        # Decorations live on their own layer and are blended onto the veil.
        deco = pygame.Surface(config.SIZE, pygame.SRCALPHA)
        rng = random.Random(4242)
        for _ in range(34):
            x, y = rng.randrange(520, 940), rng.randrange(20, 300)
            radius = rng.choice((1, 1, 1, 2))
            alpha = rng.randint(28, 78)
            pygame.draw.circle(deco, (228, 216, 190, alpha), (x, y), radius)
        thread = [(70, 470), (120, 430), (150, 360), (230, 330), (300, 250), (380, 226)]
        pygame.draw.lines(deco, (200, 170, 116, 52), False, thread, 1)
        for point in (thread[1], thread[3], thread[5]):
            pygame.draw.circle(deco, (222, 194, 138, 90), point, 2)
        grain = self._ui_grain()
        for y in range(0, config.SIZE[1], 160):
            for x in range(0, config.SIZE[0], 160):
                deco.blit(grain, (x, y))
        surface.blit(deco, (0, 0))
        self._ui_backdrop_surface = surface
        return surface

    def _ui_title_glow(self) -> pygame.Surface:
        cached = getattr(self, "_ui_title_glow_surface", None)
        if cached is not None:
            return cached
        small = pygame.Surface((210, 170), pygame.SRCALPHA)
        for y in range(170):
            for x in range(210):
                dx = (x - 105) / 105
                dy = (y - 85) / 85
                distance = min(1.0, math.hypot(dx, dy))
                alpha = round(66 * max(0.0, 1.0 - distance) ** 2.1)
                if alpha:
                    small.set_at((x, y), (208, 170, 104, alpha))
        glow = pygame.transform.smoothscale(small, (430, 348))
        self._ui_title_glow_surface = glow
        return glow

    def _ui_lantern_art(self) -> pygame.Surface:
        cached = getattr(self, "_ui_lantern_art_surface", None)
        if cached is not None:
            return cached
        surface = pygame.Surface((220, 210), pygame.SRCALPHA)
        line = (206, 174, 118, 105)
        pygame.draw.lines(surface, line, False,
                          [(110, 0), (108, 18), (112, 34), (110, 48)], 1)
        pygame.draw.arc(surface, line, (86, 34, 48, 48), 0, math.pi, 1)
        pygame.draw.polygon(surface, line,
                            [(76, 64), (144, 64), (136, 176), (84, 176)], 1)
        pygame.draw.line(surface, line, (72, 64), (148, 64), 2)
        pygame.draw.line(surface, line, (80, 176), (140, 176), 2)
        pygame.draw.line(surface, line, (72, 186), (148, 186), 1)
        pygame.draw.polygon(surface, (212, 168, 96, 130),
                            [(110, 96), (122, 124), (110, 150), (98, 124)], 1)
        pygame.draw.circle(surface, (222, 184, 118, 150), (110, 128), 3)
        self._ui_lantern_art_surface = surface
        return surface

    # ---------------------------------------------------------------- main menu
    def _draw_menu(self) -> None:
        self.canvas.blit(self._ui_backdrop(), (0, 0))
        self.canvas.blit(self._ui_title_glow(), (44, 34))
        self.canvas.blit(self._ui_lantern_art(), (64, 318))
        self._ui_text("NUR", 96, 58, 108, CREAM, title=True)
        self._ui_text("THE LONG WAY HOME", 100, 196, 14, GOLD_LIGHT, spacing=4)
        self._ui_divider(100, 230, 320, (150, 128, 94))
        self._ui_paragraph("Ingatan, cahaya, dan mesin\nyang tidak pernah berhenti.",
                           100, 248, 17, CREAM_SOFT, 330, title=True, line_gap=6)

        difficulty_names = {"easy": "mudah", "medium": "sedang", "hard": "sulit"}
        continue_sub = "checkpoint terakhir" if config.SAVE_PATH.exists() else "belum ada checkpoint"
        entries = [
            ("Mulai perjalanan", "dari awal", "flame"),
            ("Lanjutkan", continue_sub, "thread"),
            ("Kesulitan", difficulty_names.get(self.difficulty, "sedang"), "path"),
            ("Pengaturan", "suara dan kenyamanan", "gear"),
            ("Keluar", "tinggalkan jalan ini", "door"),
        ]
        for index, (rect, (label, sub, icon)) in enumerate(zip(layout.menu_cards(), entries)):
            selected = index == self.menu_index
            self._ui_card(rect, selected)
            colour = GOLD if selected else INK_FAINT
            self._ui_icon(icon, rect.x + 32, rect.centery, 20, colour)
            self._ui_text(label, rect.x + 58, rect.y + 8, 21, INK, title=True)
            self._ui_text(sub, rect.x + 58, rect.y + 34, 11, INK_SOFT)
            self._ui_chevron(rect.right - 24, rect.centery, GOLD if selected else (186, 170, 140))

        self._ui_text("klik atau ↑↓ · enter · esc", 730, 462, 11, CREAM_SOFT, center=True)
        if self.notice_timer > 0:
            self._ui_text(self._ui_fit(self.notice, 330, 11), 730, 484, 11, GOLD, center=True)
        elif config.SAVE_PATH.exists():
            self._ui_text("Tekan C untuk melanjutkan checkpoint", 730, 484, 10, (122, 124, 116), center=True)

    # ---------------------------------------------------------------- difficulty
    def _draw_difficulty(self) -> None:
        self.canvas.blit(self._ui_backdrop(), (0, 0))
        self.canvas.blit(self._ui_title_glow(), (30, 8))
        self._ui_text("KESULITAN", 96, 54, 46, CREAM, title=True)
        self._ui_text("pilih seberapa lama cahaya bertahan", 100, 112, 13, CREAM_SOFT)
        self._ui_divider(100, 136, 758, (150, 128, 94))

        options = [
            ("Mudah", "sun", "cahaya melimpah, napas panjang, ancaman lebih jarang."),
            ("Sedang", "lantern", "cahaya dan napas seimbang. perjalanan yang ditulis."),
            ("Sulit", "storm", "cahaya cepat habis, ancaman lebih sering."),
        ]
        for index, (rect, (name, icon, text)) in enumerate(zip(layout.difficulty_cards(), options)):
            selected = index == self.menu_index
            self._ui_card(rect, selected)
            cx = rect.centerx
            pygame.draw.circle(self.canvas, GOLD if selected else (176, 158, 128),
                               (cx, rect.y + 62), 33, 1)
            self._ui_icon(icon, cx, rect.y + 62, 38, GOLD if selected else INK_SOFT)
            self._ui_text(name, cx, rect.y + 108, 30, INK, center=True, title=True)
            self._ui_divider(cx - 34, rect.y + 150, 68, (188, 170, 138))
            self._ui_paragraph(text, cx, rect.y + 166, 13, INK_SOFT,
                               rect.w - 46, center=True, line_gap=4)
            if self.difficulty == ("easy", "medium", "hard")[index]:
                pygame.draw.circle(self.canvas, GOLD, (cx - 34, rect.y + rect.h - 28), 3)
                self._ui_text("DIPAKAI", cx + 8, rect.y + rect.h - 34, 10, GOLD, spacing=2)

        self._ui_text("←/→ atau klik · enter pakai · esc kembali", 480, 500, 11, CREAM_SOFT, center=True)
