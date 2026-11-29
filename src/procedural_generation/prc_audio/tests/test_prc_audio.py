"""Tests for prc-audio: synthesis, foley, DSP, beds and the engine API."""

import wave
from dataclasses import dataclass

import numpy as np
import pytest

from src.procedural_generation.prc_audio import (
    AudioEngine,
    AudioProfile,
    BiomeType,
    ambience,
    dsp,
    foley,
    music,
    synth,
)
from src.procedural_generation.prc_audio.config import (
    AMBIENCE_SECONDS,
    MUSIC_SECONDS,
    PEAK,
    SAMPLE_RATE,
    normalize_sanity,
    sanity_from_stage,
    stage_for,
)
from src.procedural_generation.prc_audio.profiles import (
    load_profiles,
    profile_from_vocal,
)


# --- helpers ----------------------------------------------------------------


def seam_and_steps(stereo):
    """Loop seam size versus the loudest internal sample steps.

    Noise-driven beds are continuous but still contain steep steps, so the
    seam is compared with the 99.9th percentile rather than the median: a real
    discontinuity (a click) lands far above every internal step.
    """
    mono = np.asarray(stereo).mean(axis=1)
    steps = np.abs(np.diff(mono))
    return abs(float(mono[-1] - mono[0])), float(np.percentile(steps, 99.9))


def centroid(x):
    mono = np.asarray(x, dtype=float)
    if mono.ndim == 2:
        mono = mono.mean(axis=1)
    spec = np.abs(np.fft.rfft(mono))
    freqs = np.fft.rfftfreq(len(mono), 1.0 / SAMPLE_RATE)
    return float((spec * freqs).sum() / max(spec.sum(), 1e-12))


# --- profiles and synthesis -------------------------------------------------


def test_profiles_load_with_the_blueprint_fields():
    profiles = load_profiles()
    assert "predator" in profiles
    profile = profiles["predator"]
    assert isinstance(profile, AudioProfile)
    assert profile.base_freq == pytest.approx(120.0)
    assert 0.0 <= profile.harmonic_ratio <= 1.0
    assert profile.attack_ms > 0 and profile.decay_ms > 0


def test_profile_from_vocal_is_duck_typed():
    @dataclass
    class FakeVocal:
        fundamental_freq: float
        formant_ratios: list
        breathiness: float
        roughness: float
        call_types: dict

    vocal = FakeVocal(140.0, [2.0, 3.5, 5.0], 0.3, 0.4, {"idle": {"harmonicity": 0.7, "duration": (1.0, 2.0)}})
    profile = profile_from_vocal(vocal, "idle")
    assert profile.base_freq == pytest.approx(140.0)
    assert 0.0 < profile.harmonic_ratio < 1.0
    assert profile.filter_cutoff == pytest.approx(min(15000.0, 140.0 * 5.0 * 2.0))


def test_vocalization_is_deterministic_and_profile_dependent():
    low = AudioProfile(90.0, 0.8, 2000.0, 40.0, 800.0)
    high = AudioProfile(700.0, 0.8, 6000.0, 20.0, 300.0)
    state = {"pattern": "trill", "duration": 0.8, "pitch_range": (-2, 2)}

    first = synth.render_vocalization(low, state, seed=42)
    second = synth.render_vocalization(low, state, seed=42)
    other = synth.render_vocalization(high, state, seed=42)

    assert first.shape == second.shape
    assert np.array_equal(first, second)
    assert not np.array_equal(first, other)
    assert centroid(other) > centroid(first) * 2.0
    assert float(np.max(np.abs(first))) <= PEAK + 1e-6


def test_vocalization_starts_and_ends_without_a_click():
    profile = AudioProfile(200.0, 0.7, 3000.0, 30.0, 600.0)
    for pattern in ("drone", "chirp", "scream"):
        buffer = synth.render_vocalization(profile, {"pattern": pattern, "duration": 0.6}, seed=7)
        assert abs(float(buffer[0])) < 0.02
        assert abs(float(buffer[-1])) < 0.02
        assert np.all(np.isfinite(buffer))


def test_engine_maps_behavior_states_to_patterns():
    engine = AudioEngine()
    angry = engine.trigger_event("CREATURE_CALL", {"profile": "predator", "state": "attack"})
    idle = engine.trigger_event("CREATURE_CALL", {"profile": "predator", "state": "idle"})
    assert angry.shape[0] > 0 and idle.shape[0] > 0
    assert not np.array_equal(angry, idle)


