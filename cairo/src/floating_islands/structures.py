"""Masonry and timber left behind when the old route broke apart."""

from math import pi, tau

import cairo

from ink import BONE, INK, LEAF, LOAM, MOSS, PEAT, SHALE, SLATE, STONE
from ink import bezier, fill, line, oval, path, polygon, ramp, rect, shard, source


LANDINGS = {
    "floating_staircases": ((13, 61, 138), (59, 101, 116), (101, 146, 93),
                            (145, 191, 70), (192, 238, 47), (236, 282, 24)),
    "broken_bridges": ((16, 119, 52), (230, 334, 58)),
    "suspended_platforms": ((46, 232, 122),),
}


def arch_opening(ctx, cx, spring, radius, foot):
    ctx.new_sub_path()
    ctx.move_to(cx - radius, foot)
    ctx.line_to(cx - radius, spring)
    ctx.arc(cx, spring, radius, pi, tau)
    ctx.line_to(cx + radius, foot)
    ctx.close_path()


def floating_ruins(ctx):
    base = ((16, 151), (62, 144), (157, 145), (220, 138), (297, 153), (279, 176),
            (236, 184), (212, 203), (182, 200), (158, 213), (143, 201), (112, 202),
            (95, 186), (68, 181), (53, 170), (28, 171))
    polygon(ctx, base, ramp((110, 147, 120, 213), (0, SLATE), (1, INK)), INK, 1.5)
    line(ctx, ((17, 151), (62, 145), (143, 147), (191, 143), (222, 139), (292, 152)), LEAF, 2)
    for x, y, w, h in ((32, 145, 22, 14), (59, 147, 26, 11), (248, 146, 21, 13), (275, 150, 16, 10),
                       (198, 208, 11, 10)):
        shard(ctx, x, y, w, h)
    wall = ((48, 146), (48, 98), (57, 94), (57, 63), (72, 63), (72, 52), (92, 59),
            (101, 43), (131, 45), (131, 30), (155, 27), (169, 39), (193, 40), (193, 52),
            (214, 49), (229, 57), (249, 55), (242, 74), (249, 91), (241, 104), (242, 143))
    ctx.save()
    path(ctx, wall)
    ctx.clip_preserve()
    arch_opening(ctx, 145, 105, 29, 150)
    arch_opening(ctx, 205, 84, 9, 113)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    # Keep the doorway open on every backdrop, including the masonry courses.
    ctx.clip()
    rect(ctx, 46, 25, 210, 125, ramp((67, 40, 216, 169), (0, STONE), (0.58, SLATE), (1, SHALE)))
    for i, y in enumerate((52, 71, 92, 114, 134)):
        line(ctx, ((49, y), (250, y - 2)), INK, 1.5, 0.72)
        line(ctx, ((51, y - 1.3), (249, y - 3.3)), BONE, 1, 0.36)
        for x in range(57 + (i % 2) * 17, 252, 26):
            line(ctx, ((x, y - 17), (x - 2, y - 9), (x, y)), INK, 1.35, 0.65)
            if (x + i) % 3 == 0:
                rect(ctx, x + 2, y - 17, 20, 7, "#738279")
    ctx.restore()
    path(ctx, wall)
    arch_opening(ctx, 145, 105, 29, 146)
    arch_opening(ctx, 205, 84, 9, 113)
    ctx.set_line_width(1.8)
    source(ctx, INK)
    ctx.stroke()
    line(ctx, ((63, 85), (78, 87), (87, 76), (93, 85), (113, 85)), LEAF, 2, 0.8)
    line(ctx, ((224, 58), (219, 72), (225, 81), (223, 105)), INK, 1.6)
    line(ctx, ((158, 34), (158, 47), (169, 64), (161, 74)), INK, 1.7)
    line(ctx, ((61, 151), (82, 157), (104, 154), (114, 161), (184, 162), (217, 153), (233, 155)), BONE, 1.5, 0.65)


def pillar(ctx, x, bottom, width, height):
    ctx.save()
    ctx.translate(x, bottom)
    ctx.scale(width / 60, height / 140)
    polygon(ctx, ((0, -13), (61, -13), (57, 0), (4, 0)), SHALE, INK, 1.3)
    polygon(ctx, ((6, -22), (55, -22), (59, -13), (2, -13)), STONE, INK, 1.2)
    polygon(ctx, ((13, -132), (25, -125), (33, -139), (44, -128), (50, -132), (49, -22),
                  (12, -22)), ramp((10, 0, 51, 0), (0, SLATE), (0.38, STONE), (1, SHALE)), INK, 1.4)
    polygon(ctx, ((13, -132), (24, -136), (34, -141), (54, -138), (50, -132), (44, -128),
                  (33, -139), (25, -125)), BONE, INK, 1.05)
    for pos in (21, 29, 37, 44):
        line(ctx, ((pos, -115), (pos - 0.6, -36)), SHALE, 2.3, 0.9)
        line(ctx, ((pos + 2, -115), (pos + 1.4, -39)), BONE, 0.8, 0.48)
    line(ctx, ((49, -94), (37, -91), (30, -75), (14, -76)), INK, 1.45)
    line(ctx, ((10, -16), (48, -16)), BONE, 0.8, 0.8)
    ctx.restore()


def broken_pillars(ctx):
    pillar(ctx, 15, 169, 87, 138)
    pillar(ctx, 95, 152, 61, 75)
    for item in ((115, 163, 13, 8), (104, 177, 19, 8), (142, 174, 24, 10), (78, 174, 14, 8)):
        shard(ctx, *item)


