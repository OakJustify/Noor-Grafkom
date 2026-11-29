"""``AudioEngine`` — the public entry point described in blueprint section 6.

The engine is a thin coordinator: it resolves state (sanity, biome, depth),
keeps the DSP preset and layer gains for that state, renders foley and vocals
on demand, and caches the mixed ambience/music so a state change re-renders
once instead of every frame.  It never touches pygame or the filesystem; the
caller decides how to play or bake the buffers.
"""

from __future__ import annotations

import numpy as np

from . import ambience, dsp, foley, music, synth
from .config import (
    PEAK,
    SAMPLE_RATE,
    SEED,
    BiomeType,
    intensity_for,
    normalize_sanity,
    sanity_from_stage,
    stage_for,
)
from .profiles import AudioProfile, load_profiles

KNOWN_EVENTS = ("FOOTSTEP", "IMPACT", "CREATURE_CALL")

# Behavior state -> vocal pattern, for callers that only have a state name.
STATE_PATTERNS = {
    "idle": "drone",
    "rest": "drone",
    "patrol": "drone",
    "feed": "pulse",
    "investigate": "chirp",
    "alert": "chirp",
    "stalk": "pulse",
    "chase": "trill",
    "flee": "scream",
    "hide": "drone",
    "attack": "scream",
    "strike": "scream",
    "threaten": "scream",
    "drain": "pulse",
    "death": "drone",
    "pain": "scream",
}


