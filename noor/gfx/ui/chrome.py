"""Cut-corner slate surfaces (ported from nur_game ui/chrome, adapted to v7)."""

import pygame

import noor.config as C

from .theme import CREAM, DISABLED, EDGE, GOLD, HOVER, NIGHT, PRESSED, SLATE


class ChromeMixin:
    def _ui_panel(self, rect, fill=SLATE, edge=EDGE, width=1):
        l, t, r, b = rect.left, rect.top, rect.right - 1, rect.bottom - 1
        cut = 8
        points = ((l, t), (r - cut, t), (r, t + cut), (r, b),
                  (l + cut, b), (l, b - cut))
        pygame.draw.polygon(self.canvas, fill, points)
        pygame.draw.lines(self.canvas, edge, True, points, width)

    def _ui_card(self, rect, index=0):
        enabled = True
        hovered = getattr(self, "menu_hover", None) == (getattr(self, "state", None), index)
        pressed = hovered and getattr(self, "menu_press", None) == (getattr(self, "state", None), index)
        focused = enabled and getattr(self, "menu_index", None) == index and getattr(self, "state", None) != "playing"
        fill = (PRESSED if pressed else HOVER if hovered else SLATE) if enabled else NIGHT
        self._ui_panel(rect, fill, GOLD if focused else EDGE, 2 if focused else 1)
        if focused or hovered:
            x, y = rect.left + 7, rect.centery
            if focused:
                pygame.draw.lines(self.canvas, GOLD, False, ((x + 6, y - 7), (x, y), (x + 6, y + 7)), 2)
            if hovered:
                pygame.draw.line(self.canvas, CREAM, (rect.x + 22, rect.y + 5),
                                 (rect.right - 18, rect.y + 5), 1)
        if pressed:
            pygame.draw.line(self.canvas, GOLD, (rect.x + 20, rect.bottom - 5),
                             (rect.right - 16, rect.bottom - 5), 2)
        if not enabled:
            pygame.draw.line(self.canvas, DISABLED, (rect.right - 20, rect.centery),
                             (rect.right - 12, rect.centery), 2)
        return CREAM if enabled else DISABLED

    def _ui_divider(self, x, y, width):
        pygame.draw.line(self.canvas, EDGE, (x, y), (x + width, y))
        pygame.draw.line(self.canvas, EDGE, (x + width - 4, y - 4), (x + width, y))

    def _ui_scrim(self, alpha=146):
        if not hasattr(self, "_island_scrim"):
            self._island_scrim = pygame.Surface((C.SCREEN_W, C.SCREEN_H), pygame.SRCALPHA)
            self._island_scrim.fill((*NIGHT, alpha))
        self.canvas.blit(self._island_scrim, (0, 0))