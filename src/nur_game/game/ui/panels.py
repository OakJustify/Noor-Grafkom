"""Settings and pause panels drawn as warm paper cards."""

from __future__ import annotations

import pygame

from . import layout
from .paper import GOLD, INK, INK_FAINT, INK_SOFT, PaperMixin


class PanelScreens(PaperMixin):
    def _ui_row(self, rect: pygame.Rect, label: str, sub: str, icon: str,
                selected: bool, toggle: bool = False) -> None:
        if selected:
            pygame.draw.rect(self.canvas, (222, 209, 181), rect, border_radius=7)
            pygame.draw.rect(self.canvas, (196, 176, 142), rect, 1, border_radius=7)
            pygame.draw.rect(self.canvas, GOLD, (rect.x + 6, rect.y + 10, 3, rect.h - 20))
        colour = GOLD if selected else INK_FAINT
        self._ui_icon(icon, rect.x + 30, rect.centery, 19, colour)
        self._ui_text(label, rect.x + 58, rect.y + 9, 20, INK, title=True)
        self._ui_text(sub, rect.x + 58, rect.y + 34, 11, INK_SOFT)
        if toggle:
            self._ui_toggle(pygame.Rect(rect.right - 96, rect.centery - 15, 64, 30),
                            not self.muted, selected)
        else:
            self._ui_chevron(rect.right - 28, rect.centery, GOLD if selected else (186, 170, 140))

    def _draw_settings(self) -> None:
        self.canvas.blit(self._ui_backdrop(), (0, 0))
        panel = layout.SETTINGS_PANEL
        self._ui_panel(panel)
        self._ui_text("PENGATURAN", panel.x + 36, panel.y + 26, 34, INK, title=True)
        self._ui_text("suara dan kenyamanan perjalanan", panel.x + 38, panel.y + 70, 12, INK_SOFT)
        self._ui_divider(panel.x + 36, panel.y + 96, panel.w - 72, (188, 170, 138))

        rows = layout.settings_rows()
        sound_selected = self.menu_index == 0
        state_word = "nyala" if not self.muted else "mati"
        self._ui_row(rows[0], "Suara", f"musik, angin, dan detak · {state_word}",
                     "sound", sound_selected, toggle=True)
        self._ui_row(rows[1], "Kembali", "ke menu utama", "back", self.menu_index == 1)
        self._ui_text("↑↓ pilih · enter ubah · esc kembali", 480, 360, 11, INK_FAINT, center=True)

    def _draw_pause(self) -> None:
        self.canvas.blit(self._ui_backdrop(), (0, 0))
        panel = layout.PAUSE_PANEL
        self._ui_panel(panel)
        if self.state == "pause_settings":
            title, subtitle = "PENGATURAN", "suara dan kenyamanan perjalanan"
        else:
            title, subtitle = "ISTIRAHAT", "cahaya tetap menunggu"
        self._ui_text(title, panel.x + 36, panel.y + 24, 38 if self.state != "pause_settings" else 34,
                      INK, title=True)
        self._ui_text(subtitle, panel.x + 38, panel.y + 74, 13, INK_SOFT)
        self._ui_divider(panel.x + 36, panel.y + 104, panel.w - 72, (188, 170, 138))

        state_word = "nyala" if not self.muted else "mati"
        if self.state == "paused":
            entries = [
                ("Lanjutkan", "kembali ke jalan", "flame"),
                ("Pengaturan", "suara dan kenyamanan", "gear"),
                ("Ulangi ruangan", "dari stasiun terakhir", "loop"),
                ("Menu utama", "simpan lalu keluar", "door"),
            ]
            for index, (rect, (label, sub, icon)) in enumerate(zip(layout.pause_rows(), entries)):
                self._ui_row(rect, label, sub, icon, index == self.menu_index)
            self._ui_text("esc lanjut · R ulangi · S pengaturan · Q menu", 480, 444, 11, INK_FAINT, center=True)
        else:
            rows = layout.pause_settings_rows()
            self._ui_row(rows[0], "Suara", f"musik, angin, dan detak · {state_word}",
                         "sound", self.menu_index == 0, toggle=True)
            self._ui_row(rows[1], "Kembali", "ke istirahat", "back", self.menu_index == 1)
            self._ui_text("↑↓ pilih · enter ubah · esc kembali", 480, 444, 11, INK_FAINT, center=True)