class AudioEngine:
    """Hybrid procedural audio engine (synthesis for events, layers for beds)."""

    def __init__(self, seed: int = SEED, sr: int = SAMPLE_RATE):
        self.seed = int(seed)
        self.sr = int(sr)
        self.biome = BiomeType.OPEN
        self.sanity = 100.0
        self.stage = 1
        self.depth = 0.0
        self.aggression = 0.0
        self.preset = dsp.preset_for(self.biome, self.sanity, self.depth)
        self.ambience_weights = ambience.mix_weights(self.sanity)
        self.music_weights = music.mix_weights(self.sanity, self.aggression)
        self._ambience = {}
        self._music = {}
        self._scene = None
        self._last_event = None

    # --- state ---------------------------------------------------------

    def update_environment(
        self,
        sanity=None,
        biome=None,
        depth: float | None = None,
        aggression: float | None = None,
        stage: int | None = None,
        intensity: float | None = None,
    ):
        """Update the global chain from the world state.

        ``sanity`` accepts 0..100, a stage (int 1..4) or 0..1 intensity; the
        explicit ``stage``/``intensity`` keywords win when both are given.
        Re-rendering only happens for the parts this call actually changes.
        """
        if stage is not None:
            self.sanity = sanity_from_stage(stage)
        elif intensity is not None:
            self.sanity = max(0.0, min(1.0, float(intensity))) * 100.0
        elif sanity is not None:
            self.sanity = normalize_sanity(sanity)
        if biome is not None:
            self.biome = BiomeType.parse(biome)
        if depth is not None:
            self.depth = max(0.0, min(1.0, float(depth)))
        if aggression is not None:
            self.aggression = max(0.0, min(1.0, float(aggression)))

        self.stage = stage_for(self.sanity)
        self.preset = dsp.preset_for(self.biome, self.sanity, self.depth)
        self.ambience_weights = ambience.mix_weights(self.sanity)
        self.music_weights = music.mix_weights(self.sanity, self.aggression)
        self._scene = None
        return {
            "sanity": self.sanity,
            "stage": self.stage,
            "biome": self.biome.value,
            "intensity": intensity_for(self.sanity),
            "dsp": dict(self.preset),
            "ambience": dict(self.ambience_weights),
            "music": dict(self.music_weights),
        }

    # --- events --------------------------------------------------------

    def trigger_event(self, event_name: str, params: dict | None = None):
        """Handle ``FOOTSTEP``, ``IMPACT`` or ``CREATURE_CALL``.

        Returns a stereo float32 buffer with the current DSP chain applied.
        Event parameters are explicit (``variant``, ``material``, ...); nothing
        is drawn at random, so the same call yields the same buffer.
        """
        params = dict(params or {})
        name = str(event_name).upper()
        if name not in KNOWN_EVENTS:
            raise KeyError(f"unknown audio event {event_name!r} (expected one of: {', '.join(KNOWN_EVENTS)})")

        if name == "FOOTSTEP":
            buffer = foley.render_footstep(
                material=params.get("material", "stone"),
                variant=int(params.get("variant", 0)),
                speed=params.get("speed", 0.6),
                mass=params.get("mass", 0.5),
                depth=params.get("depth", self.depth),
                sr=self.sr,
            )
        elif name == "IMPACT":
            buffer = foley.render_impact(
                strength=params.get("strength", 0.6),
                material=params.get("material", "stone"),
                variant=int(params.get("variant", 0)),
                depth=params.get("depth", self.depth),
                sr=self.sr,
            )
        else:
            profile = self._resolve_profile(params.get("profile"))
            buffer = synth.render_vocalization(
                profile,
                self._state_dict(params.get("state", params.get("behavior_state"))),
                seed=int(params.get("seed", self.seed)),
                sr=self.sr,
            )

        if params.get("processed", True):
            buffer = dsp.apply_chain(buffer, self.preset, periodic=False, seed=self.seed)
            buffer = dsp.normalize(buffer, PEAK)
        self._last_event = {"name": name, "params": params}
        return np.asarray(buffer, dtype=np.float32)

    def synthesize_vocalization(self, profile, behavior_state=None):
        """Blueprint 4.2: render a creature call from an ``AudioProfile``.

        ``profile`` may be an ``AudioProfile``, a dict of its fields, or the
        name of an entry in ``data/audio/creature_profiles.json``.  The result
        is deterministic for a given engine seed and state.
        """
        return synth.render_vocalization(
            self._resolve_profile(profile),
            self._state_dict(behavior_state),
            seed=self.seed,
            sr=self.sr,
        )

    # --- beds ----------------------------------------------------------

    def stems(self):
        """Raw ambience layers for the current biome (cached per biome)."""
        if self.biome not in self._ambience:
            self._ambience[self.biome] = ambience.stems(self.biome)
        return self._ambience[self.biome]

    def music_layers(self):
        if self.biome not in self._music:
            self._music[self.biome] = music.layers(self.biome)
        return self._music[self.biome]

    def scene(self):
        """Mixed, DSP-processed beds for the current state (cached)."""
        if self._scene is None:
            self._scene = {
                "ambience": self._mix(self.stems(), self.ambience_weights),
                "music": self._mix(self.music_layers(), self.music_weights),
            }
        return self._scene

    def _mix(self, layers: dict, weights: dict, peak: float = 0.8):
        if not layers:
            return np.zeros((0, 2), dtype=np.float32)
        length = max(len(layer) for layer in layers.values())
        mixed = np.zeros((length, 2), dtype=np.float64)
        for name, layer in layers.items():
            gain = float(weights.get(name, 0.0))
            if gain <= 0.0:
                continue
            arr = np.asarray(layer, dtype=np.float64)
            if arr.ndim == 1:
                arr = np.column_stack([arr, arr])
            mixed[: len(arr)] += arr * gain
        mixed = dsp.apply_chain(mixed, self.preset, periodic=True, seed=self.seed)
        return dsp.normalize(mixed, peak)

    def bake(self, directory=None, variants: int = foley.FOOTSTEP_VARIANTS):
        """Bake the footstep sample library; returns the written paths."""
        return foley.bake_library(directory, variants=variants, sr=self.sr)

    # --- helpers -------------------------------------------------------

    def _state_dict(self, state) -> dict:
        """Accept a mapping, a behavior state enum/string, or ``None``."""
        if state is None:
            data = {}
        elif isinstance(state, dict):
            data = dict(state)
        else:
            data = {"pattern": state_to_pattern(state)}
            for key in ("aggression", "duration", "pitch_range", "formants", "harmonic_ratio"):
                if hasattr(state, key):
                    data[key] = getattr(state, key)
        data.setdefault("sanity", self.sanity)
        return data

    def _resolve_profile(self, profile) -> AudioProfile:
        if isinstance(profile, AudioProfile):
            return profile
        if isinstance(profile, dict):
            return AudioProfile.from_dict(profile)
        table = load_profiles()
        name = str(profile or "predator")
        if name in table:
            return table[name]
        known = ", ".join(sorted(table)) or "no profiles loaded"
        raise KeyError(f"unknown creature profile {name!r} (available: {known})")

    @property
    def last_event(self):
        return self._last_event


def state_to_pattern(state) -> str:
    """Map a behavior state (enum/str/dict) to a vocal pattern."""
    if isinstance(state, dict):
        return str(state.get("pattern", "drone"))
    name = getattr(state, "value", state)
    return STATE_PATTERNS.get(str(name).lower(), "drone")
