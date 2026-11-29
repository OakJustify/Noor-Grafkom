"""Pycairo Asset Renderer — FR-08: Vector asset generation with pycairo.

Provides deterministic, resolution-independent asset rendering for NÜR.
All illustrations use cairo.Context drawing operations (paths, gradients, patterns).
"""

from __future__ import annotations

import argparse
import math
import random
from dataclasses import dataclass
from pathlib import Path

import cairo

# Keep the original drawing settings with the art, independent of the game.
CANVAS_SIZE = (960, 540)
SEED = 0x4E00
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "cutscenes"


# ─── Helpers ───
def _rgb(r: int, g: int, b: int, a: float = 1.0) -> tuple[float, float, float, float]:
    """Convert 0-255 RGB to 0-1 cairo RGBA."""
    return (r / 255.0, g / 255.0, b / 255.0, a)


def _rgba(r: int, g: int, b: int, a: float) -> tuple[float, float, float, float]:
    return (r / 255.0, g / 255.0, b / 255.0, a / 255.0)


# ─── Color Palette (Storybook warm paper / night veil) ───
PALETTE = {
    "paper": _rgb(245, 238, 224),        # Cream paper
    "ink": _rgb(28, 24, 27),             # Dark ink
    "ink_light": _rgb(52, 43, 34),       # Lighter ink
    "ember": _rgb(198, 132, 62),         # Warm amber
    "ember_glow": _rgba(202, 146, 74, 180),
    "veil": _rgb(7, 8, 10),              # Night veil
    "veil_mid": _rgb(13, 13, 16),
    "shadow": _rgb(4, 5, 7),
    "brass": _rgb(160, 145, 126),
    "bone": _rgb(150, 141, 124),
    "ash": _rgb(24, 23, 26),
    "mist": _rgba(196, 132, 62, 60),
}


