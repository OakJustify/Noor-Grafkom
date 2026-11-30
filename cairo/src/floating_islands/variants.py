"""Companion pieces for the island gallery, with contact points in PNG pixels."""

from math import pi

from ink import BONE, INK, LEAF, LICHEN, LOAM, MOSS, PEAT, SHALE, SLATE, STONE
from ink import bezier, line, oval, polygon, ramp, rect, shard
from terrain import rim, strata
from vegetation import leaf


LANDINGS = {
    "mossy_terrace": ((14, 370, 26),),
    "split_slate_island": ((14, 286, 20),),
}

PIVOTS = {
    "small_trees": (86, 169),        # Root
    "hanging_roots": (100, 11),
    "hanging_vines": (70, 12),       # Top of the central vine
    "windswept_pine": (66, 160),
    "birch_grove": (87, 151),
    "reed_flower_patch": (64, 89),
    "waystone_cairn": (75, 117),
    "closed_memory_album": (76, 89),
    "wind_chime": (52, 14),
}


def mossy_terrace(ctx):
    x0, x1, y = LANDINGS["mossy_terrace"][0]
    p = ((x0, y), (x1, y), (373, 42), (352, 61), (335, 62), (324, 81), (302, 88),
         (298, 114), (269, 124), (257, 145), (220, 151), (205, 167), (175, 150),
         (145, 153), (132, 137), (103, 132), (94, 113), (66, 113), (56, 93),
         (35, 90), (22, 70), (16, 55))
    polygon(ctx, p, ramp((48, 30, 270, 167), (0, "#737358"), (0.48, "#4d594d"), (1, INK)), INK, 1.4)
    strata(ctx, p, (
        ("#7b8260", ((12, 40), (48, 57), (105, 49), (187, 63), (235, 54), (298, 61), (373, 44)), 9),
        ("#596b55", ((14, 69), (79, 79), (151, 72), (198, 89), (276, 76), (370, 76)), 12),
        ("#747364", ((42, 100), (110, 110), (170, 101), (231, 114), (286, 102), (325, 91)), 6),
        ("#4d5554", ((92, 131), (171, 129), (202, 137), (267, 124), (292, 113)), 9),
    ), 60)
    for start, bends in (((92, 38), ((76, 63, 112, 64, 105, 91),)),
                         ((188, 38), ((179, 60, 198, 67, 184, 112),)),
                         ((282, 39), ((305, 56, 276, 75, 286, 97),))):
        bezier(ctx, start, bends, PEAT, 2.2, 0.85)
    rim(ctx, x0, x1, y)
    for x, y, scale in ((61, 79, 1), (113, 108, 0.9), (220, 72, 1.12), (310, 61, 0.9)):
        for i in range(4):
            oval(ctx, x + 6 * i, y - i * 2.7, (3.6 - 0.4 * i) * scale, 1.4, LEAF, 0.77)


def split_slate_island(ctx):
    x0, x1, y = LANDINGS["split_slate_island"][0]
    p = ((x0, y), (x1, y), (290, 42), (269, 48), (272, 69), (243, 77), (226, 106),
         (199, 115), (183, 148), (163, 126), (149, 111), (135, 135), (106, 118), (96, 95),
         (69, 102), (55, 80), (29, 69), (20, 57), (12, 41))
    polygon(ctx, p, ramp((91, 20, 194, 149), (0, STONE), (0.55, SLATE), (1, INK)), INK, 1.5)
    polygon(ctx, ((169, 29), (209, 29), (196, 64), (202, 84), (182, 108), (183, 148),
                  (163, 126), (149, 111), (151, 88), (138, 70)), "#526269")
    strata(ctx, p, (
        ("#9a9f8d", ((13, 34), (71, 44), (103, 39), (152, 51), (200, 42), (260, 40), (291, 34)), 5),
        ("#3c4b53", ((20, 64), (68, 58), (112, 71), (157, 67), (201, 84), (257, 59), (278, 55)), 6),
        ("#6d7d7d", ((54, 90), (94, 86), (134, 97), (193, 100), (240, 86)), 5),
    ), 808)
    line(ctx, ((149, 27), (133, 49), (148, 63), (138, 80), (153, 95), (149, 111)), INK, 3.1)
    line(ctx, ((238, 31), (224, 50), (229, 64), (211, 84)), INK, 2)
    rim(ctx, x0, x1, y, STONE)
    shard(ctx, 198, 142, 11, 11)
    shard(ctx, 132, 149, 10, 9)


