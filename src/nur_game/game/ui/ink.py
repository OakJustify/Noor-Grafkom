"""Ink typography: fonts, line wrapping and paragraph drawing."""

from __future__ import annotations

import pygame

from ...baseline_game import load_font


class InkMixin:
    def _ui_font(self, size: int, title: bool = False) -> pygame.font.Font:
        cache = getattr(self, "_ui_font_cache", None)
        if cache is None:
            cache = {}
            self._ui_font_cache = cache
        key = (size, title)
        if key not in cache:
            cache[key] = load_font(size, title)
        return cache[key]

    def _ui_render(self, text: str, size: int, colour, title: bool, spacing: int):
        font = self._ui_font(size, title)
        if not spacing:
            return font.render(text, True, colour)
        glyphs = [font.render(ch, True, colour) for ch in text]
        width = sum(g.get_width() for g in glyphs) + spacing * max(0, len(glyphs) - 1)
        surface = pygame.Surface((max(1, width), font.get_height()), pygame.SRCALPHA)
        x = 0
        for glyph in glyphs:
            surface.blit(glyph, (x, 0))
            x += glyph.get_width() + spacing
        return surface

    def _ui_text(self, text: str, x: float, y: float, size: int, colour,
                 center: bool = False, title: bool = False,
                 spacing: int = 0, alpha: int = 255) -> None:
        cache = getattr(self, "_ui_text_cache", None)
        if cache is None:
            cache = {}
            self._ui_text_cache = cache
        line_height = size + 4
        for index, line in enumerate(text.split("\n")):
            key = (line, size, tuple(colour), title, spacing, alpha)
            part = cache.get(key)
            if part is None:
                part = self._ui_render(line, size, colour, title, spacing)
                if alpha < 255:
                    part.set_alpha(alpha)
                elif len(cache) < 800:
                    # Dynamic strings (distance, timers) must not grow forever.
                    cache[key] = part
            left = x - part.get_width() / 2 if center else x
            self.canvas.blit(part, (round(left), round(y + index * line_height)))

    def _ui_wrap(self, text: str, width: int, size: int, title: bool = False) -> list[str]:
        font = self._ui_font(size, title)
        lines: list[str] = []
        for paragraph in text.split("\n"):
            line = ""
            for word in paragraph.split():
                candidate = f"{line} {word}".strip()
                if line and font.size(candidate)[0] > width:
                    lines.append(line)
                    line = word
                else:
                    line = candidate
            lines.append(line)
        return lines

    def _ui_fit(self, text: str, width: int, size: int, title: bool = False) -> str:
        font = self._ui_font(size, title)
        if font.size(text)[0] <= width:
            return text
        while text and font.size(text + "…")[0] > width:
            text = text[:-1]
        return text.rstrip() + "…"

    def _ui_paragraph(self, text: str, x: float, y: float, size: int, colour,
                      width: int, title: bool = False, center: bool = False,
                      line_gap: int = 4) -> int:
        lines = self._ui_wrap(text, width, size, title)
        step = size + line_gap
        for index, line in enumerate(lines):
            self._ui_text(line, x, y + index * step, size, colour,
                          center=center, title=title)
        return y + len(lines) * step
