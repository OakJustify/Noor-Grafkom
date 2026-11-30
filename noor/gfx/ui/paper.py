"""Shared UI primitives (ported from nur_game ui/paper)."""

from .chrome import ChromeMixin
from .icons import IconMixin
from .ink import InkMixin


class PaperMixin(InkMixin, ChromeMixin, IconMixin):
    """Common typography, line icons and cut-corner surfaces."""