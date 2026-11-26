"""Generate the four static ending illustrations for NÜR (deterministic, pycairo). FR-08"""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from . import config
from .story import CUTSCENES
from .art.cairo_renderer import generate_all


def generate() -> list[str]:
    return generate_all(config.CUTSCENE_DIR)


if __name__ == "__main__":
    from .audio import ensure_generated

    ensure_generated()
    for item in generate():
        print(item)