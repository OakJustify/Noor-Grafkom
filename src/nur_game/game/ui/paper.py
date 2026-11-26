"""Public paper interface: palette re-exports and the combined drawing mixin.

The implementation is split by responsibility so each module stays small:
``ink`` (type), ``texture`` (grain, shadow, glow), ``chrome`` (cards, panels,
stitched borders) and ``icons`` (line icons and toggles).  Screens keep
importing :class:`PaperMixin` and the palette from here.
"""

from __future__ import annotations

from .chrome import ChromeMixin
from .icons import IconMixin
from .ink import InkMixin
from .texture import TextureMixin
from .theme import (
    CREAM,
    CREAM_SOFT,
    DASH,
    EDGE,
    EDGE_DARK,
    GAP,
    GOLD,
    GOLD_LIGHT,
    INK,
    INK_FAINT,
    INK_SOFT,
    NIGHT,
    PAPER,
    PAPER_DARK,
    PAPER_LIGHT,
)

__all__ = [
    "CREAM", "CREAM_SOFT", "DASH", "EDGE", "EDGE_DARK", "GAP", "GOLD",
    "GOLD_LIGHT", "INK", "INK_FAINT", "INK_SOFT", "NIGHT", "PAPER",
    "PAPER_DARK", "PAPER_LIGHT", "PaperMixin",
]


class PaperMixin(InkMixin, TextureMixin, ChromeMixin, IconMixin):
    """Combined paper toolkit used by every interface screen."""
