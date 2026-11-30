"""Pause scene (themed with the ported Noor UI primitives)."""

import pygame

import noor.config as C
from noor.gfx.ui import (
    ChromeMixin, IconMixin, InkMixin, TextureMixin,
    CREAM, CREAM_SOFT, EDGE, GOLD, NIGHT,
)


class PauseScene(InkMixin, ChromeMixin, IconMixin, TextureMixin):
    def __init__(self, game, gameplay):
        self.game = game
        self.gameplay = gameplay

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.scenes.pop()

    def update(self, dt):
        pass

    def draw(self, surface):
        self.canvas = surface
        # dimmed paper backdrop
        overlay = pygame.Surface((C.SCREEN_W, C.SCREEN_H), pygame.SRCALPHA)
        overlay.fill((*NIGHT, 170))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(C.SCREEN_W // 2 - 220, C.SCREEN_H // 2 - 120, 440, 240)
        self._ui_blit_shadow(panel)
        self._ui_panel(panel, NIGHT, EDGE)
        self._ui_text("Istirahat", panel.centerx, panel.y + 28, 36, CREAM, center=True, title=True)
        self._ui_divider(panel.x + 40, panel.y + 78, panel.w - 80)
        self._ui_text("Cahaya dan napas berhenti berkurang.", panel.centerx, panel.y + 96, 16, CREAM_SOFT, center=True)
        self._ui_text("ESC  ·  lanjutkan", panel.centerx, panel.y + 150, 18, GOLD, center=True)
        self._ui_icon("lantern", panel.centerx, panel.bottom - 40, 28, GOLD)