def windswept_pine(ctx):
    bezier(ctx, (57, 164), ((65, 126, 64, 88, 72, 64), (80, 43, 97, 24, 108, 18),
                          (79, 57, 82, 112, 76, 165), (69, 167, 61, 167, 57, 164)),
           ramp((55, 146, 86, 150), (0, LOAM), (1, PEAT)))
    for x, y, w, h in ((104, 15, 29, 37), (93, 34, 47, 49), (88, 61, 62, 50), (78, 86, 66, 44)):
        polygon(ctx, ((x, y), (x + 3, y + h * 0.53), (min(137, x + w * 0.65), y + h),
                      (x + 4, y + h - 6), (x - w, y + h + 3), (x - w * 0.57, y + h * 0.65)),
                ramp((x, y, x - 14, y + h), (0, LEAF), (0.52, MOSS), (1, SHALE)), INK, 1.4)
        line(ctx, ((x - w * 0.64, y + h - 2), (x - 7, y + h * 0.65), (x + 4, y + h - 6)), LICHEN, 1, 0.64)
    bezier(ctx, (65, 157), ((69, 147, 68, 139, 70, 131),), BONE, 1.05, 0.6)
    line(ctx, ((53, 165), (65, 162), (82, 166)), LOAM, 3.5)


def birch_grove(ctx):
    for base, tip, width in (((55, 151), (37, 69), 7), ((87, 154), (85, 30), 11),
                             ((115, 151), (139, 58), 6)):
        x, y = base
        tx, ty = tip
        limbs = ((x - 5, y - 45, tx + 8, ty + 25, tx, ty),)
        bezier(ctx, base, limbs, PEAT, width + 2)
        bezier(ctx, base, limbs, BONE, width)
        for f in (0.14, 0.23, 0.49, 0.58, 0.77):
            qx, qy = x + (tx - x) * f, y + (ty - y) * f
            line(ctx, ((qx - width * 0.31, qy), (qx + width * 0.25, qy - 1)), SHALE, 1.5)
        line(ctx, ((x - 8, y + 1), (x, y - 2), (x + 9, y + 2)), LOAM, 2)
    for x, y, w, h in ((34, 56, 25, 15), (73, 41, 21, 16), (93, 30, 31, 18), (119, 50, 24, 15),
                       (143, 57, 21, 12), (81, 61, 30, 12), (125, 77, 19, 12), (45, 78, 18, 10)):
        oval(ctx, x + 1, y + 2, w, h, SHALE)
        oval(ctx, x, y, w, h, MOSS)
        leaf(ctx, x - w * 0.63, y - 1, w * 1.04, h * 0.36, -0.18, LEAF)


def reed_flower_patch(ctx):
    oval(ctx, 64, 89, 42, 5, MOSS)
    for x, y, end, tint in ((30, 36, 48, LEAF), (47, 18, 53, LICHEN), (62, 26, 64, LEAF),
                            (76, 11, 74, BONE), (91, 33, 86, LEAF), (102, 48, 91, LICHEN)):
        bezier(ctx, (end, 89), ((end - 6, 65, x + 5, y + 20, x, y),), MOSS, 3)
        leaf(ctx, end, 75, 20, 4, -2.35 if x < 64 else -0.67, LEAF if x % 2 else MOSS)
        for i in range(3):
            oval(ctx, x + 1.2 * i, y + 5 * i, 3.8 - 0.5 * i, 5.4, tint)
        oval(ctx, x, y - 2, 1.5, 2, BONE)
    leaf(ctx, 53, 88, 32, 5.4, -2.96, MOSS)
    leaf(ctx, 72, 89, 32, 5.4, -0.2, LEAF)


