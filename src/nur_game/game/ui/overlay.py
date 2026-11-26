"""In-game overlays: paper notes, the atlas journal and the slim HUD."""

from __future__ import annotations

import pygame

from ... import config
from ...continuum import REGIONS, WORLD_WIDTH
from .paper import CREAM, CREAM_SOFT, GOLD, INK, INK_FAINT, INK_SOFT, PaperMixin


class OverlayScreens(PaperMixin):
    # ---------------------------------------------------------------- captions
    def _caption(self, text: str, y: int, size: int, alpha: int) -> None:
        if not text:
            return
        size = max(13, size)
        lines = self._ui_wrap(text, 700, size, title=True)
        font = self._ui_font(size, True)
        width = max(font.size(line)[0] for line in lines) + 64
        height = len(lines) * (size + 5) + 22
        panel = self._ui_paper_surface(width, height, True)
        panel.set_alpha(alpha)
        self.canvas.blit(panel, (config.SIZE[0] // 2 - width // 2, y - 6))
        for index, line in enumerate(lines):
            self._ui_text(line, config.SIZE[0] // 2, y + 4 + index * (size + 5),
                          size, INK, center=True, title=True, alpha=alpha)

    # ---------------------------------------------------------------- HUD
    def _ui_tag(self, rect: pygame.Rect, text: str, sub: str | None, size: int = 16) -> None:
        pygame.draw.rect(self.canvas, (17, 27, 36), rect, border_radius=4)
        pygame.draw.rect(self.canvas, (60, 71, 66), rect, 1, border_radius=4)
        pygame.draw.rect(self.canvas, GOLD, (rect.x, rect.y + 6, 2, rect.h - 12))
        self._ui_text(self._ui_fit(text, rect.w - 32, size, True),
                      rect.x + 16, rect.y + (8 if sub else 12), size, CREAM, title=True)
        if sub:
            self._ui_text(self._ui_fit(sub, rect.w - 32, 11), rect.x + 16, rect.y + 31, 11, CREAM_SOFT)

    def _draw_hud(self) -> None:
        region = REGIONS[self.room].source.name
        title = f"JALAN PULANG · {region}"
        width = min(640, self._ui_font(16, True).size(title)[0] + 40)
        self._ui_tag(pygame.Rect(18, 14, width, 52), title, None, 16)

        distance = f"{self.world.player.position.x / 1000:.1f} / {WORLD_WIDTH / 1000:.1f} km · J peta"
        dw = self._ui_font(11).size(distance)[0] + 26
        pygame.draw.rect(self.canvas, (17, 27, 36), (config.SIZE[0] - 18 - dw, 14, dw, 28), border_radius=4)
        pygame.draw.rect(self.canvas, (60, 71, 66), (config.SIZE[0] - 18 - dw, 14, dw, 28), 1, border_radius=4)
        self._ui_text(distance, config.SIZE[0] - 18 - dw // 2, 21, 11, CREAM_SOFT, center=True)

        if self.world.quest:
            line = f"{self.world.quest.stage}/6 · {self.world.quest.instruction}"
            qw = min(620, self._ui_font(12).size(line)[0] + 30)
            pygame.draw.rect(self.canvas, (17, 27, 36), (18, 72, qw, 28), border_radius=4)
            pygame.draw.rect(self.canvas, (60, 71, 66), (18, 72, qw, 28), 1, border_radius=4)
            self._ui_text(self._ui_fit(line, qw - 22, 12), 29, 79, 12, CREAM_SOFT)

        pygame.draw.rect(self.canvas, (17, 27, 36), (0, 500, config.SIZE[0], 40))
        pygame.draw.line(self.canvas, (69, 74, 64), (0, 500), (config.SIZE[0], 500))
        self._ui_icon("flame", 22, 517, 14, GOLD)
        self._ui_text("CAHAYA", 38, 506, 9, CREAM_SOFT, spacing=1)
        self._gauge(38, 522, 112, self.lantern.charge, (236, 190, 118))
        self._ui_text("NAPAS", 172, 506, 9, CREAM_SOFT, spacing=1)
        self._gauge(172, 522, 84, self.stamina.amount, (150, 186, 160))
        pygame.draw.line(self.canvas, (64, 72, 66), (274, 508), (274, 532))
        phase = "GAUNG" if self.world.phase else "NYATA"
        self._ui_text(f"Q · {phase}   PITA {len(self.refuges.threads) - len(self.refuges.delivered)}",
                      292, 513, 11, CREAM)
        motion = "PULIH" if self.stamina.exhausted else "LARI" if self.world.sprinting else "JALAN"
        self._ui_text(motion, 448, 513, 10, INK_FAINT if motion == "JALAN" else CREAM_SOFT)
        ratio = max(0.0, min(1.0, self.sanity.normalized))
        sanity_colour = (round(236 - 96 * ratio), round(126 + 70 * ratio), round(100 + 50 * ratio))
        self._ui_text("H · HALUSINASI" if self.sanity.hallucinating else "AKAL",
                      528, 506, 9, CREAM_SOFT, spacing=1)
        self._gauge(528, 522, 84, ratio, sanity_colour)
        right = "LENTERA DI TANGAN" if self.lantern.carried else "G · AMBIL LENTERA"
        width = self._ui_font(10).size(right)[0]
        self._ui_text(right, 942 - width, 513, 10,
                      GOLD if not self.lantern.carried else CREAM_SOFT)

    def _gauge(self, x: int, y: int, width: int, ratio: float, colour) -> None:
        pygame.draw.rect(self.canvas, (46, 57, 58), (x, y, width, 5), border_radius=2)
        filled = max(0, round(width * max(0.0, min(1.0, ratio))))
        if filled:
            pygame.draw.rect(self.canvas, colour, (x, y, filled, 5), border_radius=2)

    # ---------------------------------------------------------------- journal
    def _draw_journal(self) -> None:
        self.canvas.blit(self._ui_backdrop(), (0, 0))
        sheet = pygame.Rect(30, 18, 900, 504)
        self._ui_panel(sheet)
        self._ui_text("ATLAS JALAN PULANG", 66, 40, 34, INK, title=True)
        self._ui_text("jejak yang sempat kau rawat", 68, 84, 12, INK_SOFT)
        self._ui_divider(66, 112, 828, (188, 170, 138))

        left, right, line_y = 70, 890, 148
        span = right - left
        for region in REGIONS:
            x1 = left + region.start / WORLD_WIDTH * span
            x2 = left + region.end / WORLD_WIDTH * span
            quest = self.world.quests.get(region.index)
            done = quest is not None and quest.complete
            pygame.draw.line(self.canvas, (176, 126, 64) if done else (196, 179, 150),
                             (round(x1), line_y), (round(x2), line_y), 4 if done else 3)
        for region in REGIONS:
            if region.index not in self.refuges.visited:
                continue
            x = left + region.refuge[0] / WORLD_WIDTH * span
            pygame.draw.circle(self.canvas, (188, 146, 82), (round(x), line_y - 8), 3)
        px = left + self.world.player.position.x / WORLD_WIDTH * span
        pygame.draw.circle(self.canvas, (198, 112, 70), (round(px), line_y), 6)
        pygame.draw.circle(self.canvas, (247, 236, 214), (round(px), line_y), 6, 1)
        if self.planted:
            lx = left + self.planted[0] / WORLD_WIDTH * span
            pygame.draw.circle(self.canvas, (198, 112, 70), (round(lx), line_y + 10), 3)
        self._ui_text("titik terang · rumah, desa, arsip, hutan, perawatan, pulang",
                      70, 166, 11, INK_FAINT)

        entries = list(self.journal.items())
        pages = max(1, (len(entries) + 1) // 2)
        self.journal_page = min(self.journal_page, pages - 1)
        for slot in range(2):
            index = self.journal_page * 2 + slot
            top = 198 + slot * 132
            if index >= len(entries):
                break
            key, text = entries[index]
            self._ui_text(key.upper(), 66, top, 11, GOLD, spacing=1)
            self._ui_paragraph(text, 210, top - 3, 15, INK, 650, line_gap=5)
            if slot == 0 and index + 1 < len(entries):
                self._ui_dashed(self.canvas, (203, 187, 158), (66, top + 118), (894, top + 118), 1, 4, 4)
        if not entries:
            self._ui_paragraph("Rawat sumbu, ingat gaung dan simpan pita. "
                               "Waspadai tombol merah dan mesin yang masih bergerak.",
                               66, 206, 16, INK, 800, line_gap=7)
        self._ui_text(f"{self.journal_page + 1} / {pages}   ·   ←/→ halaman   ·   J/ESC kembali",
                      480, 480, 11, INK_FAINT, center=True)
