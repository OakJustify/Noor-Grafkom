"""Shared pigment and path operations for the memory islands."""

from math import tau

import cairo


INK = "#222934"
SHALE = "#38454e"
SLATE = "#5b6b6d"
STONE = "#7f8b84"
BONE = "#c9c9ae"
PEAT = "#433c39"
LOAM = "#66594a"
MOSS = "#69745b"
LEAF = "#97a487"
LICHEN = "#b5cec1"


def rgba(color, alpha: float = 1):
    return (*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)), alpha)


def source(ctx, paint, alpha: float = 1):
    if isinstance(paint, str):
        ctx.set_source_rgba(*rgba(paint, alpha))
    else:
        ctx.set_source(paint)


def ramp(coords, *stops):
    pattern = cairo.LinearGradient(*coords) if len(coords) == 4 else cairo.RadialGradient(*coords)
    for offset, color, *alpha in stops:
        pattern.add_color_stop_rgba(offset, *rgba(color, *alpha))
    return pattern


def path(ctx, points, closed=True):
    ctx.new_path()
    ctx.move_to(*points[0])
    for point in points[1:]:
        ctx.line_to(*point)
    if closed:
        ctx.close_path()


def fill(ctx, paint, outline=None, width: float = 1):
    source(ctx, paint)
    if outline is None:
        ctx.fill()
    else:
        ctx.fill_preserve()
        source(ctx, outline)
        ctx.set_line_width(width)
        ctx.stroke()


def polygon(ctx, points, paint, outline=None, width: float = 1):
    path(ctx, points)
    fill(ctx, paint, outline, width)


def line(ctx, points, paint, width: float = 1, alpha: float = 1):
    path(ctx, points, closed=False)
    source(ctx, paint, alpha)
    ctx.set_line_width(width)
    ctx.stroke()


def rect(ctx, x, y, w, h, paint):
    ctx.rectangle(x, y, w, h)
    fill(ctx, paint)


def oval(ctx, x, y, rx, ry, paint, alpha: float = 1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, tau)
    ctx.restore()
    source(ctx, paint, alpha)
    ctx.fill()


def bezier(ctx, start, segments, paint, width: float | None = None, alpha: float = 1):
    ctx.new_path()
    ctx.move_to(*start)
    for segment in segments:
        ctx.curve_to(*segment)
    source(ctx, paint, alpha)
    if width is None:
        ctx.close_path()
        ctx.fill()
    else:
        ctx.set_line_width(width)
        ctx.stroke()


def shard(ctx, x, y, w, h, front=SLATE, side=SHALE, lip=STONE):
    """Draw one chipped flake with a lit face and a darker shear."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(w / 40, h / 42)
    polygon(ctx, ((-20, -8), (-10, -19), (9, -21), (20, -10), (15, 9), (1, 21), (-12, 12)),
            front)
    polygon(ctx, ((6, -8), (20, -10), (15, 9), (1, 21), (-4, 4)), side)
    polygon(ctx, ((-20, -8), (-10, -19), (9, -21), (20, -10), (6, -8), (-6, -4)), lip)
    line(ctx, ((-17, -4), (-7, -1), (-2, 8), (3, 9)), INK, 0.9, 0.55)
    ctx.restore()