@dataclass
class RenderContext:
    """Wraps cairo surface + context with common settings."""
    surface: cairo.ImageSurface
    ctx: cairo.Context
    width: int
    height: int

    @classmethod
    def create(cls, width: int, height: int, seed: int = 0) -> RenderContext:
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        ctx = cairo.Context(surface)
        ctx.set_antialias(cairo.ANTIALIAS_BEST)
        return cls(surface, ctx, width, height)

    def save_png(self, path: Path) -> None:
        self.surface.write_to_png(str(path))

    # ─── Drawing primitives ───
    def fill_background(self, color: tuple[float, float, float, float]) -> None:
        self.ctx.set_source_rgba(*color)
        self.ctx.paint()

    def draw_rect(self, x: float, y: float, w: float, h: float,
                  fill: tuple[float, float, float, float] | None = None,
                  stroke: tuple[float, float, float, float] | None = None,
                  line_width: float = 1.0) -> None:
        self.ctx.rectangle(x, y, w, h)
        if fill:
            self.ctx.set_source_rgba(*fill)
            if stroke:
                self.ctx.fill_preserve()
                self.ctx.set_source_rgba(*stroke)
                self.ctx.set_line_width(line_width)
                self.ctx.stroke()
            else:
                self.ctx.fill()
        elif stroke:
            self.ctx.set_source_rgba(*stroke)
            self.ctx.set_line_width(line_width)
            self.ctx.stroke()

    def draw_circle(self, cx: float, cy: float, r: float,
                    fill: tuple[float, float, float, float] | None = None,
                    stroke: tuple[float, float, float, float] | None = None,
                    line_width: float = 1.0) -> None:
        self.ctx.arc(cx, cy, r, 0, 2 * math.pi)
        if fill:
            self.ctx.set_source_rgba(*fill)
            if stroke:
                self.ctx.fill_preserve()
                self.ctx.set_source_rgba(*stroke)
                self.ctx.set_line_width(line_width)
                self.ctx.stroke()
            else:
                self.ctx.fill()
        elif stroke:
            self.ctx.set_source_rgba(*stroke)
            self.ctx.set_line_width(line_width)
            self.ctx.stroke()

    def draw_ellipse(self, cx: float, cy: float, rx: float, ry: float,
                     fill: tuple[float, float, float, float] | None = None,
                     stroke: tuple[float, float, float, float] | None = None,
                     line_width: float = 1.0) -> None:
        self.ctx.save()
        self.ctx.translate(cx, cy)
        self.ctx.scale(rx, ry)
        self.ctx.arc(0, 0, 1, 0, 2 * math.pi)
        self.ctx.restore()
        if fill:
            self.ctx.set_source_rgba(*fill)
            if stroke:
                self.ctx.fill_preserve()
                self.ctx.set_source_rgba(*stroke)
                self.ctx.set_line_width(line_width)
                self.ctx.stroke()
            else:
                self.ctx.fill()
        elif stroke:
            self.ctx.set_source_rgba(*stroke)
            self.ctx.set_line_width(line_width)
            self.ctx.stroke()

    def draw_line(self, x1: float, y1: float, x2: float, y2: float,
                  color: tuple[float, float, float, float],
                  line_width: float = 1.0,
                  dash: list[float] | None = None) -> None:
        self.ctx.set_source_rgba(*color)
        self.ctx.set_line_width(line_width)
        if dash:
            self.ctx.set_dash(dash)
        self.ctx.move_to(x1, y1)
        self.ctx.line_to(x2, y2)
        self.ctx.stroke()
        if dash:
            self.ctx.set_dash([])

    def draw_radial_glow(self, cx: float, cy: float, radius: float,
                         color_center: tuple[float, float, float, float],
                         color_edge: tuple[float, float, float, float]) -> None:
        pattern = cairo.RadialGradient(cx, cy, 0, cx, cy, radius)
        pattern.add_color_stop_rgba(0, *color_center)
        pattern.add_color_stop_rgba(1, *color_edge)
        self.ctx.set_source(pattern)
        self.ctx.arc(cx, cy, radius, 0, 2 * math.pi)
        self.ctx.fill()

    def draw_linear_gradient(self, x1: float, y1: float, x2: float, y2: float,
                             stops: list[tuple[float, tuple[float, float, float, float]]]) -> None:
        """stops = [(offset, (r,g,b,a)), ...] offset 0-1"""
        pattern = cairo.LinearGradient(x1, y1, x2, y2)
        for offset, color in stops:
            pattern.add_color_stop_rgba(offset, *color)
        self.ctx.set_source(pattern)

    def noise_texture(self, seed: int, density: int = 200,
                      base_color: tuple[float, float, float, float] = (0, 0, 0, 0.02)) -> None:
        """Procedural paper grain noise."""
        rng = random.Random(seed)
        for _ in range(density):
            x = rng.uniform(0, self.width)
            y = rng.uniform(0, self.height)
            r = rng.uniform(0.5, 1.5)
            alpha = rng.uniform(base_color[3] * 0.5, base_color[3] * 1.5)
            self.ctx.set_source_rgba(base_color[0], base_color[1], base_color[2], alpha)
            self.ctx.arc(x, y, r, 0, 2 * math.pi)
            self.ctx.fill()

    def vignette(self, color: tuple[float, float, float, float] = (0, 0, 0, 0.4),
                 radius_mult: float = 1.2) -> None:
        """Radial vignette overlay."""
        cx, cy = self.width / 2, self.height / 2
        max_r = math.hypot(cx, cy) * radius_mult
        pattern = cairo.RadialGradient(cx, cy, 0, cx, cy, max_r)
        pattern.add_color_stop_rgba(0, 0, 0, 0, 0)
        pattern.add_color_stop_rgba(1, *color)
        self.ctx.set_source(pattern)
        self.ctx.rectangle(0, 0, self.width, self.height)
        self.ctx.fill()


# ─── Ending Illustrations (FR-08) ───
def render_frame_warmth(ctx: RenderContext, seed: int = 1) -> None:
    """Ending 1: Warmth - a hearth, a chair, a memory."""
    rng = random.Random(SEED + seed)

    # Night veil base
    ctx.fill_background(PALETTE["veil"])

    # Paper grain
    ctx.noise_texture(seed + 100, density=300, base_color=(1, 1, 1, 0.015))

    # Hearth rectangle (warm paper)
    ctx.draw_rect(260, 80, 440, 400, fill=PALETTE["paper"])

    # Inner shadow
    ctx.draw_rect(284, 104, 392, 376, fill=_rgba(18, 17, 19, 230))

    # Ember glow (radial gradient)
    ctx.draw_radial_glow(480, 332, 180,
                         _rgba(202, 146, 74, 180),
                         _rgba(202, 146, 74, 0))

    # Chair back
    ctx.draw_rect(400, 360, 160, 12, fill=PALETTE["ink_light"])

    # Chair legs
    ctx.draw_rect(415, 372, 10, 78, fill=PALETTE["ink_light"])
    ctx.draw_rect(535, 372, 10, 78, fill=PALETTE["ink_light"])

    # Ember in hearth
    ctx.draw_ellipse(470, 315, 10, 17, fill=PALETTE["ember"])

    # Vignette
    ctx.vignette(_rgba(0, 0, 0, 0.35))


