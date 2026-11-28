"""Procedural audio generator for creature vocal calls.

The runtime path synthesises NumPy buffers in memory so the game never has to
ship or write creature audio.  Synthesis itself lives in ``prc-audio`` now:
this module only adapts a creature's ``VocalParams`` into an ``AudioProfile``
and behaviour state, so there is one vocal engine in the project instead of
two.  ``generate_audio_cache`` is kept for offline baking and the legacy tests
that expect WAV files on disk.
"""

from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

try:  # imported as ``src.procedural_generation.prc_creature``
    from src.procedural_generation.prc_audio import (
        profile_from_vocal,
        render_vocalization,
    )
except ImportError:  # imported after inserting ``src`` on sys.path
    from procedural_generation.prc_audio import (  # type: ignore[no-redef]
        profile_from_vocal,
        render_vocalization,
    )

from .morphology_generator import VocalParams

ROOT = Path(__file__).resolve().parents[3]
CACHE_DIR = ROOT / "assets" / "audio" / "cache" / "creatures"

CALL_TYPES = ("idle", "alert", "aggressive", "pain", "death")


@dataclass
class AudioCache:
    """Container for cached audio file paths of a creature."""

    idle: Path
    alert: Path
    aggressive: Path
    pain: Path
    death: Path


class CreatureAudioGenerator:
    """Synthesize deterministic creature vocal calls."""

    def __init__(self, seed: int = 42, sample_rate: int = 44100):
        self.seed = seed
        self.sample_rate = sample_rate

    def synthesize_call(
        self,
        call_type: str,
        vocal: VocalParams,
        seed: int | None = None,
    ) -> np.ndarray:
        """Return one mono float32 vocal call.  Never touches the filesystem."""
        call_config = vocal.call_types.get(call_type, vocal.call_types.get("idle"))
        base_seed = self.seed if seed is None else seed
        # Stable offset so different call types do not share the same RNG stream.
        call_seed = base_seed + sum(ord(ch) for ch in call_type)
        return self._synthesize_call(vocal, call_config, call_seed)

    def synthesize_vocalizations(
        self,
        vocal: VocalParams,
        seed: int | None = None,
    ) -> dict[str, np.ndarray]:
        """Synthesize every call type defined for a creature, in memory."""
        return {
            call_type: self.synthesize_call(call_type, vocal, seed)
            for call_type in vocal.call_types
        }

    def generate_audio_cache(
        self,
        creature_id: str,
        vocal: VocalParams,
        seed: int | None = None,
    ) -> AudioCache:
        """Pre-generate and cache all core vocal calls as WAV files."""
        actual_seed = seed if seed is not None else self.seed
        cache_paths = {}
        for call_type in CALL_TYPES:
            path = self.get_or_generate_audio(
                creature_id, call_type, vocal, seed=actual_seed
            )
            cache_paths[call_type] = path
        return AudioCache(**cache_paths)

    def get_or_generate_audio(
        self,
        creature_id: str,
        call_type: str,
        vocal: VocalParams,
        seed: int = 42,
    ) -> Path:
        """Return path to a cached WAV file, synthesizing it on first call."""
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"{creature_id}_{call_type}_{seed}.wav"
        file_path = CACHE_DIR / filename
        if file_path.exists():
            return file_path
        samples = self.synthesize_call(call_type, vocal, seed=seed)
        self._write_wav(file_path, samples)
        return file_path

    def _synthesize_call(
        self, vocal: VocalParams, call_config: dict, seed: int
    ) -> np.ndarray:
        """Delegate the actual synthesis to ``prc-audio``.

        The creature keeps owning its identity (``VocalParams``); the engine
        owns the source-filter model, so creature calls and every other vocal
        in the game share one deterministic implementation.
        """
        profile = profile_from_vocal(vocal)
        state = {
            "pattern": call_config.get("pattern", "drone"),
            "duration": call_config.get("duration", (1.0, 2.0)),
            "pitch_range": call_config.get("pitch_range", (-2, 2)),
            "harmonic_ratio": call_config.get(
                "harmonicity", profile.harmonic_ratio
            ),
            "formants": [
                vocal.fundamental_freq * ratio for ratio in vocal.formant_ratios
            ],
            "rhythm": call_config.get("rhythm"),
            "distortion": 0.35 * float(getattr(vocal, "roughness", 0.3)),
        }
        return render_vocalization(
            profile, state, seed=seed, sr=self.sample_rate
        ).astype(np.float32)

    def _write_wav(self, path: Path, samples: np.ndarray):
        """Save mono float32 samples to a 16-bit PCM WAV."""
        pcm_samples = (samples * 32767.0).astype(np.int16)
        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(pcm_samples.tobytes())
