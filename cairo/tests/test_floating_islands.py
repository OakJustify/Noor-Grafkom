import json
import subprocess
import sys
from pathlib import Path

import cairo


ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    "terrain": "floating_soil_islands broken_island_edges floating_stone_platforms jagged_rocks hanging_cliffs suspended_pebbles cracked_ground mossy_terrace split_slate_island",
    "vegetation": "floating_grass small_trees hanging_vines floating_flowers glowing_plants hanging_roots windswept_pine birch_grove reed_flower_patch",
    "structures": "floating_ruins broken_pillars ancient_arches floating_staircases broken_bridges suspended_platforms waystone_cairn",
    "environmental_objects": "floating_rocks floating_clocks hanging_lanterns floating_books broken_statues closed_memory_album wind_chime",
    "background": "distant_floating_islands abstract_mountains large_floating_rocks distant_ruins dreamlike_sky",
    "atmosphere": "floating_clouds atmospheric_fog floating_particles light_rays star_particles wind_trails",
}
LANDINGS = {
    "terrain/floating_soil_islands.png",
    "terrain/broken_island_edges.png",
    "terrain/floating_stone_platforms.png",
    "terrain/hanging_cliffs.png",
    "terrain/mossy_terrace.png",
    "terrain/split_slate_island.png",
    "structures/floating_staircases.png",
    "structures/broken_bridges.png",
    "structures/suspended_platforms.png",
}
PIVOTS = {
    "vegetation/small_trees.png", "vegetation/hanging_roots.png", "vegetation/hanging_vines.png",
    "vegetation/windswept_pine.png", "vegetation/birch_grove.png", "vegetation/reed_flower_patch.png",
    "structures/waystone_cairn.png", "environmental_objects/closed_memory_album.png",
    "environmental_objects/wind_chime.png",
}


def render(cwd, output):
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / "src/floating_islands/render.py"), "--output-dir", str(output)],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert result.returncode == 0, result.stderr


def decode(path):
    image = cairo.ImageSurface.create_from_png(str(path))
    width, height = image.get_width(), image.get_height()
    rgba = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(rgba)
    ctx.set_source_surface(image)
    ctx.paint()
    rgba.flush()
    pixels = bytes(rgba.get_data())
    assert rgba.get_stride() == width * 4
    channel = 3 if sys.byteorder == "little" else 0
    return (width, height), pixels, pixels[channel::4]


def test_floating_islands_pack(tmp_path):
    output = tmp_path / "first render"
    render(tmp_path, output)
    expected = {f"{group}/{name}.png" for group, names in GROUPS.items() for name in names.split()}
    previews = {"preview/catalog.png", "preview/memory_passage.png"}
    assert {p.relative_to(output).as_posix() for p in output.rglob("*.png")} == expected | previews
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert set(manifest) == expected
    assert {name for name, info in manifest.items() if "landing" in info} == LANDINGS
    assert {name for name, info in manifest.items() if "pivot" in info} == PIVOTS
    seen = set()
    for name, info in manifest.items():
        (w, h), pixels, alpha = decode(output / name)
        assert [w, h] == info["size"], name
        assert (w, h, pixels) not in seen, name
        seen.add((w, h, pixels))
        assert max(alpha) > 0, name
        opaque = name == "background/dreamlike_sky.png"
        assert (min(alpha) == 255) == opaque, name
        if not name.startswith(("background/", "atmosphere/")):
            assert max(alpha[:w] + alpha[-w:] + alpha[::w] + alpha[w - 1::w]) == 0, name
        if name.startswith("atmosphere/"):
            assert max(alpha) < 255, name
        if "pivot" in info:
            x, y = info["pivot"]
            assert 0 < x < w - 1 and 0 < y < h - 1 and alpha[y * w + x] >= 200, name
        for left, right, y in info.get("landing", []):
            assert 0 < left < right < w and 1 < y < h - 3, name
            assert min(alpha[(y + 2) * w + left + 2:(y + 2) * w + right - 2]) >= 200, (name, left, right, y)
            assert not any(alpha[(y - 2) * w + left + 3:(y - 2) * w + right - 3]), (name, left, right, y)

    assert decode(output / "preview/memory_passage.png")[0] == (960, 540)
    second = tmp_path / "second render"
    render(tmp_path, second)
    for name in expected | {"manifest.json"}:
        assert (second / name).read_bytes() == (output / name).read_bytes(), name
