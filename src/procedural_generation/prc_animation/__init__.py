# ruff: noqa: N999
"""Procedural creature animation for NOOR (walk cycles, IK, head tracking)."""

from .creature_anim import CreatureAnimator, SecondaryMotion, make_spec
from .creature_draw import draw_creature

__all__ = ["CreatureAnimator", "SecondaryMotion", "make_spec", "draw_creature"]
