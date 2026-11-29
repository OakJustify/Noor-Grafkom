"""Personal objects held in place as the island around them crumbles."""

from math import cos, sin, tau

import cairo

from ink import BONE, INK, LICHEN, LOAM, MOSS, PEAT, SHALE, SLATE, STONE
from ink import bezier, line, oval, polygon, ramp, shard, source


def floating_rocks(ctx):
    for x, y, w, h, angle, front, lip in ((42, 78, 46, 61, -0.30, SHALE, STONE),
                                         (97, 71, 86, 107, 0.27, SLATE, "#8d9386"),
                                         (147, 107, 27, 38, -0.33, SLATE, "#9e9c8a"),
                                         (56, 127, 18, 21, 0.63, SHALE, STONE),
                                         (116, 143, 13, 16, 0.13, SLATE, STONE)):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(angle)
        shard(ctx, 0, 0, w, h, front, INK, lip)
        if w > 50:
            line(ctx, ((-27, 1), (-14, -8), (1, -3), (4, 12), (13, 17)), BONE, 1.1, 0.52)
            for x1, y1 in ((-21, -9), (-19, 9), (-7, 19), (-6, -15), (4, 11), (14, 29)):
                line(ctx, ((x1, y1), (x1 + 4, y1 - 3)), LICHEN, 1.1, 0.5)
        ctx.restore()


