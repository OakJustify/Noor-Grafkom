import subprocess
import sys
from pathlib import Path

import cairo


ROOT = Path(__file__).resolve().parents[1]
NAMES = ('normal_brain.png', 'moderate_alzheimer_brain.png', 'severe_alzheimer_brain.png')


def test_brain_art_renders_three_distinct_transparent_schematics(tmp_path):
    for folder in ('a', 'b'):
        result = subprocess.run(
            [sys.executable, str(ROOT / 'src/difficulty_brains.py'), '--output-dir', str(tmp_path / folder)],
            cwd=tmp_path, capture_output=True, text=True, timeout=20,
        )
        assert result.returncode == 0, result.stderr
        assert {p.name for p in (tmp_path / folder).glob('*.png')} == set(NAMES)
    areas = []
    for name in NAMES:
        first = tmp_path / 'a' / name
        image = cairo.ImageSurface.create_from_png(str(first))
        assert (image.get_width(), image.get_height()) == (192, 112)
        assert image.get_format() == cairo.FORMAT_ARGB32
        index = 3 if sys.byteorder == 'little' else 0
        alpha = bytes(image.get_data())[index::4]
        assert all(alpha[i] == 0 for i in (0, 191, -192, -1))
        areas.append(sum(pixel >= 192 for pixel in alpha))
        assert first.read_bytes() == (tmp_path / 'b' / name).read_bytes()
    assert areas[0] > areas[1] > areas[2] > 2500
