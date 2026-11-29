"""Biome palettes, sanity transforms, shader parameter generation."""

from __future__ import annotations

import colorsys
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .zone_definition import BiomeDef, BiomeType, Vec2


@dataclass(frozen=True)
class BiomePalette:
    biome_id: BiomeType
    base_hue: float
    hue_range: Tuple[float, float]
    saturation_range: Tuple[float, float]
    value_range: Tuple[float, float]
    accent_hue: float
    colors: Dict[str, Tuple[float, float, float]]  # HSV

    def to_rgb_dict(self) -> Dict[str, Tuple[int, int, int]]:
        return {k: hsv_to_rgb_int(*v) for k, v in self.colors.items()}


@dataclass(frozen=True)
class SanityPalette:
    stage: int
    intensity: float
    palette: BiomePalette
    shader_uniforms: Dict[str, float]


def hsv_to_rgb(h: float, s: float, v: float) -> Tuple[float, float, float]:
    return colorsys.hsv_to_rgb(h / 360.0, s, v)


def hsv_to_rgb_int(h: float, s: float, v: float) -> Tuple[int, int, int]:
    r, g, b = hsv_to_rgb(h, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def rgb_to_hsv(r: int, g: int, b: int) -> Tuple[float, float, float]:
    return colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)


def generate_biome_palette(biome: BiomeDef, seed: int) -> BiomePalette:
    rng = np.random.RandomState(seed ^ hash(biome.id.value) & 0xFFFFFFFF)

    base_hue = rng.uniform(*biome.palette_hue_range)
    hue_min, hue_max = biome.palette_hue_range
    sat_min, sat_max = biome.palette_saturation
    val_min, val_max = biome.palette_value

    colors = {
        "sky": (base_hue, rng.uniform(sat_min * 0.5, sat_max * 0.5), rng.uniform(val_max * 0.8, val_max)),
        "horizon": (base_hue, rng.uniform(sat_min * 0.8, sat_max * 0.8), rng.uniform(val_min * 1.2, val_max * 0.7)),
        "midground": (base_hue + rng.uniform(-10, 10), rng.uniform(sat_min, sat_max), rng.uniform(val_min, val_max * 0.8)),
        "foreground": (base_hue + rng.uniform(-5, 5), rng.uniform(sat_min * 1.2, sat_max), rng.uniform(val_min * 0.8, val_max * 0.6)),
        "accent": (biome.accent_hue, rng.uniform(0.6, 0.9), rng.uniform(0.7, 0.9)),
        "ground": (base_hue + rng.uniform(-15, 15), rng.uniform(sat_min * 0.8, sat_max * 0.8), rng.uniform(val_min * 0.5, val_max * 0.5)),
        "water": (base_hue + 60, rng.uniform(sat_min * 0.8, sat_max * 0.8), rng.uniform(val_min * 0.6, val_max * 0.6)),
        "particle": (biome.accent_hue, rng.uniform(0.7, 1.0), rng.uniform(0.8, 1.0)),
    }

    return BiomePalette(
        biome_id=biome.id,
        base_hue=base_hue,
        hue_range=(hue_min, hue_max),
        saturation_range=(sat_min, sat_max),
        value_range=(val_min, val_max),
        accent_hue=biome.accent_hue,
        colors=colors,
    )


