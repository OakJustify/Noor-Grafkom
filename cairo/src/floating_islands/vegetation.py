"""Sparse slate-green growth with cool light for the echo plants."""

from math import pi, tau
from random import Random

from ink import BONE, INK, LEAF, LICHEN, LOAM, MOSS, PEAT, SHALE
from ink import bezier, line, oval, ramp


def leaf(ctx, x, y, length, span, angle, paint, vein=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    bezier(ctx, (0, 0), ((length * 0.20, -span, length * 0.64, -span, length, 0),
                         (length * 0.54, span * 0.78, length * 0.21, span * 0.80, 0, 0)), paint)
    if vein:
        bezier(ctx, (1, 0), ((length * 0.28, -1, length * 0.56, 0.8, length * 0.79, 0),), vein, 0.8, 0.58)
    ctx.restore()


def floating_grass(ctx):
    rng = Random(31)
    oval(ctx, 89, 60, 74, 6, SHALE, 0.32)
    for x, scale in ((25, 0.66), (46, 0.72), (64, 0.94), (99, 1), (124, 0.74), (148, 0.67)):
        for _ in range(7):
            d, h = rng.uniform(-18, 25) * scale, rng.uniform(13, 53) * scale
            y = rng.uniform(56, 63)
            tip = (x + d, y - h)
            bezier(ctx, (x - 3, y), ((x - 5, y - h * 0.59, x + d * 0.48, y - h * 0.81, *tip),
                                    (x + d * 0.67, y - h * 0.60, x + 4, y - h * 0.37, x + 3, y + 1)),
                   rng.choice((SHALE, MOSS, MOSS, LEAF)))
    for x, y in ((45, 36), (78, 27), (97, 21), (122, 32), (143, 31)):
        bezier(ctx, (x - 12, 58), ((x - 13, 49, x - 2, y + 9, x, y),), LEAF, 1)
        for i in range(3):
            oval(ctx, x - i, y + i * 2.4, 2.4 - i * 0.35, 1.15, BONE, 0.8)


def small_trees(ctx):
    bezier(ctx, (68, 170), ((84, 148, 83, 122, 75, 93), (71, 77, 61, 64, 54, 56),
                           (74, 67, 85, 86, 91, 112), (101, 93, 114, 81, 151, 69),
                           (126, 81, 104, 106, 98, 126), (95, 144, 95, 162, 112, 174),
                           (97, 172, 84, 174, 68, 170)), ramp((58, 103, 104, 153), (0, LOAM), (1, PEAT)))
    for start, segments, weight in (
        ((94, 122), ((94, 94, 108, 71, 114, 50),), 5.6),
        ((80, 99), ((62, 85, 47, 83, 24, 91),), 4.1),
        ((95, 111), ((102, 82, 90, 61, 77, 50),), 3.6),
        ((112, 93), ((125, 79, 144, 87, 156, 78),), 2.2),
    ):
        bezier(ctx, start, segments, LOAM, weight)
    for x, y, rx, ry in ((53, 70, 29, 12), (27, 91, 20, 7), (116, 53, 31, 14), (144, 72, 24, 10),
                         (88, 39, 25, 13), (65, 48, 29, 9), (126, 31, 27, 12), (106, 23, 24, 9)):
        oval(ctx, x + 2, y + 4, rx, ry, SHALE)
        oval(ctx, x, y, rx, ry, MOSS)
        oval(ctx, x - 4, y - 3, rx * 0.65, ry * 0.43, LEAF, 0.48)
        for shift in (-1, 1):
            leaf(ctx, x + shift * rx * 0.51, y - 1, rx * 0.43, 3.5, -0.2 + shift * 0.3, LEAF)
    bezier(ctx, (85, 163), ((92, 149, 95, 132, 91, 115),), BONE, 1.2, 0.58)
    bezier(ctx, (95, 160), ((100, 169, 110, 171, 122, 172),), LOAM, 2)
    line(ctx, ((73, 169), (60, 174), (52, 175)), LOAM, 2)


def hanging_vines(ctx):
    vines = (
        ((24, 12), ((7, 63, 78, 55, 51, 102), (24, 139, 62, 148, 42, 183)),
         ((24, 31), (44, 55), (57, 82), (45, 113), (39, 142), (47, 165)), 2.5),
        ((69, 9), ((120, 50, 38, 89, 89, 131), (122, 155, 69, 188, 93, 215)),
         ((79, 30), (80, 52), (68, 77), (72, 108), (89, 130), (100, 156), (85, 183), (88, 204)), 3),
        ((129, 20), ((157, 41, 129, 72, 137, 103), (143, 122, 169, 134, 148, 168)),
         ((142, 37), (143, 59), (136, 83), (142, 112), (151, 131), (155, 147)), 2),
    )
    for start, segments, leaves, width in vines:
        bezier(ctx, start, segments, SHALE, width + 1.8)
        bezier(ctx, start, segments, MOSS, width)
        for i, (x, y) in enumerate(leaves):
            side = -1 if i % 2 else 1
            leaf(ctx, x, y, 11 + i % 3 * 3, 4.5, 0.45 if side > 0 else 2.46,
                 LEAF if i % 3 == 0 else MOSS, BONE)


def blossom(ctx, x, y, scale, rotation, paint):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rotation)
    ctx.scale(scale, scale)
    for i in range(5):
        leaf(ctx, 0, 0, 11, 4.2, tau * i / 5, paint)
    oval(ctx, 0, 0, 2.8, 2.7, LOAM)
    oval(ctx, -0.9, -0.9, 1.1, 0.9, BONE)
    ctx.restore()


