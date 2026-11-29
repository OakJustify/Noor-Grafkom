"""Cut-corner slate surfaces with stable hit areas and visible focus."""

import pygame

from ... import config
from .theme import CREAM, DISABLED, EDGE, GOLD, HOVER, NIGHT, PRESSED, SLATE


class ChromeMixin:
    def _ui_panel(self, rect, fill=SLATE, edge=EDGE, width=1):
        l, t, r, b = rect.left, rect.top, rect.right - 1, rect.bottom - 1
        cut = 8
        points = ((l, t), (r - cut, t), (r, t + cut), (r, b),
                  (l + cut, b), (l, b - cut))
        pygame.draw.polygon(self.canvas, fill, points)
        pygame.draw.lines(self.canvas, edge, True, points, width)

    def _ui_card(self, rect, index):
        enabled = self._menu_enabled(index)
        hovered = enabled and self.menu_hover == (self.state, index)
        pressed = hovered and self.menu_press == (self.state, index)
        focused = enabled and self.menu_index == index and self.state != "playing"
        fill = (PRESSED if pressed else HOVER if hovered else SLATE) if enabled else NIGHT
        self._ui_panel(rect, fill, GOLD if focused else EDGE, 2 if focused else 1)
        if focused or hovered:
            # An inset notch shows focus; a top rule shows hover. Neither moves the target.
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

    def _ui_scrim(self):
        if not hasattr(self, "_island_scrim"):
            self._island_scrim = pygame.Surface(config.SIZE, pygame.SRCALPHA)
            self._island_scrim.fill((*NIGHT, 146))
        self.canvas.blit(self._island_scrim, (0, 0))
