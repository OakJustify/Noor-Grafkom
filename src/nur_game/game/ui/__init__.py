"""Warm-paper interface for NÜR v4: layout, chrome and screen drawing."""

from . import layout
from .menu import MenuScreens
from .overlay import OverlayScreens
from .panels import PanelScreens
from .paper import PaperMixin

__all__ = ["MenuScreens", "OverlayScreens", "PanelScreens", "PaperMixin", "UIMixin", "layout"]


class UIMixin(MenuScreens, PanelScreens, OverlayScreens):
    """Combined UI surface used by :class:`~nur_game.game.presentation.PresentationMixin`."""
