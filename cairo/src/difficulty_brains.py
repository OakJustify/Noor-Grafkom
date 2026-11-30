"""Render matched coronal brain schematics for Noor's difficulty cards."""

import argparse
from pathlib import Path

import cairo

from floating_islands.ink import bezier, ramp, source


OUTPUT = Path(__file__).resolve().parents[1] / 'assets' / 'difficulty'
SIZE = (192, 112)

# Art parameters only: silhouette scale, sulcus width and ventricle scale.
STAGES = (
    ('normal_brain', 1.0, 2.0, 1.0),
    ('moderate_alzheimer_brain', 0.91, 4.0, 1.45),
    ('severe_alzheimer_brain', 0.81, 6.6, 1.90),
)

OUTLINE = (
    (86, 8, 74, 7, 63, 10), (51, 11, 38, 16, 30, 24),
    (21, 30, 17, 37, 16, 47), (11, 55, 16, 64, 19, 70),
    (22, 78, 27, 85, 36, 88), (47, 96, 59, 96, 68, 96),
    (78, 97, 86, 98, 91, 91), (94, 87, 94, 79, 92, 74),
    (89, 70, 90, 63, 94, 57), (91, 51, 90, 45, 94, 39),
    (91, 31, 94, 23, 94, 16),
)

SULCI = (
    ((48, 11), ((46, 21, 54, 23, 55, 34),)),
    ((72, 7), ((77, 16, 70, 24, 74, 30),)),
    ((24, 24), ((29, 33, 36, 27, 44, 39),)),
    ((12, 46), ((20, 42, 26, 50, 37, 49), (42, 48, 45, 52, 47, 56))),
    ((16, 65), ((25, 65, 31, 72, 40, 66),)),
    ((28, 86), ((40, 80, 44, 81, 54, 73),)),
    ((58, 100), ((62, 89, 68, 85, 67, 78),)),
    ((94, 89), ((86, 88, 82, 83, 77, 82),)),
)


def hemisphere(ctx, sulcus_width, ventricle_scale):
    ctx.save()
    ctx.move_to(94, 16)
    for curve in OUTLINE:
        ctx.curve_to(*curve)
    ctx.close_path()
    source(ctx, ramp((23, 16, 89, 92), (0, '#e2d9c1'), (0.55, '#c7b59b'), (1, '#a78c77')))
    ctx.fill_preserve()
    ctx.clip()

    bezier(ctx, (84, 28), ((68, 28, 47, 33, 39, 47), (32, 57, 41, 73, 56, 79),
                          (69, 87, 85, 85, 88, 75), (86, 64, 89, 59, 91, 54),
                          (85, 46, 92, 35, 84, 28)), '#ecdcc5')
    bezier(ctx, (42, 60), ((54, 52, 61, 57, 67, 67), (69, 72, 76, 74, 83, 73)), '#c4af97', 1.5)

    ctx.set_operator(cairo.OPERATOR_CLEAR)
    for start, curves in SULCI:
        bezier(ctx, start, curves, '#000000', sulcus_width)
    ctx.set_operator(cairo.OPERATOR_OVER)

    ctx.translate(81, 50)
    ctx.scale(ventricle_scale, ventricle_scale)
    bezier(ctx, (7, -4), ((2, -7, -5, -7, -8, -3), (-10, 0, -7, 4, -4, 4),
                         (-2, 0, 3, 0, 7, 2)), '#394c58')
    ctx.restore()


def render(output):
    output.mkdir(parents=True, exist_ok=True)
    for name, scale, sulcus_width, ventricle_scale in STAGES:
        image = cairo.ImageSurface(cairo.FORMAT_ARGB32, *SIZE)
        ctx = cairo.Context(image)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.translate(96, 56)
        ctx.scale(scale, scale)
        ctx.translate(-96, -56)
        hemisphere(ctx, sulcus_width, ventricle_scale)
        ctx.translate(192, 0)
        ctx.scale(-1, 1)
        hemisphere(ctx, sulcus_width, ventricle_scale)
        image.write_to_png(str(output / f'{name}.png'))
        print(output / f'{name}.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=OUTPUT)
    render(parser.parse_args().output_dir)