def render_frame_fractured(ctx: RenderContext, seed: int = 2) -> None:
    """Ending 2: Fractured - broken frames, scattered memories."""
    rng = random.Random(SEED + seed)

    ctx.fill_background(_rgb(13, 13, 16))
    ctx.noise_texture(seed + 100, density=250, base_color=(1, 1, 1, 0.01))

    # Three fractured frames
    for offset in (-26, 0, 34):
        intensity = 30 - abs(offset) // 4
        ctx.draw_rect(330 + offset, 70, 300, 410,
                      stroke=_rgb(intensity, 28, 31), line_width=2)

    # Central circle (fractured lens)
    ctx.draw_circle(690, 160, 58, stroke=PALETTE["ink_light"], line_width=3)

    # Cross hairs
    ctx.draw_line(690, 160, 690, 114, PALETTE["brass"], line_width=3)
    ctx.draw_line(690, 160, 726, 160, PALETTE["brass"], line_width=2)
    ctx.draw_line(690, 160, 660, 190, PALETTE["brass"], line_width=2)

    # Three shadow figures
    for x in (170, 250, 810):
        ctx.draw_ellipse(x, 250, 30, 95, fill=PALETTE["ash"])

    ctx.vignette(_rgba(0, 0, 0, 0.4))


def render_frame_labyrinth(ctx: RenderContext, seed: int = 3) -> None:
    """Ending 3: Labyrinth - corridors of memory."""
    rng = random.Random(SEED + 33)

    ctx.fill_background(_rgb(10, 11, 14))
    ctx.noise_texture(seed + 100, density=200, base_color=(1, 1, 1, 0.008))

    # Vertical corridors
    for _ in range(9):
        x = rng.uniform(40, 860)
        w = rng.uniform(40, 110)
        ctx.draw_rect(x, 0, w, ctx.height, fill=_rgb(23, 23, 27))

    # Horizontal corridors
    for _ in range(7):
        y = rng.uniform(40, 500)
        h = rng.uniform(18, 44)
        ctx.draw_rect(0, y, ctx.width, h, fill=_rgb(19, 19, 23))

    # Memory beacons
    for x, y in ((320, 180), (610, 300), (790, 140)):
        ctx.draw_rect(x - 10, y - 14, 20, 28, fill=PALETTE["bone"])
        ctx.draw_circle(x, y, 4, fill=PALETTE["ember"])

    ctx.vignette(_rgba(0, 0, 0, 0.45))


def render_frame_end(ctx: RenderContext, seed: int = 4) -> None:
    """Ending 4: End - final page, fading light."""
    ctx.fill_background(_rgb(7, 8, 10))
    ctx.noise_texture(seed + 100, density=180, base_color=(1, 1, 1, 0.006))

    # Outer book cover
    ctx.draw_rect(300, 90, 360, 380, fill=_rgb(24, 23, 26))
    # Inner page
    ctx.draw_rect(322, 112, 316, 336, fill=_rgb(4, 5, 7))
    # Brass clasp line
    ctx.draw_rect(322, 452, 316, 4, fill=PALETTE["brass"])

    # Fading glow from spine
    ctx.draw_radial_glow(480, 360, 160,
                         _rgba(206, 160, 96, 140),
                         _rgba(206, 160, 96, 0))

    # Final ember
    ctx.draw_ellipse(455, 300, 25, 55, fill=_rgb(16, 15, 18))

    ctx.vignette(_rgba(0, 0, 0, 0.5))


# ─── Registry ───
RENDERERS = {
    "warmth": render_frame_warmth,
    "fractured": render_frame_fractured,
    "labyrinth": render_frame_labyrinth,
    "end": render_frame_end,
}


def generate_all(output_dir: Path) -> list[Path]:
    """Generate all ending illustrations as PNG via pycairo."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []

    for key, renderer in RENDERERS.items():
        rc = RenderContext.create(*CANVAS_SIZE)
        renderer(rc)
        path = output_dir / f"{key}.png"
        rc.save_png(path)
        written.append(path)

    return written


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Noor's four Pycairo ending illustrations.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT,
                        help="Output directory (default: cairo/assets/cutscenes in this project).")
    for p in generate_all(parser.parse_args().output_dir):
        print(p)