def waystone_cairn(ctx):
    polygon(ctx, ((27, 107), (53, 101), (111, 102), (131, 113), (123, 123), (29, 124), (18, 116)),
            STONE, INK, 1.4)
    polygon(ctx, ((52, 108), (48, 49), (62, 23), (80, 15), (104, 50), (99, 109), (70, 115)),
            ramp((49, 49, 107, 81), (0, STONE), (1, SHALE)), INK, 1.6)
    polygon(ctx, ((62, 23), (80, 15), (104, 50), (86, 46), (77, 32), (60, 40)), BONE)
    oval(ctx, 77, 71, 14, 20, SHALE)
    oval(ctx, 77, 70, 12, 17, STONE)
    oval(ctx, 77, 69, 8, 12, SHALE)
    line(ctx, ((77, 57), (77, 82)), LICHEN, 1.4, 0.77)
    line(ctx, ((66, 69), (88, 69)), LICHEN, 1, 0.75)
    line(ctx, ((56, 48), (62, 61), (56, 74), (66, 88), (63, 103)), INK, 1.5)
    for x, y in ((31, 112), (43, 116), (104, 116), (114, 110)):
        oval(ctx, x, y, 4, 1.3, LEAF)


def closed_memory_album(ctx):
    polygon(ctx, ((19, 42), (112, 26), (139, 47), (140, 69), (122, 79), (52, 98), (17, 81)), LOAM, INK, 1.7)
    polygon(ctx, ((19, 59), (49, 74), (135, 53), (136, 66), (123, 74), (50, 94), (19, 79)), BONE)
    for y in (74, 78, 82, 86):
        line(ctx, ((29, y - 9), (50, y + 2), (91, y - 9), (124, y - 17)), STONE, 1.1)
    polygon(ctx, ((19, 42), (112, 25), (140, 47), (116, 59), (48, 76), (16, 60)),
            ramp((21, 44, 135, 62), (0, "#7c806c"), (1, SHALE)), INK, 1.5)
    line(ctx, ((24, 45), (111, 30), (131, 46), (111, 55), (49, 70), (23, 57), (24, 45)), LICHEN, 1.0, 0.78)
    polygon(ctx, ((60, 49), (83, 44), (94, 50), (72, 56)), LICHEN, INK, 0.8)
    line(ctx, ((32, 52), (32, 63), (33, 84)), PEAT, 2.6)
    bezier(ctx, (76, 82), ((82, 84, 79, 88, 85, 94),), MOSS, 3.1)


def wind_chime(ctx):
    oval(ctx, 52, 14, 8, 8, SLATE)
    oval(ctx, 52, 13, 3.4, 3, BONE)
    for x, bottom, width in ((31, 111, 7), (52, 130, 10), (74, 104, 6)):
        line(ctx, ((52, 17), (x, 40), (x, 57)), LOAM, 2)
        rect(ctx, x - width / 2, 54, width, bottom - 54,
             ramp((x - width / 2, 0, x + width / 2, 0), (0, SHALE), (0.36, STONE), (1, INK)))
        oval(ctx, x, bottom, width / 2, 2.4, SHALE)
        line(ctx, ((x - width * 0.22, 62), (x - width * 0.22, bottom - 5)), LICHEN, 1.15, 0.68)
    polygon(ctx, ((23, 40), (52, 33), (82, 40), (74, 47), (28, 48)), LOAM, INK, 1.4)
    line(ctx, ((52, 47), (52, 135)), LOAM, 1.6)
    leaf(ctx, 52, 135, 14, 4, pi * 0.53, LICHEN, SLATE)


SPRITES = {
    "terrain": {"mossy_terrace": (384, 178, mossy_terrace),
                "split_slate_island": (300, 162, split_slate_island)},
    "vegetation": {"windswept_pine": (144, 174, windswept_pine),
                    "birch_grove": (176, 164, birch_grove),
                    "reed_flower_patch": (130, 100, reed_flower_patch)},
    "structures": {"waystone_cairn": (150, 135, waystone_cairn)},
    "environmental_objects": {"closed_memory_album": (156, 114, closed_memory_album),
                              "wind_chime": (104, 160, wind_chime)},
}