def ancient_arches(ctx):
    cx, spring = 114, 102
    for x in (26, 159):
        pillar(ctx, x - 4, 218, 51, 115)
        rect(ctx, x - 1, spring - 2, 43, 13, STONE)
        rect(ctx, x, spring + 11, 41, 7, SHALE)
    for i in range(9):
        ctx.new_path()
        start, end = pi + i * pi / 9 + 0.007, pi + (i + 1) * pi / 9 - 0.007
        outer = 89 if i == 4 else 84 + (i * 7) % 4
        inner = 47 if i == 4 else 51
        ctx.arc(cx, spring, outer, start, end)
        ctx.arc_negative(cx, spring, inner, end, start)
        ctx.close_path()
        fill(ctx, ramp((52, 26, 176, 124), (0, STONE), (0.47, "#92998a"), (1, SLATE)), INK, 1.5)
        ctx.arc(cx, spring, outer - 5, start + 0.027, end - 0.027)
        source(ctx, BONE, 0.46)
        ctx.set_line_width(1.1)
        ctx.stroke()
    line(ctx, ((111, 19), (106, 37), (117, 48)), INK, 1.8)
    line(ctx, ((180, 124), (183, 150), (177, 167)), INK, 1.7)
    line(ctx, ((37, 101), (56, 93), (63, 87)), MOSS, 2, 0.85)
    for item in ((67, 217, 23, 10), (145, 222, 15, 8), (173, 226, 17, 6)):
        shard(ctx, *item)


def floating_staircases(ctx):
    for i, (left, right, y) in enumerate(LANDINGS["floating_staircases"]):
        outline = ((left, y), (right, y), (right, y + 10), (right - 7, y + 14),
                   (right - 11, y + 18), (left + 17, y + 20), (left + 8, y + 13), (left, y + 10))
        polygon(ctx, outline, ramp((left, y, left + 10, y + 24), (0, STONE), (1, SHALE)), INK, 1.1)
        line(ctx, ((left + 1, y + 1), (right - 1, y + 1)), BONE, 1.35)
        line(ctx, ((left + 15 + i % 3 * 2, y + 3), (left + 22, y + 8), (left + 21, y + 14)), INK, 1.15)
        if i % 2 == 0:
            shard(ctx, left + 19, y + 28, 7, 8)


def broken_bridges(ctx):
    for left, right, y in LANDINGS["broken_bridges"]:
        polygon(ctx, ((left, y), (right, y), (right + 2, y + 10), (right - 6, y + 14),
                      (left + 23, y + 12), (left + 4, y + 14), (left, y + 8)), LOAM, INK, 1.2)
        line(ctx, ((left + 1, y + 0.75), (right - 1, y + 0.75)), BONE, 1.5, 0.9)
        for x in range(left + 10, right - 2, 15):
            line(ctx, ((x, y + 2), (x + 2, y + 9)), PEAT, 1.8)
            oval(ctx, x - 2, y + 6, 1.2, 1.2, BONE, 0.7)
    for x, y, tilt in ((130, 77, 0.3), (149, 97, 0.56), (168, 126, 0.8),
                       (218, 85, -0.4), (202, 108, -0.69)):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(tilt)
        polygon(ctx, ((-11, -5), (10, -4), (8, 5), (-8, 3)), LOAM, INK, 1.2)
        line(ctx, ((-9, -4), (8, -3)), BONE, 1.1, 0.75)
        ctx.restore()
    for start, segments in (
        ((18, 61), ((107, 66, 130, 74, 147, 99), (157, 114, 174, 128, 181, 153))),
        ((332, 69), ((260, 65, 224, 77, 208, 99), (206, 112, 191, 124, 197, 142))),
        ((119, 65), ((111, 81, 123, 104, 140, 110),)),
    ):
        bezier(ctx, start, segments, INK, 4.8)
        bezier(ctx, start, segments, LOAM, 2.6)
    for item in ((180, 165, 7, 9), (197, 155, 9, 11), (152, 141, 14, 8)):
        shard(ctx, *item, front=LOAM, side=PEAT)


def suspended_platforms(ctx):
    for x, far_x, bow in ((76, 34, -7), (202, 244, 7)):
        oval(ctx, x, 18, 9, 10, SHALE)
        oval(ctx, x, 18, 5, 6, STONE)
        bezier(ctx, (x, 23), ((x + bow, 54, far_x - bow, 103, far_x, 129),), INK, 6)
        bezier(ctx, (x, 23), ((x + bow, 54, far_x - bow, 103, far_x, 129),), LOAM, 3.4)
        for t in (0.18, 0.29, 0.46, 0.63, 0.75):
            k = x + (far_x - x) * t
            oval(ctx, k, 21 + 104 * t, 2, 0.8, BONE, 0.7)
    polygon(ctx, ((16, 122), (262, 122), (259, 143), (245, 152), (214, 149), (185, 154),
                  (150, 152), (118, 158), (83, 151), (28, 150), (18, 141)),
            ramp((15, 119, 17, 155), (0, STONE), (0.3, LOAM), (1, PEAT)), INK, 1.5)
    line(ctx, ((17, 122.7), (261, 122.7)), BONE, 1.5)
    for x in range(28, 259, 22):
        line(ctx, ((x, 125), (x + 2, 143)), PEAT, 1.5)
        oval(ctx, x + 4, 133, 2, 1.7, STONE, 0.9)
    line(ctx, ((28, 144), (79, 144), (116, 148), (158, 142), (196, 147), (248, 143)), SHALE, 3)


SPRITES = {
    "floating_ruins": (310, 220, floating_ruins),
    "broken_pillars": (170, 185, broken_pillars),
    "ancient_arches": (228, 232, ancient_arches),
    "floating_staircases": (295, 178, floating_staircases),
    "broken_bridges": (350, 177, broken_bridges),
    "suspended_platforms": (278, 172, suspended_platforms),
}