def test_creature_module_delegates_to_the_engine():
    from src.procedural_generation.prc_creature.audio_synthesizer import CreatureAudioGenerator
    from src.procedural_generation.prc_creature.morphology_generator import VocalParams

    vocal = VocalParams(
        fundamental_freq=180.0,
        formant_ratios=[2.0, 3.2, 4.6],
        breathiness=0.25,
        roughness=0.4,
        call_types={"alert": {"pattern": "chirp", "duration": (0.4, 0.8), "pitch_range": (-1, 3), "harmonicity": 0.7}},
    )
    generator = CreatureAudioGenerator(seed=42)
    call = generator.synthesize_call("alert", vocal)
    again = generator.synthesize_call("alert", vocal)
    assert call.ndim == 1 and call.dtype == np.float32
    assert float(np.max(np.abs(call))) <= PEAK + 1e-6
    assert np.array_equal(call, again)


# --- foley ------------------------------------------------------------------


def test_footsteps_are_deterministic_and_vary_by_variant():
    first = foley.render_footstep("stone", variant=1)
    same = foley.render_footstep("stone", variant=1)
    other = foley.render_footstep("stone", variant=2)
    assert first.shape[1] == 2
    assert np.array_equal(first, same)
    assert not np.array_equal(first, other)
    assert abs(float(np.asarray(first)[0].mean())) < 0.05
    assert abs(float(np.asarray(first)[-1].mean())) < 0.05


def test_materials_sound_different():
    stone = centroid(foley.render_footstep("stone", variant=0))
    void = centroid(foley.render_footstep("void", variant=0))
    assert stone > void * 2.0


def test_footstep_library_bakes_real_wav_files(tmp_path):
    paths = foley.bake_library(tmp_path, variants=2)
    expected = 2 * len(foley.load_materials())
    assert len(paths) == expected
    with wave.open(str(paths[0]), "rb") as handle:
        assert handle.getnchannels() == 1
        assert handle.getsampwidth() == 2
        assert handle.getframerate() == SAMPLE_RATE
        assert handle.getnframes() > 0


def test_unknown_material_is_rejected():
    with pytest.raises(KeyError):
        foley.render_footstep("glass")


# --- DSP --------------------------------------------------------------------