def floating_flowers(ctx):
    for x, y, length, scale, flip in ((31, 38, 45, 1, 1), (62, 51, 37, 0.84, -1),
                                      (95, 35, 55, 1.31, 1), (113, 64, 26, 0.67, -1)):
        end = x + flip * 12
        bezier(ctx, (x, y), ((x - 3, y + length * 0.45, end - 10, y + length * 0.66, end, y + length),),
               MOSS, 2.3)
        leaf(ctx, x, y + length * 0.49, 15, 4, -0.59, LEAF, BONE)
        leaf(ctx, x + 2, y + length * 0.69, 12, 3.4, -2.44, MOSS, LEAF)
        blossom(ctx, x, y, scale, flip * 0.22, BONE if flip == 1 else LICHEN)
    for x, y, rot in ((15, 63, -0.9), (53, 20, -0.35), (70, 34, 1), (110, 15, 0.46), (116, 40, 0.35)):
        leaf(ctx, x, y, 8, 2.6, rot, LICHEN)


def glowing_plants(ctx):
    for x, y, scale, slant in ((46, 69, 0.85, -11), (77, 43, 1.23, 5), (107, 60, 0.96, 11)):
        radius = 29 * scale
        glow = ramp((x, y, 0, x, y, radius), (0, "#a6d6c3", 0.35), (0.37, LICHEN, 0.16),
                    (1, LICHEN, 0))
        oval(ctx, x, y, radius, radius, glow)
        end = (x - slant, 128 - scale * 3)
        bezier(ctx, end, ((x - 4, 109, x + slant, y + 18, x, y),), SHALE, 5)
        bezier(ctx, end, ((x - 5, 110, x + slant - 1, y + 18, x, y),), LEAF, 2.6)
        leaf(ctx, x + slant * 0.24, 102, 24 * scale, 6 * scale, -2.77, MOSS, LICHEN)
        leaf(ctx, x - slant * 0.3, 112, 19 * scale, 5 * scale, -0.64, LEAF, LICHEN)
        for i in range(5):
            leaf(ctx, x, y + 4, 12 * scale, 4 * scale, -pi * (0.10 + i * 0.2),
                 ("#639184", "#91baac", LICHEN, "#91baac", "#639184")[i])
        oval(ctx, x, y, 3.2 * scale, 2.8 * scale, "#e1e4c7")
    for x, y, r in ((35, 42, 1.1), (56, 29, 1.3), (97, 27, 1.1), (118, 38, 1.5), (88, 67, 1.5)):
        oval(ctx, x, y, r, r, LICHEN, 0.78)


def hanging_roots(ctx):
    roots = (
        ((20, 11), ((8, 39, 42, 56, 34, 87), (22, 106, 44, 119, 42, 133)), 8),
        ((52, 9), ((51, 34, 81, 40, 74, 74), (62, 113, 95, 115, 88, 145)), 13),
        ((100, 9), ((131, 36, 77, 67, 117, 100), (131, 114, 119, 135, 135, 144)), 11),
        ((145, 16), ((118, 47, 164, 60, 164, 81), (158, 112, 177, 109, 170, 127)), 8),
        ((180, 13), ((177, 34, 146, 55, 176, 70), (190, 79, 178, 94, 187, 108)), 5),
    )
    wood = ramp((0, 7, 0, 147), (0, LOAM), (0.46, PEAT), (1, INK))
    for start, segments, width in roots:
        bezier(ctx, start, segments, INK, width + 2.2)
        bezier(ctx, start, segments, wood, width)
        # The lower branches are finer than the roots they split off from.
        end = segments[-1][-2:]
        bezier(ctx, end, ((end[0] + 1, end[1] + 2, end[0] + 3, end[1] + 4, end[0] + 5, end[1] + 5),), INK, 1.5)
    for (x, y), direction in (((27, 57), -1), ((70, 49), 1), ((78, 94), -1), ((105, 90), 1),
                                ((152, 62), 1), ((164, 100), -1), ((36, 88), 1)):
        bezier(ctx, (x, y), ((x + 17 * direction, y + 11, x + 8 * direction, y + 23,
                              x + 22 * direction, y + 39),), PEAT, 2.1)
    for x, y, length in ((19, 25, 16), (57, 23, 21), (103, 22, 16), (134, 33, 21), (174, 30, 17)):
        bezier(ctx, (x, y), ((x - 3, y + length * 0.3, x + length * 0.36, y + length * 0.59,
                              x + length * 0.59, y + length),), "#a49473", 1.1, 0.46)


SPRITES = {
    "floating_grass": (178, 73, floating_grass),
    "small_trees": (174, 183, small_trees),
    "hanging_vines": (170, 228, hanging_vines),
    "floating_flowers": (134, 105, floating_flowers),
    "glowing_plants": (156, 145, glowing_plants),
    "hanging_roots": (200, 155, hanging_roots),
}