def apply_sanity_transform(palette: BiomePalette, sanity_stage: int, seed: int) -> BiomePalette:
    if sanity_stage == 1:
        return palette

    rng = np.random.RandomState(seed ^ hash(palette.biome_id.value) & 0xFFFFFFFF)
    colors = dict(palette.colors)

    if sanity_stage == 2:  # Fractured
        # desaturate -30%, hue rotate toward purple/red (+15°)
        for k, (h, s, v) in colors.items():
            if k in ("accent", "particle"):
                continue
            h = (h + 15) % 360
            s = s * 0.7
            colors[k] = (h, s, v)

    elif sanity_stage == 3:  # Labyrinth
        # desaturate -60%, hue rotate +45°, add noise
        for k, (h, s, v) in colors.items():
            if k in ("accent", "particle"):
                continue
            h = (h + 45) % 360
            s = s * 0.4
            v = v * 0.8
            colors[k] = (h, s, v)

    elif sanity_stage >= 4:  # End Void
        # desaturate to 0.1, hue = 280°
        for k, (h, s, v) in colors.items():
            if k == "accent":
                h = 340
                s = 0.3
                v = 0.5
            elif k == "particle":
                h = 280
                s = 0.2
                v = 0.3
            else:
                h = 280
                s = 0.1
                v = 0.15
            colors[k] = (h, s, v)

    return BiomePalette(
        biome_id=palette.biome_id,
        base_hue=palette.base_hue,
        hue_range=palette.hue_range,
        saturation_range=palette.saturation_range,
        value_range=palette.value_range,
        accent_hue=palette.accent_hue,
        colors=colors,
    )


def get_sanity_shader_uniforms(world_sanity: float, sanity_seed: int) -> Dict[str, float]:
    """Generate shader uniforms for sanity effects."""
    stage = 1 if world_sanity > 75 else (2 if world_sanity > 50 else (3 if world_sanity > 25 else 4))
    intensity = 1.0 - world_sanity / 100.0

    return {
        "u_sanity_stage": float(stage),
        "u_sanity_intensity": intensity,
        "u_time": 0.0,
        "u_sanity_seed": float(sanity_seed & 0xFFFFFFFF),
        # Stage 2+
        "u_desaturation": min(0.9, intensity * 1.2),
        "u_hue_shift": 15.0 * max(0, stage - 1) + 30.0 * max(0, stage - 2),
        "u_contrast": 1.0 + 0.2 * max(0, stage - 1) + 0.3 * max(0, stage - 2),
        # Stage 3+
        "u_vertex_jitter": 0.0 if stage < 3 else intensity * 2.0,
        "u_mirror_factor": 0.0 if stage < 3 else intensity * 0.5,
        "u_fog_density": 0.0 if stage < 3 else intensity * 0.6,
        # Stage 4
        "u_void_noise": 0.0 if stage < 4 else intensity * 0.3,
        "u_vignette": intensity * 0.8,
        "u_chromatic_aberration": intensity * 0.3,
    }


