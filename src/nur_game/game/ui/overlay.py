"""Slate overlays: scene captions, readable meters and the atlas route."""

import pygame

from ...continuum import REGIONS, WORLD_WIDTH
from . import layout
from .paper import PaperMixin
from .theme import CREAM, CREAM_SOFT, EDGE, GOLD, NIGHT, SAGE, TRACK


class OverlayScreens(PaperMixin):
    # ---------------------------------------------------------------- captions
    def _caption(self, text, y, size, alpha):
        if not text or alpha < 100:
            return
        size = max(14, size)
        lines = [self._ui_fit(line, 700, size, True) for line in self._ui_wrap(text, 700, size, True)]
        font = self._ui_font(size, True)
        step = font.get_height() + 2
        lines = lines[:max(1, (layout.SCREEN[1] - y - 18) // step)]
        width = max(font.size(line)[0] for line in lines) + 44
        panel = pygame.Rect(480 - width // 2, y, width, len(lines) * step + 16)
        self._ui_panel(panel, NIGHT)
        for index, line in enumerate(lines):
            self._ui_text(line, panel.centerx, y + 6 + index * step, size, CREAM, center=True, title=True)

    # ---------------------------------------------------------------- HUD
    def _draw_hud(self):
        region = REGIONS[self.room].source.name
        width = min(585, max(160, self._ui_font(22, True).size(region)[0] + 38))
        self._ui_panel(pygame.Rect(16, 16, width, 47), NIGHT)
        self._ui_text(self._ui_fit(region, width - 36, 22, True), 31, 23, 22, CREAM, title=True)

        self._ui_panel(pygame.Rect(730, 16, 214, 38), NIGHT)
        self._ui_text(f"Wilayah {self.room + 1}/{len(REGIONS)}", 746, 25, 15, CREAM)
        self._ui_text("J  Atlas", 879, 25, 15, CREAM_SOFT)

        if self.world.quest:
            quest = self.world.quest
            line = f"{quest.stage}/6  ·  {quest.instruction}"
            width = min(686, self._ui_font(15).size(line)[0] + 34)
            self._ui_panel(pygame.Rect(16, 70, width, 34), NIGHT)
            self._ui_text(self._ui_fit(line, width - 30, 15), 30, 77, 15, CREAM_SOFT)

        self._ui_panel(pygame.Rect(16, 481, 534, 48), NIGHT)
        self._gauge(31, 145, "Cahaya", self.lantern.charge, GOLD)
        breath = "Pulihkan napas" if self.stamina.exhausted else "Berlari" if self.world.sprinting else "Napas"
        sanity = "Halusinasi" if self.sanity.hallucinating else "Akal"
        self._gauge(201, 145, breath, self.stamina.amount, SAGE)
        self._gauge(371, 160, sanity, self.sanity.normalized, SAGE)

        self._ui_panel(pygame.Rect(561, 481, 233, 48), NIGHT)
        phase = "Gaung" if self.world.phase else "Nyata"
        ribbons = len(self.refuges.threads) - len(self.refuges.delivered)
        light = "G  Letakkan lentera" if self.lantern.carried else "G  Ambil lentera dari dekat"
        self._ui_text(f"Q  ·  {phase}", 576, 486, 15, CREAM)
        self._ui_text(f"Pita: {ribbons}", 712, 486, 15, CREAM)
        self._ui_text(light, 576, 506, 14, CREAM_SOFT)

        motion = layout.motion_button()
        colour = self._ui_card(motion, 0)
        state = "Nyala" if self.ambient_motion else "Mati"
        self._ui_text(f"Gerak: {state}", motion.x + 14, motion.y + 7, 16, colour)
        self._ui_text("V  ·  Ubah", motion.x + 14, motion.y + 27, 14, CREAM_SOFT)

    def _gauge(self, x, width, name, ratio, colour):
        ratio = max(0, min(1, ratio))
        self._ui_text(name, x, 486, 15, CREAM)
        value = f"{round(ratio * 100)}%"
        self._ui_text(value, x + width - self._ui_font(15).size(value)[0], 486, 15, CREAM)
        pygame.draw.rect(self.canvas, TRACK, (x, 512, width, 5))
        if ratio > 0:
            pygame.draw.rect(self.canvas, colour, (x, 512, max(1, round(ratio * width)), 5))

    # ---------------------------------------------------------------- journal
    def _draw_journal(self):
        self._ui_scrim()
        self._ui_panel(layout.JOURNAL_PANEL, NIGHT)
        self._ui_text("Atlas Jalan Pulang", 58, 32, 42, CREAM, title=True)
        self._ui_text("Jejak ingatan dan stasiun sumbu", 61, 83, 16, CREAM_SOFT)
        self._ui_panel(pygame.Rect(58, 113, 844, 91))

        left, right, line_y = 79, 879, 152
        span = right - left
        for region in REGIONS:
            x1 = round(left + region.start / WORLD_WIDTH * span)
            x2 = round(left + region.end / WORLD_WIDTH * span)
            quest = self.world.quests.get(region.index)
            pygame.draw.line(self.canvas, SAGE if quest and quest.complete else EDGE,
                             (x1 + 1, line_y), (x2 - 2, line_y), 4)
            if region.index in self.refuges.visited:
                x = round(left + region.refuge[0] / WORLD_WIDTH * span)
                pygame.draw.circle(self.canvas, CREAM_SOFT, (x, line_y - 10), 3)
        px = round(left + max(0, min(1, self.world.player.position.x / WORLD_WIDTH)) * span)
        pygame.draw.polygon(self.canvas, GOLD, ((px, line_y - 7), (px - 5, line_y + 7), (px + 5, line_y + 7)))
        if self.planted:
            lx = round(left + self.planted[0] / WORLD_WIDTH * span)
            pygame.draw.rect(self.canvas, GOLD, (lx - 2, line_y + 9, 5, 5))
        legend = "Segitiga: Noor   ·   Titik: stasiun dikunjungi"
        if self.planted:
            legend += "   ·   Kotak: lentera yang ditinggalkan"
        self._ui_text(legend, 79, 173, 14, CREAM_SOFT)

        entries = list(self.journal.items())
        first = self.journal_page * 2
        for slot, (key, text) in enumerate(entries[first:first + 2]):
            top = 219 + slot * 110
            self._ui_panel(pygame.Rect(58, top, 844, 99))
            self._ui_text(self._ui_fit(key.replace(":", " · "), 154, 15), 76, top + 13, 15, GOLD)
            lines = self._ui_wrap(text, 644, 17)
            visible = [self._ui_fit(line, 644, 17) for line in lines[:4]]
            if len(lines) > 4:
                visible[-1] = self._ui_fit(visible[-1] + "…", 644, 17)
            for i, line in enumerate(visible):
                self._ui_text(line, 236, top + 8 + 20 * i, 17, CREAM)
        if not entries:
            self._ui_text("Belum ada catatan", 58, 233, 27, CREAM, title=True)
            self._ui_paragraph("Rawat sumbu atau temukan jejak ingatan untuk mengisi atlas.",
                               59, 277, 18, CREAM_SOFT, 662)
        self._ui_divider(58, 444, 844)
        for index, (rect, label) in enumerate(zip(layout.journal_buttons(), ("Sebelumnya", "Berikutnya", "Tutup atlas"))):
            colour = self._ui_card(rect, index)
            self._ui_text(label, rect.centerx, rect.y + 13, 17, colour, center=True)
        self._ui_text(f"Halaman {self.journal_page + 1} dari {self._journal_pages()}", 556, 460, 15, CREAM, center=True)
        self._ui_text("← → halaman   ·   J / Esc tutup", 556, 482, 14, CREAM_SOFT, center=True)

    def _draw_debug_panel(self, debug):
        self._ui_scrim()
        panel = pygame.Rect(144, 120, 672, 300)
        left, width = panel.left + 28, panel.width - 56
        self._ui_panel(panel, NIGHT)
        self._ui_text("Mode Debug Noor", left, 132, 36, CREAM, title=True)
        self._ui_text("Checkpoint tidak ditulis dalam sesi ini.", left, 184, 16, CREAM_SOFT)
        self._ui_divider(left, 214, width)

        waypoint = debug.selected
        if waypoint is None:
            self._ui_text("Belum ada tujuan teka-teki.", left, 255, 22, CREAM)
            hint = "F1 / Esc tutup"
        else:
            self._ui_panel(pygame.Rect(left, 229, width, 78), edge=GOLD)
            self._ui_text(f"Tujuan {debug.index + 1:02d} dari {len(debug.waypoints)}", left + 16, 238, 16, CREAM_SOFT)
            self._ui_text(self._ui_fit(waypoint.name, width - 32, 28, True),
                          left + 16, 257, 28, GOLD, title=True)
            hint = "PageUp / PageDown pilih tujuan   ·   Enter pindah   ·   F1 / Esc tutup"
        if debug.error:
            self._ui_text(debug.error, left, 320, 18, CREAM)
        self._ui_divider(left, 355, width)
        self._ui_text(hint, left, 370, 17, CREAM_SOFT)

    def _draw_memory_board(self):
        puzzle = self.memory_puzzle
        if puzzle is None:
            return
        self._ui_scrim()
        self._ui_panel(layout.MEMORY_PANEL, NIGHT)
        self._ui_text(f"Ronde {puzzle.round_number} / {puzzle.round_total}", 150, 85, 16, CREAM_SOFT)
        self._ui_text("Papan Ingatan", 150, 112, 38, CREAM, title=True)
        self._ui_divider(150, 170, 292)
        heading, description = {
            "show": ("Perhatikan urutannya", "Ingat kotak yang menyala satu per satu."),
            "input": ("Ulangi urutannya", "Pilih keempat kotak sesuai urutan tadi."),
            "retry": ("Urutan belum tepat", "Putar ulang ronde ini dan coba lagi."),
            "won": ("Urutan lengkap", "Semua ronde selesai. Catatan masuk ke atlas."),
        }[puzzle.phase]
        self._ui_text(heading, 150, 189, 23, CREAM, title=True)
        self._ui_paragraph(description, 150, 222, 18, CREAM_SOFT, 292)
        for index in range(4):
            box = pygame.Rect(150 + index * 19, 283, 12, 12)
            pygame.draw.rect(self.canvas, CREAM_SOFT if index < puzzle.entered else EDGE,
                             box, 0 if index < puzzle.entered else 1)

        controls = layout.memory_buttons()
        highlighted = puzzle.highlighted
        for index, rect in enumerate(controls[:layout.MEMORY_REPLAY]):
            if index == highlighted:
                self._ui_panel(rect, GOLD, CREAM, 2)
                pygame.draw.rect(self.canvas, NIGHT, rect.inflate(-14, -14), 2)
                colour = NIGHT
            else:
                colour = self._ui_card(rect, index)
            y = rect.centery - self._ui_font(48, True).get_height() // 2
            self._ui_text(str(index + 1), rect.centerx, y, 48, colour, center=True, title=True)
        for index, label in ((layout.MEMORY_REPLAY, "Ulangi ronde"), (layout.MEMORY_LEAVE, "Tutup papan")):
            rect = controls[index]
            colour = self._ui_card(rect, index)
            self._ui_text(label, rect.x + 25, rect.y + 12, 20, colour)
        self._ui_text("Klik atau 1 sampai 4 · Esc tutup", 502, 417, 16, CREAM_SOFT)