def test_lowpass_removes_high_frequencies():
    t = np.arange(SAMPLE_RATE // 2) / SAMPLE_RATE
    tone = np.sin(2 * np.pi * 8000.0 * t).astype(np.float32)
    filtered = dsp.lowpass(tone, 800.0)
    assert np.sqrt(np.mean(filtered**2)) < 0.05 * np.sqrt(np.mean(tone**2))


def test_apply_chain_stays_bounded_and_deterministic():
    engine = AudioEngine()
    step = foley.render_footstep("water", variant=0)
    preset = engine.update_environment(20, "void")["dsp"]
    once = dsp.apply_chain(step, preset, periodic=False, seed=42)
    twice = dsp.apply_chain(step, preset, periodic=False, seed=42)
    assert np.array_equal(once, twice)
    assert np.all(np.isfinite(once))
    assert float(np.max(np.abs(once))) <= 2.0


def test_periodic_reverb_keeps_a_loop_periodic():
    stems = ambience.stems(BiomeType.CAVE)
    wet = dsp.reverb(stems["core"], 0.9, 0.4, periodic=True)
    seam, p99 = seam_and_steps(wet)
    assert seam <= p99


def test_scene_loops_stay_seamless_when_sanity_degrades():
    # Regression: pitch modulation used to shift the loop tail away from the
    # head, clicking once per repeat at low sanity.
    engine = AudioEngine()
    engine.update_environment(15, "void", depth=0.8)
    for name, bed in engine.scene().items():
        seam, steps = seam_and_steps(bed)
        assert seam <= steps, f"{name} clicks at the loop seam"


def test_sanity_dsp_degrades_as_sanity_falls():
    clear = dsp.sanity_dsp(100.0)
    gone = dsp.sanity_dsp(10.0)
    assert gone["cutoff"] < clear["cutoff"]
    assert gone["drive"] > clear["drive"]
    assert gone["bits"] <= clear["bits"]
    assert gone["detune_cents"] > 0


# --- beds -------------------------------------------------------------------


@pytest.mark.parametrize("biome", list(BiomeType))
def test_ambience_layers_are_seamless_loops(biome):
    stems = ambience.stems(biome)
    assert set(stems) == set(ambience.LAYERS)
    for layer in stems.values():
        assert layer.shape == (int(AMBIENCE_SECONDS * SAMPLE_RATE), 2)
        seam, p99 = seam_and_steps(layer)
        assert seam <= p99
        assert float(np.max(np.abs(layer))) <= 0.71


def test_ambience_sanity_layer_tracks_sanity():
    clear = ambience.mix_weights(100.0)
    gone = ambience.mix_weights(10.0)
    assert clear["sanity"] == pytest.approx(0.0, abs=1e-6)
    assert gone["sanity"] > 0.3
    assert clear["core"] == gone["core"] == pytest.approx(0.58)


def test_music_layers_follow_sanity_and_aggression():
    calm = music.mix_weights(100.0, 0.1)
    tense = music.mix_weights(100.0, 0.95)
    insane = music.mix_weights(20.0, 0.1)
    assert calm["void"] == pytest.approx(0.0)
    assert insane["void"] > 0.2
    assert calm["tension"] == pytest.approx(0.0)
    assert tense["tension"] > 0.25
    layers = music.layers(BiomeType.VOID)
    assert layers["melodic"].shape == (int(MUSIC_SECONDS * SAMPLE_RATE), 2)
    seam, p99 = seam_and_steps(layers["melodic"])
    assert seam <= p99


# --- engine -----------------------------------------------------------------


def test_environment_normalisation_accepts_every_form():
    assert normalize_sanity(40) == pytest.approx(40.0)
    assert normalize_sanity(40.0) == pytest.approx(40.0)
    assert normalize_sanity(0.4) == pytest.approx(40.0)
    assert normalize_sanity(2) == pytest.approx(sanity_from_stage(2))
    assert stage_for(100) == 1 and stage_for(80) == 2
    assert stage_for(50) == 3 and stage_for(10) == 4

    engine = AudioEngine()
    assert engine.update_environment(stage=3)["sanity"] == pytest.approx(sanity_from_stage(3))
    assert engine.update_environment(intensity=0.25)["sanity"] == pytest.approx(25.0)
    assert engine.update_environment(sanity=42, biome="cave")["stage"] == 3
    with pytest.raises(ValueError):
        engine.update_environment(biome="desert")


def test_engine_events_and_scene():
    engine = AudioEngine(seed=42)
    engine.update_environment(sanity=30, biome="forest", depth=0.6, aggression=0.9)

    step = engine.trigger_event("FOOTSTEP", {"material": "soil", "variant": 3})
    assert step.shape[1] == 2
    impact = engine.trigger_event("IMPACT", {"strength": 0.9, "material": "stone"})
    assert np.all(np.isfinite(impact))
    assert np.array_equal(step, engine.trigger_event("FOOTSTEP", {"material": "soil", "variant": 3}))
    with pytest.raises(KeyError):
        engine.trigger_event("EXPLOSION")

    scene = engine.scene()
    assert set(scene) == {"ambience", "music"}
    assert scene["ambience"].shape == (int(AMBIENCE_SECONDS * SAMPLE_RATE), 2)
    assert scene["music"].shape == (int(MUSIC_SECONDS * SAMPLE_RATE), 2)
    assert np.all(np.isfinite(scene["ambience"]))

    # A state change re-renders the scene exactly once.
    cached = engine.scene()
    assert cached is scene
    engine.update_environment(sanity=10)
    assert engine.scene() is not scene


def test_synthesize_vocalization_accepts_name_dict_and_profile():
    engine = AudioEngine()
    from_name = engine.synthesize_vocalization("predator", {"pattern": "drone"})
    from_dict = engine.synthesize_vocalization(
        {
            "base_freq": 120.0,
            "harmonic_ratio": 0.78,
            "filter_cutoff": 2400.0,
            "attack_ms": 40.0,
            "decay_ms": 900.0,
        },
        {"pattern": "drone"},
    )
    assert np.array_equal(from_name, from_dict)
    assert from_name.ndim == 1


def test_behavior_engine_queues_a_vocalization_on_state_change():
    from src.procedural_generation.prc_creature import behavior_engine as be
    from src.procedural_generation.prc_creature.archetype_definition import (
        ActivityCycle,
        ArchetypeType,
        SanityModifiers,
        SocialStructure,
    )

    machine = be.BehaviorStateMachine(
        creature_id="test",
        archetype=ArchetypeType.PREDATOR,
        base_drives=[],
        state_priorities=["idle", "chase"],
        sanity_mods=SanityModifiers({}),
        social=SocialStructure.SOLITARY,
        activity_cycle=ActivityCycle.NOCTURNAL,
        seed=42,
    )
    assert machine.take_vocalization() is None
    ctx = be.EnvironmentalContext(
        dt=1.6,
        time_of_day=0.0,
        player_pos=(0.0, 0.0),
        player_distance=100.0,
        player_sanity=100.0,
        player_moving=True,
        player_crouching=False,
        nearby_creatures=[],
        nearby_fragments=[],
        territory_center=(0.0, 0.0),
        current_sanity_stage=1,
        world_sanity=100.0,
    )
    state = machine.update(ctx)
    assert state == be.CreatureState.CHASE
    assert machine.take_vocalization() == "aggressive"
    assert machine.take_vocalization() is None
