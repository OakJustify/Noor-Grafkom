"""Render all floating-island art using Pycairo, without loading the game."""

import argparse
import json
from pathlib import Path

import cairo

import atmosphere
import background
import environmental_objects
import structures
import terrain
import variants
import vegetation
from preview import write_previews


DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "assets" / "floating_islands"
GROUPS = {module.__name__: module.SPRITES | variants.SPRITES.get(module.__name__, {}) for module in
          (terrain, vegetation, structures, environmental_objects, background, atmosphere)}
LANDINGS = {**terrain.LANDINGS, **structures.LANDINGS, **variants.LANDINGS}


def render(output):
    manifest = {}
    images = {}
    for group, sprites in GROUPS.items():
        folder = output / group
        folder.mkdir(parents=True, exist_ok=True)
        for name, (width, height, draw) in sprites.items():
            image = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
            ctx = cairo.Context(image)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            draw(ctx)
            dest = folder / f"{name}.png"
            image.write_to_png(str(dest))
            images[f"{group}/{name}"] = cairo.ImageSurface.create_from_png(str(dest))
            info = {"size": [width, height]}
            if name in LANDINGS:
                info["landing"] = LANDINGS[name]
            if name in variants.PIVOTS:
                info["pivot"] = list(variants.PIVOTS[name])
            manifest[f"{group}/{name}.png"] = info
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    write_previews(output / "preview", images, GROUPS)
    return len(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    options = parser.parse_args()
    count = render(options.output_dir)
    print(f"Rendered {count} assets and two previews in {options.output_dir.resolve()}")
