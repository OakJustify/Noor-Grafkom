"""Bake the footstep sample library.

    python -m src.procedural_generation.prc_audio.bake
    python -m src.procedural_generation.prc_audio.bake --dir /tmp/steps --variants 3

The runtime never needs these files — ``render_footstep`` produces the same
buffer — but the blueprint asks for a categorised sample library, and shipping
the baked WAVs lets a sample-based mixer use them without numpy.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from . import foley


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=None, help="output directory")
    parser.add_argument("--variants", type=int, default=foley.FOOTSTEP_VARIANTS)
    args = parser.parse_args(argv)

    paths = foley.bake_library(args.dir, variants=args.variants)
    target = paths[0].parent if paths else args.dir
    print(f"baked {len(paths)} footstep samples into {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