def floating_clocks(ctx):
    cx, cy = 79, 82
    oval(ctx, 81, 24, 11, 13, LOAM)
    oval(ctx, 81, 24, 6, 8, "#949888")
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    oval(ctx, 81, 24, 4.6, 6.5, INK)
    ctx.restore()
    oval(ctx, cx + 3, cy + 6, 53, 53, INK)
    oval(ctx, cx, cy, 51, 51, ramp((30, 35, 113, 138), (0, BONE), (0.46, "#858879"), (1, PEAT)))
    oval(ctx, cx, cy, 44, 44, SHALE)
    oval(ctx, cx, cy, 41.5, 41.5, ramp((56, 43, 104, 118), (0, "#dad4b9"), (0.64, "#b3b8a3"), (1, "#828d82")))
    for i in range(60):
        angle = i * tau / 60
        dx, dy = cos(angle), sin(angle)
        inside = 33 if i % 5 == 0 else 37
        line(ctx, ((cx + dx * inside, cy + dy * inside), (cx + dx * 39, cy + dy * 39)),
             SHALE if i % 5 == 0 else SLATE, 1.65 if i % 5 == 0 else 0.7, 0.94)
    ctx.select_font_face("Georgia", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(9)
    for word, x, y in (("XII", cx, cy - 24), ("III", cx + 25, cy + 3), ("VI", cx, cy + 30), ("IX", cx - 25, cy + 3)):
        ext = ctx.text_extents(word)
        ctx.move_to(x - ext.width / 2 - ext.x_bearing, y)
        source(ctx, INK)
        ctx.show_text(word)
    line(ctx, ((84, 84), (70, 79), (66, 64)), INK, 3.2)
    line(ctx, ((74, 88), (91, 69), (97, 61)), INK, 2.1)
    oval(ctx, cx, cy, 2.9, 2.9, LOAM)
    line(ctx, ((112, 48), (103, 60), (105, 75), (92, 84), (93, 91), (86, 97)), SHALE, 1.65, 0.88)
    line(ctx, ((103, 60), (101, 54), (95, 50)), SLATE, 1.05)
    line(ctx, ((105, 75), (112, 82), (119, 79)), SHALE, 1.1, 0.8)
    bezier(ctx, (82, 17), ((100, 5, 115, 26, 133, 24),), SLATE, 2.4)
    for x, y in ((112, 20), (118, 23), (124, 24), (130, 24)):
        oval(ctx, x, y, 2.2, 1.7, BONE, 0.75)
    for item in ((127, 129, 11, 9), (140, 114, 7, 5), (105, 142, 8, 7)):
        shard(ctx, *item, front=STONE, side=SLATE, lip=BONE)


def hanging_lanterns(ctx):
    for i in range(8):
        y = 10 + i * 6.6
        ctx.save()
        ctx.translate(55 + sin(i * 0.34) * 6, y)
        ctx.rotate(0.32 if i % 2 else -0.38)
        ctx.arc(0, 0, 4.8, 0, tau)
        source(ctx, SHALE)
        ctx.set_line_width(2.6)
        ctx.stroke_preserve()
        source(ctx, STONE)
        ctx.set_line_width(1)
        ctx.stroke()
        ctx.restore()
    oval(ctx, 60, 65, 9, 10, INK)
    oval(ctx, 60, 64, 4.5, 5.8, STONE)
    polygon(ctx, ((56, 68), (66, 71), (89, 93), (21, 93), (44, 75)), STONE, INK, 2)
    polygon(ctx, ((57, 74), (62, 75), (72, 91), (42, 92)), SLATE)
    polygon(ctx, ((28, 95), (83, 95), (74, 147), (36, 147)),
            ramp((35, 97, 71, 149), (0, "#748884"), (0.5, "#40565e"), (1, INK)), INK, 2)
    polygon(ctx, ((32, 98), (51, 98), (49, 105), (37, 129)), "#a5b7a8")
    line(ctx, ((49, 101), (37, 127), (39, 137)), LICHEN, 1.1, 0.8)
    line(ctx, ((56, 96), (56, 148)), INK, 2.4)
    line(ctx, ((73, 97), (68, 144)), SHALE, 1.8)
    for area in (((17, 92), (95, 92), (90, 99), (21, 99)),
                 ((32, 143), (78, 143), (89, 152), (80, 159), (30, 159), (23, 152))):
        polygon(ctx, area, SLATE, INK, 1.7)
        line(ctx, area[:2], BONE, 1.2, 0.66)
    oval(ctx, 56, 164, 5, 6.5, LOAM)
    oval(ctx, 55, 162, 1.8, 2.2, BONE, 0.64)
    line(ctx, ((58, 111), (66, 119), (61, 125), (68, 135)), "#a2ada0", 1.1, 0.77)


def floating_books(ctx):
    ctx.save()
    ctx.translate(92, 73)
    ctx.rotate(-0.17)
    cover = ((-75, -20), (-53, -26), (-22, -16), (0, -6), (29, -19), (65, -20), (76, -11),
             (66, 33), (30, 38), (-5, 48), (-40, 33), (-70, 27))
    polygon(ctx, cover, LOAM, INK, 1.8)
    polygon(ctx, ((-70, -20), (-47, -29), (-11, -19), (3, -8), (22, -23), (61, -26), (72, -16),
                  (64, 26), (30, 31), (-4, 41), (-40, 26), (-65, 22)), "#a7a894", INK, 1)
    paper = ramp((-57, -24, 61, 40), (0, "#d3cdb2"), (0.52, BONE), (0.56, "#b4b9a8"), (1, "#dddbc1"))
    bezier(ctx, (-63, -23), ((-39, -38, -14, -20, 2, -10), (17, -26, 42, -32, 67, -23),
                            (65, -11, 65, 5, 60, 24), (34, 17, 14, 28, -4, 38),
                            (-22, 24, -41, 17, -63, 19), (-64, 6, -64, -8, -63, -23)), paper)
    bezier(ctx, (2, -9), ((1, 6, -2, 22, -4, 38),), PEAT, 1.7, 0.87)
    for i in range(4):
        y = -14 + i * 7
        bezier(ctx, (-54, y), ((-41, y - 3, -26, y + 2, -12, y + 7),), SLATE, 0.92, 0.67)
        bezier(ctx, (14, y + 6), ((29, y - 2, 44, y - 4, 58 - (i % 2) * 12, y - 1),), SLATE, 0.92, 0.67)
    bezier(ctx, (-2, 33), ((2, 37, 6, 41, 4, 51),), MOSS, 3)
    ctx.restore()
    for x, y, angle, factor in ((41, 27, -0.39, 0.82), (111, 17, 0.17, 1), (152, 38, 0.48, 0.64)):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(angle)
        ctx.scale(factor, factor)
        bezier(ctx, (-14, -8), ((-2, -3, 3, -12, 16, -4), (9, 1, 11, 6, 10, 10),
                                (-1, 6, -9, 13, -17, 5), (-13, 0, -17, -4, -14, -8)), "#c1c7b3")
        line(ctx, ((-10, -3), (-1, 0), (7, -3)), STONE, 1.1, 0.7)
        ctx.restore()


def broken_statues(ctx):
    polygon(ctx, ((23, 167), (112, 167), (134, 176), (122, 189), (31, 190), (14, 182)), SHALE, INK, 1.4)
    polygon(ctx, ((23, 167), (112, 167), (134, 176), (37, 178), (14, 182)), STONE, INK, 1.3)
    body = ((43, 167), (48, 134), (36, 114), (28, 103), (36, 78), (53, 69), (56, 50),
            (66, 46), (74, 56), (83, 50), (93, 64), (108, 73), (120, 96), (113, 105),
            (103, 104), (99, 122), (102, 147), (92, 169))
    polygon(ctx, body, ramp((40, 54, 118, 164), (0, STONE), (0.42, "#939b8d"), (1, SHALE)), INK, 1.7)
    polygon(ctx, ((55, 69), (56, 50), (66, 46), (74, 56), (83, 50), (93, 64), (74, 67), (69, 77)), BONE, INK, 1.1)
    for start, segments, width in (
        ((42, 82), ((56, 95, 69, 114, 101, 122),), 4.3),
        ((38, 96), ((51, 113, 74, 127, 98, 136),), 3.2),
        ((51, 126), ((60, 136, 60, 149, 52, 165),), 2.6),
        ((86, 69), ((87, 80, 96, 88, 109, 97),), 2.8),
    ):
        bezier(ctx, start, segments, SHALE, width, 0.86)
    line(ctx, ((81, 93), (80, 108), (73, 117), (76, 134), (68, 158)), INK, 1.25, 0.92)
    ctx.save()
    ctx.translate(132, 141)
    ctx.rotate(0.39)
    bezier(ctx, (-17, -11), ((-5, -26, 16, -21, 17, -9), (22, -1, 17, 11, 12, 15),
                             (9, 17, -6, 17, -13, 12), (-17, 6, -22, -4, -17, -11)), STONE)
    polygon(ctx, ((-9, -13), (2, -16), (17, -9), (17, -4), (6, 3), (6, 8), (-12, 10), (-14, 1)), BONE)
    line(ctx, ((-8, -5), (-3, -7), (2, -5)), SLATE, 1.25)
    line(ctx, ((-2, -3), (-1, 2), (2, 3), (7, 2)), SHALE, 1.25)
    line(ctx, ((-4, 7), (4, 7)), SLATE, 1)
    ctx.restore()
    for item in ((131, 191, 15, 8), (151, 178, 17, 10), (13, 162, 10, 8), (110, 158, 10, 8)):
        shard(ctx, *item)


SPRITES = {
    "floating_rocks": (172, 160, floating_rocks),
    "floating_clocks": (164, 159, floating_clocks),
    "hanging_lanterns": (112, 183, hanging_lanterns),
    "floating_books": (184, 133, floating_books),
    "broken_statues": (170, 199, broken_statues),
}