def generate_shader_glsl() -> Tuple[str, str]:
    """Return vertex and fragment shader source for sanity effects."""
    vertex_shader = """
#version 330 core
layout(location = 0) in vec2 a_position;
layout(location = 1) in vec2 a_texcoord;

uniform mat4 u_projection;
uniform mat4 u_view;
uniform float u_time;
uniform float u_sanity_stage;
uniform float u_sanity_intensity;
uniform float u_vertex_jitter;
uniform uint u_sanity_seed;

out vec2 v_texcoord;
out float v_sanity_intensity;

uint hash(uint x) {
    x ^= x >> 16;
    x *= 0x7feb352d;
    x ^= x >> 15;
    x *= 0x846ca68b;
    x ^= x >> 16;
    return x;
}

float rand(vec2 co) {
    return float(hash(uint(co.x * 1000.0) ^ uint(co.y * 1000.0) ^ u_sanity_seed)) / 4294967295.0;
}

void main() {
    v_texcoord = a_texcoord;
    v_sanity_intensity = u_sanity_intensity;

    vec2 pos = a_position;
    if (u_sanity_stage >= 3.0 && u_vertex_jitter > 0.0) {
        // Vertex distortion for Labyrinth stage
        vec2 jitter = vec2(rand(pos * 0.01 + u_time), rand(pos * 0.01 + u_time + 100.0)) - 0.5;
        pos += jitter * u_vertex_jitter * u_sanity_intensity;
    }

    gl_Position = u_projection * u_view * vec4(pos, 0.0, 1.0);
}
"""

    fragment_shader = """
#version 330 core
in vec2 v_texcoord;
in float v_sanity_intensity;

uniform sampler2D u_texture;
uniform vec3 u_sky_color;
uniform vec3 u_horizon_color;
uniform vec3 u_accent_color;
uniform float u_sanity_stage;
uniform float u_sanity_intensity;
uniform float u_time;
uniform float u_desaturation;
uniform float u_hue_shift;
uniform float u_contrast;
uniform float u_mirror_factor;
uniform float u_fog_density;
uniform float u_void_noise;
uniform float u_vignette;
uniform float u_chromatic_aberration;
uniform uint u_sanity_seed;

out vec4 fragColor;

uint hash(uint x) {
    x ^= x >> 16;
    x *= 0x7feb352d;
    x ^= x >> 15;
    x *= 0x846ca68b;
    x ^= x >> 16;
    return x;
}

float rand(vec2 co) {
    return float(hash(uint(co.x * 1000.0) ^ uint(co.y * 1000.0) ^ u_sanity_seed)) / 4294967295.0;
}

vec3 rgb2hsv(vec3 c) {
    vec4 K = vec4(0.0, -1.0/3.0, 2.0/3.0, -1.0);
    vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
    vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
    float d = q.x - min(q.w, q.y);
    float e = 1.0e-10;
    return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

vec3 hsv2rgb(vec3 c) {
    vec4 K = vec4(1.0, 2.0/3.0, 1.0/3.0, 3.0);
    vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
    return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}

void main() {
    vec2 uv = v_texcoord;
    vec3 color = texture(u_texture, uv).rgb;

    // Palette transformation
    if (u_sanity_stage >= 2.0) {
        vec3 hsv = rgb2hsv(color);
        hsv.x = fract(hsv.x + u_hue_shift / 360.0);
        hsv.y *= (1.0 - u_desaturation);
        hsv.z *= u_contrast;
        color = hsv2rgb(hsv);
    }

    // Sanity glitch overlay
    if (u_sanity_intensity > 0.0) {
        // Scanlines
        float scanline = sin(uv.y * 800.0 + u_time * 10.0) * 0.02 * u_sanity_intensity;
        color += scanline;

        // RGB channel shift (chromatic aberration)
        if (u_chromatic_aberration > 0.0) {
            vec2 offset = vec2(u_chromatic_aberration * 0.005 * sin(u_time * 2.0), 0.0);
            float r = texture(u_texture, uv + offset).r;
            float g = texture(u_texture, uv).g;
            float b = texture(u_texture, uv - offset).b;
            color = vec3(r, g, b);
        }

        // Block corruption (Stage 3+)
        if (u_sanity_stage >= 3.0) {
            vec2 block_uv = floor(uv * 64.0);
            float corruption = rand(block_uv) * u_sanity_intensity * 0.3;
            if (corruption > 0.7) {
                color = mix(color, vec3(rand(uv + u_time), rand(uv + u_time + 1.0), rand(uv + u_time + 2.0)), corruption);
            }
        }

        // Void noise (Stage 4)
        if (u_void_noise > 0.0) {
            float vn = rand(uv * 10.0 + u_time * 0.5) * u_void_noise;
            color = mix(color, vec3(0.1, 0.05, 0.15), vn);
        }
    }

    // Vignette
    if (u_vignette > 0.0) {
        float dist = length(uv - 0.5) * 2.0;
        float vig = smoothstep(0.5, 1.0, dist) * u_vignette;
        color *= (1.0 - vig);
    }

    // Fog (Stage 3+)
    if (u_fog_density > 0.0) {
        float fog = u_fog_density * (1.0 - uv.y);
        color = mix(color, u_sky_color, fog);
    }

    // Mirror effect (Stage 3+)
    if (u_mirror_factor > 0.0) {
        vec2 mirrored_uv = vec2(1.0 - uv.x, uv.y);
        vec3 mirrored = texture(u_texture, mirrored_uv).rgb;
        color = mix(color, mirrored, u_mirror_factor * v_sanity_intensity);
    }

    fragColor = vec4(color, 1.0);
}
"""
    return vertex_shader, fragment_shader