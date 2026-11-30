"""Compose the catalog and a 960 x 540 scene from the exported pictures."""

import cairo

from ink import BONE, line, ramp, rect, source


def place(ctx, sprite, x, y, scale: float = 1, opacity: float = 1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_surface(sprite)
    ctx.paint_with_alpha(opacity)
    ctx.restore()


def memory_passage(images):
    canvas = cairo.ImageSurface(cairo.FORMAT_RGB24, 960, 540)
    ctx = cairo.Context(canvas)
    # Back to front: atmosphere behind the route, cutout silhouettes on top.
    for asset, x, y, scale, opacity in (
        ("background/dreamlike_sky", 0, 0, 1, 1),
        ("atmosphere/star_particles", 0, 0, 1, 0.76),
        ("atmosphere/light_rays", 480, 6, 1.06, 0.67),
        ("atmosphere/floating_clouds", 14, 40, 0.87, 0.88),
        ("atmosphere/floating_clouds", 508, 120, 0.77, 0.82),
        ("background/abstract_mountains", 0, 225, 1, 1),
        ("background/distant_floating_islands", 0, 63, 1, 1),
        ("background/distant_ruins", 660, 92, 0.64, 1),
        ("background/large_floating_rocks", 115, 142, 0.32, 1),
        ("background/large_floating_rocks", 496, 370, 0.50, 1),
        ("atmosphere/atmospheric_fog", 0, 192, 1, 0.95),
        ("atmosphere/wind_trails", 224, 79, 1.10, 0.53),
        ("structures/broken_bridges", 482, 247, 0.90, 1),
        ("terrain/floating_soil_islands", -19, 320, 0.73, 1),
        ("terrain/floating_stone_platforms", 348, 265, 0.67, 1),
        ("terrain/hanging_cliffs", 713, 273, 0.76, 1),
        ("terrain/broken_island_edges", 849, 199, 0.52, 1),
        ("terrain/suspended_pebbles", 312, 333, 0.67, 1),
        ("structures/floating_staircases", 682, 337, 0.54, 1),
        ("structures/ancient_arches", 757, 143, 0.69, 1),
        ("structures/broken_pillars", 260, 269, 0.45, 1),
        ("vegetation/small_trees", 56, 201, 0.82, 1),
        ("vegetation/floating_grass", -3, 307, 0.61, 1),
        ("vegetation/floating_grass", 813, 265, 0.46, 1),
        ("vegetation/hanging_roots", 61, 390, 0.86, 1),
        ("vegetation/hanging_vines", 812, 342, 0.74, 1),
        ("vegetation/floating_flowers", 184, 282, 0.69, 1),
        ("vegetation/glowing_plants", 462, 203, 0.60, 1),
        ("environmental_objects/hanging_lanterns", 813, 178, 0.46, 1),
        ("environmental_objects/floating_books", 563, 173, 0.56, 1),
        ("environmental_objects/floating_clocks", 291, 188, 0.49, 1),
        ("atmosphere/floating_particles", 182, 160, 1, 0.76),
        ("atmosphere/atmospheric_fog", 0, 418, 1, 0.61),
    ):
        place(ctx, images[asset], x, y, scale, opacity)
    return canvas


def text(ctx, value, x, y, size, color, family="Segoe UI"):
    ctx.select_font_face(family)
    ctx.set_font_size(size)
    ctx.move_to(x, y)
    source(ctx, color)
    ctx.show_text(value)


def catalog(images, groups):
    width, top, row_height, margin, col_width = 1640, 151, 164, 36, 249
    rows = max(map(len, groups.values()))
    height = top + rows * row_height + 34
    canvas = cairo.ImageSurface(cairo.FORMAT_RGB24, width, height)
    ctx = cairo.Context(canvas)
    rect(ctx, 0, 0, width, height, "#151d28")
    text(ctx, "NOOR  /  ARSIP GRAFIKA", margin, 36, 14, "#adbba8")
    text(ctx, "Pulau ingatan", margin - 2, 88, 45, "#ece7cc", "Georgia")
    text(ctx, f"{len(images)} aset Pycairo, kanvas terpisah", width - 338, 85, 16, "#b9c5b9")
    line(ctx, ((margin, 105), (width - margin, 105)), "#566b6c")
    for col, (group, names) in enumerate(groups.items()):
        x = margin + col * (col_width + 14)
        text(ctx, group.replace("_", " ").title(), x, 135, 19.5, "#d2d6c0", "Georgia")
        for row, name in enumerate(names):
            y = top + row * row_height
            bg = ramp((x, y, x + col_width, y + 116), (0, "#293c48"), (1, "#3c4b51"))
            rect(ctx, x, y, col_width, 118, bg)
            sprite = images[f"{group}/{name}"]
            w, h = sprite.get_width(), sprite.get_height()
            scale = min((col_width - 16) / w, 106 / h, 1.36)
            place(ctx, sprite, x + (col_width - w * scale) / 2, y + (118 - h * scale) / 2, scale)
            text(ctx, name.replace("_", " ").title(), x + 2, y + 140, 15, "#e6e4d1")
            text(ctx, f"{w} x {h}", x + 2, y + 157, 11.5, "#a3b4b6")
    line(ctx, ((margin, height - 27), (width - margin, height - 27)), BONE, 1, 0.32)
    return canvas


def write_previews(folder, images, groups):
    folder.mkdir(parents=True, exist_ok=True)
    memory_passage(images).write_to_png(str(folder / "memory_passage.png"))
    catalog(images, groups).write_to_png(str(folder / "catalog.png"))
