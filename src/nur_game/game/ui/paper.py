"""Shared interface drawing primitives for the island atlas."""

from .chrome import ChromeMixin
from .icons import IconMixin
from .ink import InkMixin


class PaperMixin(InkMixin, ChromeMixin, IconMixin):
    """Common typography, line icons and cut-corner surfaces."""
