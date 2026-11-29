"""Settings and rest panels leave the islands visible around the controls."""

from . import layout
from .paper import PaperMixin
from .theme import CREAM, CREAM_SOFT, GOLD, NIGHT


class PanelScreens(PaperMixin):
    def _ui_row(self, rect, index, label, sub, icon):
        colour = self._ui_card(rect, index)
        self._ui_icon(icon, rect.x + 33, rect.centery, 21, colour)
        self._ui_text(label, rect.x + 60, rect.y + 6, 23, colour, title=True)
        self._ui_text(sub, rect.x + 60, rect.y + 34, 14, CREAM_SOFT)

    def _sound_row(self, rect):
        state = "Mati" if self.muted else "Nyala"
        self._ui_row(rect, 0, "Suara", "Musik dan efek suara", "sound")
        self._ui_text(state, rect.right - 57, rect.centery - 11, 16, GOLD, center=True)

    def _motion_row(self, rect):
        state = "Nyala" if self.ambient_motion else "Mati"
        self._ui_row(rect, 1, "Gerak lingkungan", "Pulau, daun dan awan  ·  V", "leaf")
        self._ui_text(state, rect.right - 57, rect.centery - 11, 16, GOLD, center=True)

    def _draw_settings(self):
        self._ui_backdrop()
        self._ui_scrim()
        panel = layout.SETTINGS_PANEL
        self._ui_panel(panel, NIGHT)
        self._ui_text("Pengaturan", panel.x + 32, panel.y + 22, 41, CREAM, title=True)
        self._ui_text("Suara dan gerak sepanjang perjalanan", panel.x + 33, panel.y + 76, 16, CREAM_SOFT)
        self._ui_divider(panel.x + 32, panel.y + 103, panel.w - 64)
        sound, motion, back = layout.settings_rows()
        self._sound_row(sound)
        self._motion_row(motion)
        self._ui_row(back, 2, "Kembali", "Ke menu utama", "back")
        self._ui_text("Tab pilih   ·   Enter ubah   ·   Esc kembali", 480, 422, 14, CREAM_SOFT, center=True)

    def _draw_pause(self):
        self._ui_scrim()
        panel = layout.PAUSE_PANEL
        self._ui_panel(panel, NIGHT)
        settings = self.state == "pause_settings"
        self._ui_text("Pengaturan" if settings else "Istirahat", panel.x + 32, panel.y + 15, 38, CREAM, title=True)
        self._ui_text("Cahaya dan napas berhenti berkurang.", panel.x + 33, panel.y + 65, 15, CREAM_SOFT)
        self._ui_divider(panel.x + 32, panel.y + 91, panel.w - 64)
        if settings:
            sound, motion, back = layout.pause_settings_rows()
            self._sound_row(sound)
            self._motion_row(motion)
            self._ui_row(back, 2, "Kembali", "Ke menu jeda", "back")
            hint = "Tab pilih   ·   Enter ubah   ·   Esc kembali"
        else:
            entries = (
                ("Lanjutkan", "Kembali ke perjalanan", "flame"),
                ("Pengaturan", "Ubah suara dan gerak", "gear"),
                ("Ulangi ruangan", "Dari stasiun sumbu terakhir", "loop"),
                ("Menu utama", "Simpan progres dan kembali" if self.persist else "Kembali tanpa menyimpan", "door"),
            )
            for index, (rect, (label, sub, icon)) in enumerate(zip(layout.pause_rows(), entries)):
                self._ui_row(rect, index, label, sub, icon)
            hint = "Tab pilih   ·   Enter buka   ·   Esc lanjutkan"
        self._ui_text(hint, 480, 447, 14, CREAM_SOFT, center=True)
