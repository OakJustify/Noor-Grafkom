"""procedural_generation package - Procedural generation modules for NOOR.

Submodules live in hyphenated directories, so import them explicitly, e.g.
``from src.procedural_generation.prc_creature import generate_creature``.
Importing them eagerly here breaks pytest's default import mode.
"""

__all__ = ["prc_audio", "prc_creature"]
