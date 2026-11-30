"""Small line icons (ported from nur_game ui/icons)."""

from __future__ import annotations

import math

import pygame

from .theme import GOLD, GOLD_LIGHT


class IconMixin:
    def _ui_arrow(self, x: float, y: float, dx: int, dy: int, size: int, colour) -> None:
        tip = (x + dx * size, y + dy * size)
        pygame.draw.line(self.canvas, colour, (x, y), tip, 2)
        if dx:
            pygame.draw.line(self.canvas, colour, tip, (tip[0] - dx * 5, tip[1] - 4), 2)
            pygame.draw.line(self.canvas, colour, tip, (tip[0] - dx * 5, tip[1] + 4), 2)
        else:
            pygame.draw.line(self.canvas, colour, tip, (tip[0] - 4, tip[1] - dy * 5), 2)
            pygame.draw.line(self.canvas, colour, tip, (tip[0] + 4, tip[1] - dy * 5), 2)

    def _ui_icon(self, kind: str, cx: float, cy: float, size: float, colour) -> None:
        r = size / 2
        if kind == "flame":
            points = [(cx, cy - r), (cx + r * .58, cy - r * .05), (cx + r * .38, cy + r * .62),
                      (cx, cy + r * .9), (cx - r * .38, cy + r * .62), (cx - r * .58, cy - r * .05)]
            pygame.draw.polygon(self.canvas, colour, points, 2)
            pygame.draw.circle(self.canvas, colour, (round(cx), round(cy + r * .3)), max(1, round(r * .16)))
        elif kind == "thread":
            pygame.draw.arc(self.canvas, colour,
                            (round(cx - r), round(cy - r), round(2 * r), round(2 * r)), .4, 5.7, 2)
            pygame.draw.circle(self.canvas, colour, (round(cx + r * .72), round(cy - r * .62)), max(1, round(r * .16)))
        elif kind == "path":
            points = [(cx - r, cy + r * .55), (cx - r * .3, cy + r * .05),
                      (cx + r * .25, cy + r * .28), (cx + r, cy - r * .55)]
            pygame.draw.lines(self.canvas, colour, False, points, 2)
            pygame.draw.circle(self.canvas, colour, (round(points[1][0]), round(points[1][1])), 2)
            pygame.draw.circle(self.canvas, colour, (round(points[3][0]), round(points[3][1])), 2)
        elif kind == "gear":
            pygame.draw.circle(self.canvas, colour, (round(cx), round(cy)), round(r * .52), 2)
            for step in range(8):
                angle = step * math.tau / 8
                inner = (cx + math.cos(angle) * r * .72, cy + math.sin(angle) * r * .72)
                outer = (cx + math.cos(angle) * r * .98, cy + math.sin(angle) * r * .98)
                pygame.draw.line(self.canvas, colour, inner, outer, 2)
        elif kind == "door":
            pygame.draw.rect(self.canvas, colour,
                             (round(cx - r * .7), round(cy - r), round(r * 1.1), round(2 * r)), 2)
            self._ui_arrow(cx - r * .25, cy, 1, 0, round(r * .95), colour)
        elif kind == "back":
            self._ui_arrow(cx + r * .8, cy, -1, 0, round(r * 1.5), colour)
        elif kind == "sound":
            pygame.draw.polygon(self.canvas, colour,
                                [(cx - r, cy - r * .35), (cx - r * .45, cy - r * .35),
                                 (cx + r * .1, cy - r * .8), (cx + r * .1, cy + r * .8),
                                 (cx - r * .45, cy + r * .35), (cx - r, cy + r * .35)], 2)
            for scale in (.45, .8):
                pygame.draw.arc(self.canvas, colour,
                                (round(cx - r * .2), round(cy - r * scale), round(2 * r * scale),
                                 round(2 * r * scale)), -.8, .8, 2)
        elif kind == "loop":
            pygame.draw.arc(self.canvas, colour,
                            (round(cx - r), round(cy - r), round(2 * r), round(2 * r)), 1.0, 5.9, 2)
            pygame.draw.polygon(self.canvas, colour,
                                [(cx + r * .75, cy - r * .55), (cx + r * 1.05, cy - r * .2),
                                 (cx + r * .55, cy - r * .1)])
        elif kind == "sun":
            pygame.draw.circle(self.canvas, colour, (round(cx), round(cy)), round(r * .42), 2)
            for step in range(8):
                angle = step * math.tau / 8
                pygame.draw.line(self.canvas, colour,
                                 (cx + math.cos(angle) * r * .62, cy + math.sin(angle) * r * .62),
                                 (cx + math.cos(angle) * r * .95, cy + math.sin(angle) * r * .95), 2)
        elif kind == "lantern":
            pygame.draw.arc(self.canvas, colour,
                            (round(cx - r * .35), round(cy - r), round(r * .7), round(r * .7)), 0, math.pi, 2)
            pygame.draw.polygon(self.canvas, colour,
                                [(cx - r * .55, cy - r * .45), (cx + r * .55, cy - r * .45),
                                 (cx + r * .4, cy + r * .8), (cx - r * .4, cy + r * .8)], 2)
            pygame.draw.circle(self.canvas, GOLD_LIGHT, (round(cx), round(cy + r * .2)), max(1, round(r * .14)))
        elif kind == "storm":
            pygame.draw.lines(self.canvas, colour, False,
                              [(cx - r, cy + r * .6), (cx - r * .3, cy - r * .1),
                               (cx + r * .05, cy + r * .25), (cx + r * .45, cy - r * .45),
                               (cx + r, cy + r * .6)], 2)
            pygame.draw.lines(self.canvas, colour, False,
                              [(cx - r * .05, cy - r * .5), (cx + r * .2, cy - r * .1),
                               (cx - r * .05, cy - r * .05), (cx + r * .2, cy + r * .4)], 2)
        elif kind == "leaf":
            pygame.draw.polygon(self.canvas, colour,
                                [(cx - r * .7, cy + r * .5), (cx - r * .1, cy - r * .75),
                                 (cx + r * .8, cy - r * .35), (cx + r * .1, cy + r * .75)], 2)
            pygame.draw.line(self.canvas, colour, (cx - r * .5, cy + r * .45), (cx + r * .55, cy - r * .3), 2)
        else:
            pygame.draw.circle(self.canvas, colour, (round(cx), round(cy)), round(r * .5), 2)

    def _ui_toggle(self, rect: pygame.Rect, on: bool, selected: bool) -> None:
        track = (150, 122, 76) if on else (190, 177, 152)
        border = GOLD if selected else (138, 121, 94)
        pygame.draw.rect(self.canvas, track, rect, border_radius=rect.h // 2)
        pygame.draw.rect(self.canvas, border, rect, 2, border_radius=rect.h // 2)
        knob_x = rect.right - rect.h // 2 if on else rect.x + rect.h // 2
        pygame.draw.circle(self.canvas, (244, 235, 216), (knob_x, rect.centery), rect.h // 2 - 4)
        pygame.draw.circle(self.canvas, (156, 138, 106), (knob_x, rect.centery), rect.h // 2 - 4, 1)

    def _ui_chevron(self, x: float, y: float, colour) -> None:
        pygame.draw.lines(self.canvas, colour, False,
                          [(x - 3, y - 5), (x + 3, y), (x - 3, y + 5)], 2)