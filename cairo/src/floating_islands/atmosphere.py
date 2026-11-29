"""Transparent overlays; motion, if needed, belongs to the game."""

from random import Random

from ink import LICHEN, bezier, line, oval, polygon, ramp, source


MIST = "#c8d2c6"
STARDUST = "#d8dfcb"


def floating_clouds(ctx):
    for x, y, wide, high, strength in ((15, 12, 1, 1, 0.19), (194, 72, 0.64, 0.67, 0.17),
                                       (41, 84, 0.73, 0.76, 0.11)):
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(wide, high)
        pigment = ramp((0, 0, 530, 0), (0, MIST, 0), (0.22, MIST, strength * 0.65),
                       (0.55, MIST, strength), (0.8, MIST, strength * 0.21), (1, MIST, 0))
        bezier(ctx, (0, 41), ((62, 49, 99, 21, 173, 25), (214, 12, 240, 2, 282, 16),
                              (338, 9, 335, 27, 382, 26), (429, 25, 440, 41, 528, 38),
                              (471, 50, 430, 48, 392, 55), (332, 58, 316, 43, 270, 48),
                              (220, 57, 174, 53, 135, 52), (94, 64, 50, 58, 0, 41)), pigment)
        bezier(ctx, (47, 50), ((164, 53, 201, 35, 300, 32), (357, 37, 384, 40, 457, 46),
                               (378, 42, 334, 54, 289, 51), (223, 44, 150, 60, 47, 50)), pigment)
        ctx.restore()


def atmospheric_fog(ctx):
    # A horizontal density field masked with a vertical feather keeps the overlay free of hard bounds.
    density = ramp((0, 0, 960, 0), (0, MIST, 0), (0.23, "#adc1bf", 0.29),
                   (0.52, "#c7d3c2", 0.08), (0.72, MIST, 0.24), (1, MIST, 0))
    feather = ramp((0, 0, 0, 270), (0, MIST, 0), (0.26, MIST, 0.49), (0.48, MIST, 0.85),
                   (0.67, MIST, 0.63), (1, MIST, 0))
    source(ctx, density)
    ctx.mask(feather)
    for y, length, thickness, tint in ((84, 430, 31, "#a3b9b9"), (129, 372, 33, MIST), (178, 405, 24, "#bbcabc")):
        ctx.save()
        ctx.translate(467 + y % 53, y)
        ctx.scale(length, thickness)
        oval(ctx, 0, 0, 1, 1, ramp((0, 0, 0, 0, 0, 1), (0, tint, 0.085), (1, tint, 0)))
        ctx.restore()


def floating_particles(ctx):
    rng = Random(52)
    for _ in range(69):
        x, y = rng.uniform(12, 468), rng.uniform(15, 245)
        size = rng.uniform(0.55, 2.5)
        oval(ctx, x, y, size, size * rng.uniform(0.59, 0.95), rng.choice(("#a2a58b", MIST, LICHEN)),
             rng.uniform(0.20, 0.74))
    for x, y, size in ((91, 179, 4), (163, 102, 6), (261, 178, 3), (306, 91, 4), (387, 64, 5), (427, 144, 4)):
        line(ctx, ((x - size, y + size * 0.45), (x + size, y - size * 0.45)), LICHEN, 1.1, 0.63)
        oval(ctx, x + size, y - size * 0.45, 1.8, 1.2, MIST, 0.77)


def light_rays(ctx):
    for x, spread, dest, strength in ((352, 44, 43, 0.21), (376, 18, 168, 0.18),
                                       (405, 27, 259, 0.13), (427, 20, 338, 0.10)):
        ctx.save()
        points = ((x - 5, 7), (x + 8, 7), (dest + spread, 332), (dest - spread * 0.48, 332))
        pigment = ramp((x, 7, dest, 330), (0, MIST, 0), (0.22, STARDUST, strength),
                       (0.49, "#c5d4c1", strength * 0.67), (1, MIST, 0))
        polygon(ctx, points, pigment)
        polygon(ctx, ((x, 8), (x + 3, 8), (dest + spread * 0.41, 307), (dest + spread * 0.14, 307)),
                ramp((x, 10, dest, 307), (0, MIST, 0), (0.21, MIST, strength * 0.4), (1, MIST, 0)))
        ctx.restore()


def star_particles(ctx):
    rng = Random(94)
    for _ in range(88):
        x, y = rng.uniform(9, 947), rng.uniform(9, 343)
        r = rng.uniform(0.45, 1.28)
        oval(ctx, x, y, r, r, STARDUST, rng.uniform(0.20, 0.64) * (1 - y / 570))
    for x, y, size in ((85, 97, 2), (266, 66, 3), (383, 124, 2.6), (504, 41, 2.7),
                       (661, 105, 3.8), (815, 71, 2.9), (922, 171, 2.8)):
        halo = ramp((x, y, 0, x, y, size * 2.7), (0, STARDUST, 0.27), (1, STARDUST, 0))
        oval(ctx, x, y, size * 2.7, size * 2.7, halo)
        polygon(ctx, ((x, y - size * 1.6), (x + 0.7, y - 0.65), (x + size, y), (x + 0.7, y + 0.65),
                      (x, y + size * 1.6), (x - 0.7, y + 0.65), (x - size, y), (x - 0.7, y - 0.65)),
                ramp((x, y - size, x, y + size), (0, STARDUST, 0.38), (0.5, STARDUST, 0.80), (1, STARDUST, 0.38)))


def wind_trails(ctx):
    trails = (
        ((13, 100), ((52, 125, 116, 86, 169, 87), (212, 88, 231, 96, 259, 68), (287, 38, 324, 38, 372, 57)), 2.8),
        ((18, 127), ((127, 151, 161, 103, 222, 122), (257, 135, 301, 118, 306, 97), (310, 82, 325, 80, 350, 81)), 1.6),
        ((61, 68), ((119, 74, 146, 41, 186, 43), (222, 46, 257, 42, 287, 23)), 1.8),
        ((100, 163), ((151, 170, 171, 136, 217, 143), (264, 150, 282, 147, 327, 124)), 1.3),
    )
    for start, points, width in trails:
        tint = ramp((*start, *points[-1][-2:]), (0, LICHEN, 0), (0.22, LICHEN, 0.20),
                    (0.56, STARDUST, 0.48), (0.78, LICHEN, 0.21), (1, LICHEN, 0))
        bezier(ctx, start, points, tint, width)


SPRITES = {
    "floating_clouds": (560, 150, floating_clouds),
    "atmospheric_fog": (960, 270, atmospheric_fog),
    "floating_particles": (480, 266, floating_particles),
    "light_rays": (465, 350, light_rays),
    "star_particles": (960, 360, star_particles),
    "wind_trails": (385, 185, wind_trails),
}
