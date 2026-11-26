"""Post-Process Effect Shaders — F5: Bloom, CRT, vignette, color grading.

Provides:
- BloomEffect: bright pass + blur + composite
- CRTEffect: scanlines, curvature, chromatic aberration
- VignetteEffect: radial darkening
- ColorGradingEffect: LUT, contrast, saturation, gamma
- EffectChain: composable effect pipeline
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from OpenGL import GL as gl
else:
    gl = None  # type: ignore

from .core import ShaderProgram


# Fullscreen quad vertex shader (shared)
QUAD_VERTEX = """#version 330 core
layout(location = 0) in vec2 a_position;
layout(location = 1) in vec2 a_texcoord;

out vec2 v_texcoord;

void main() {
    v_texcoord = a_texcoord;
    gl_Position = vec4(a_position, 0.0, 1.0);
}
"""


# ─── Bloom ───
BLOOM_BRIGHT_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_scene;
uniform float u_threshold;
uniform float u_knee;

void main() {
    vec3 color = texture(u_scene, v_texcoord).rgb;
    float max_component = max(max(color.r, color.g), color.b);
    float bright = smoothstep(u_threshold - u_knee, u_threshold + u_knee, max_component);
    fragColor = vec4(color * bright, 1.0);
}
"""

BLOOM_BLUR_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_texture;
uniform vec2 u_texel_size;
uniform bool u_horizontal;
uniform float u_weight[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);

void main() {
    vec3 color = texture(u_texture, v_texcoord).rgb * u_weight[0];
    vec2 offset = u_horizontal ? vec2(u_texel_size.x, 0.0) : vec2(0.0, u_texel_size.y);
    
    for (int i = 1; i < 5; i++) {
        color += texture(u_texture, v_texcoord + offset * float(i)).rgb * u_weight[i];
        color += texture(u_texture, v_texcoord - offset * float(i)).rgb * u_weight[i];
    }
    
    fragColor = vec4(color, 1.0);
}
"""

BLOOM_COMPOSITE_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_scene;
uniform sampler2D u_bloom;
uniform float u_exposure;
uniform float u_bloom_intensity;
uniform float u_gamma;

void main() {
    vec3 scene = texture(u_scene, v_texcoord).rgb;
    vec3 bloom = texture(u_bloom, v_texcoord).rgb;
    
    vec3 color = scene + bloom * u_bloom_intensity;
    color *= u_exposure;
    color = pow(color, vec3(1.0 / u_gamma));
    
    fragColor = vec4(color, 1.0);
}
"""


# ─── CRT ───
CRT_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_scene;
uniform float u_time;
uniform float u_scanline_intensity;
uniform float u_curvature;
uniform float u_chromatic_aberration;
uniform vec2 u_screen_size;

void main() {
    vec2 uv = v_texcoord;
    
    // Screen curvature
    vec2 center = vec2(0.5);
    vec2 dir = uv - center;
    float dist = length(dir);
    float curve = 1.0 + u_curvature * dist * dist;
    uv = center + dir * curve;
    
    // Chromatic aberration
    float ca = u_chromatic_aberration * dist * 0.01;
    vec2 ca_offset = normalize(dir) * ca;
    
    float r = texture(u_scene, uv + ca_offset).r;
    float g = texture(u_scene, uv).g;
    float b = texture(u_scene, uv - ca_offset).b;
    
    // Scanlines
    float scanline = sin(uv.y * u_screen_size.y * 0.5 + u_time * 0.1) * 0.5 + 0.5;
    float scanline_weight = mix(1.0, scanline, u_scanline_intensity);
    
    vec3 color = vec3(r, g, b) * scanline_weight;
    
    // Vignette
    float vignette = 1.0 - dist * 1.5;
    color *= vignette;
    
    // Noise
    float noise = fract(sin(dot(uv * u_screen_size, vec2(12.9898, 78.233))) * 43758.5453) * 0.02;
    color += noise;
    
    fragColor = vec4(color, 1.0);
}
"""


# ─── Vignette ───
VIGNETTE_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_scene;
uniform float u_intensity;
uniform float u_radius;
uniform float u_softness;
uniform vec2 u_center;

void main() {
    vec2 dir = v_texcoord - u_center;
    float dist = length(dir) * 2.0; // Normalize to ~1 at corners
    
    float vignette = smoothstep(u_radius, u_radius + u_softness, dist);
    vignette = mix(1.0, 1.0 - u_intensity, vignette);
    
    vec3 color = texture(u_scene, v_texcoord).rgb * vignette;
    fragColor = vec4(color, 1.0);
}
"""


# ─── Color Grading ───
COLOR_GRADING_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_scene;
uniform sampler2D u_lut;        // 3D LUT as 2D texture (16x16x16 = 256x16)
uniform float u_lut_intensity;
uniform float u_contrast;
uniform float u_saturation;
uniform float u_gamma;
uniform float u_exposure;
uniform vec3 u_lift;
uniform vec3 u_gain;

void main() {
    vec3 color = texture(u_scene, v_texcoord).rgb;
    
    // Exposure
    color *= u_exposure;
    
    // Lift/Gamma/Gain (ASC CDL)
    color = max(color + u_lift, 0.0);
    color = pow(color, vec3(1.0 / u_gamma));
    color *= u_gain;
    
    // Contrast (pivot at 0.5)
    color = (color - 0.5) * u_contrast + 0.5;
    
    // Saturation
    float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
    color = mix(vec3(luminance), color, u_saturation);
    
    // LUT
    if (u_lut_intensity > 0.0) {
        vec3 lut_color = sample_lut_3d(color);
        color = mix(color, lut_color, u_lut_intensity);
    }
    
    fragColor = vec4(color, 1.0);
}

// Sample 3D LUT stored as 2D texture (16 slices of 16x16)
vec3 sample_lut_3d(vec3 color) {
    float slice_size = 1.0 / 16.0;
    float slice_pixels = 16.0;
    
    vec2 slice_uv = color.rg * slice_pixels;
    vec2 slice_uv_floor = floor(slice_uv);
    vec2 slice_uv_frac = fract(slice_uv);
    
    // Blue channel determines slice
    float slice = color.b * 15.0;
    float slice_floor = floor(slice);
    float slice_frac = slice - slice_floor;
    
    // UV in texture space (256x16 layout)
    vec2 tex_size = vec2(256.0, 16.0);
    vec2 uv0 = (slice_uv_floor + vec2(slice_uv_frac.x, 0.0) + slice_floor * slice_pixels) / tex_size;
    vec2 uv1 = (slice_uv_floor + vec2(slice_uv_frac.x, 0.0) + min(slice_floor + 1.0, 15.0) * slice_pixels) / tex_size;
    
    vec3 c0 = texture(u_lut, uv0).rgb;
    vec3 c1 = texture(u_lut, uv1).rgb;
    
    return mix(c0, c1, slice_frac);
}
"""


# ─── Effect Types ───
class EffectType(IntEnum):
    BLOOM = 0
    CRT = 1
    VIGNETTE = 2
    COLOR_GRADING = 3


@dataclass
class EffectConfig:
    """Base configuration for post-process effects."""
    enabled: bool = True
    intensity: float = 1.0


@dataclass
class BloomConfig(EffectConfig):
    threshold: float = 1.0
    knee: float = 0.1
    intensity: float = 0.5
    blur_passes: int = 4


@dataclass
class CRTConfig(EffectConfig):
    scanline_intensity: float = 0.3
    curvature: float = 0.15
    chromatic_aberration: float = 2.0


@dataclass
class VignetteConfig(EffectConfig):
    intensity: float = 0.5
    radius: float = 0.7
    softness: float = 0.3
    center: tuple[float, float] = (0.5, 0.5)


@dataclass
class ColorGradingConfig(EffectConfig):
    contrast: float = 1.0
    saturation: float = 1.0
    gamma: float = 2.2
    exposure: float = 1.0
    lift: tuple[float, float, float] = (0.0, 0.0, 0.0)
    gain: tuple[float, float, float] = (1.0, 1.0, 1.0)
    lut_intensity: float = 0.0


class EffectChain:
    """Composable post-process effect pipeline."""

    def __init__(self, screen_size: tuple[int, int]):
        self.screen_size = screen_size
        self._shaders: dict[EffectType, ShaderProgram] = {}
        self._fbo_a: int = 0
        self._fbo_b: int = 0
        self._tex_a: int = 0
        self._tex_b: int = 0
        self._bloom_tex: list[int] = []
        self._pingpong = False

        # Configs
        self.bloom = BloomConfig()
        self.crt = CRTConfig()
        self.vignette = VignetteConfig()
        self.color_grading = ColorGradingConfig()

        # Active effects (order matters)
        self.active_effects: list[EffectType] = [
            EffectType.BLOOM,
            EffectType.COLOR_GRADING,
            EffectType.VIGNETTE,
            EffectType.CRT,
        ]

    def initialize(self) -> bool:
        from .core import ShaderProgram
        from OpenGL import GL as gl

        # Compile shaders
        self._shaders[EffectType.BLOOM] = ShaderProgram(QUAD_VERTEX, BLOOM_COMPOSITE_FRAGMENT)
        self._shaders[EffectType.CRT] = ShaderProgram(QUAD_VERTEX, CRT_FRAGMENT)
        self._shaders[EffectType.VIGNETTE] = ShaderProgram(QUAD_VERTEX, VIGNETTE_FRAGMENT)
        self._shaders[EffectType.COLOR_GRADING] = ShaderProgram(QUAD_VERTEX, COLOR_GRADING_FRAGMENT)

        # Bloom sub-shaders
        self._bright_shader = ShaderProgram(QUAD_VERTEX, BLOOM_BRIGHT_FRAGMENT)
        self._blur_shader = ShaderProgram(QUAD_VERTEX, BLOOM_BLUR_FRAGMENT)

        for name, shader in self._shaders.items():
            if not shader.compile():
                print(f"Failed to compile {name} shader")
                return False
        if not self._bright_shader.compile() or not self._blur_shader.compile():
            return False

        # Create ping-pong FBOs
        self._fbo_a = gl.glGenFramebuffers(1)
        self._fbo_b = gl.glGenFramebuffers(1)
        self._tex_a = gl.glGenTextures(1)
        self._tex_b = gl.glGenTextures(1)

        w, h = self.screen_size
        for tex in (self._tex_a, self._tex_b):
            gl.glBindTexture(gl.GL_TEXTURE_2D, tex)
            gl.glTexImage2D(gl.GL_TEXTURE_2D, 0, gl.GL_RGBA16F, w, h, 0,
                           gl.GL_RGBA, gl.GL_HALF_FLOAT, None)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)

        # Bloom mip chain for blur
        self._bloom_tex = gl.glGenTextures(5)
        bw, bh = w // 2, h // 2
        for i, tex in enumerate(self._bloom_tex):
            gl.glBindTexture(gl.GL_TEXTURE_2D, tex)
            gl.glTexImage2D(gl.GL_TEXTURE_2D, 0, gl.GL_RGBA16F, max(1, bw), max(1, bh), 0,
                           gl.GL_RGBA, gl.GL_HALF_FLOAT, None)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)
            bw = max(1, bw // 2)
            bh = max(1, bh // 2)

        # Attach to FBOs
        for fbo, tex in [(self._fbo_a, self._tex_a), (self._fbo_b, self._tex_b)]:
            gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, fbo)
            gl.glFramebufferTexture2D(gl.GL_FRAMEBUFFER, gl.GL_COLOR_ATTACHMENT0,
                                      gl.GL_TEXTURE_2D, tex, 0)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)

        return True

    def render(self, scene_tex: int, time: float = 0.0) -> int:
        """Process scene texture through effect chain, return final texture."""
        if not self._shaders:
            return scene_tex

        from OpenGL import GL as gl

        current_tex = scene_tex
        self._pingpong = False

        for effect in self.active_effects:
            if effect == EffectType.BLOOM and self.bloom.enabled:
                current_tex = self._apply_bloom(current_tex)
            elif effect == EffectType.COLOR_GRADING and self.color_grading.enabled:
                current_tex = self._apply_effect(effect, current_tex, time, self._color_grading_uniforms)
            elif effect == EffectType.VIGNETTE and self.vignette.enabled:
                current_tex = self._apply_effect(effect, current_tex, time, self._vignette_uniforms)
            elif effect == EffectType.CRT and self.crt.enabled:
                current_tex = self._apply_effect(effect, current_tex, time, self._crt_uniforms)

        return current_tex

    def _apply_bloom(self, scene_tex: int) -> int:
        from OpenGL import GL as gl

        # Bright pass
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, self._fbo_a)
        gl.glViewport(0, 0, self.screen_size[0] // 2, self.screen_size[1] // 2)
        self._bright_shader.use()
        self._bright_shader.set_uniform("u_scene", 0)
        self._bright_shader.set_uniform("u_threshold", self.bloom.threshold)
        self._bright_shader.set_uniform("u_knee", self.bloom.knee)
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, scene_tex)
        self._draw_quad()

        # Blur passes (ping-pong)
        last_tex = self._tex_a
        for i in range(self.bloom.blur_passes):
            target_fbo = self._fbo_b if i % 2 == 0 else self._fbo_a
            target_tex = self._tex_b if i % 2 == 0 else self._tex_a

            gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, target_fbo)
            self._blur_shader.use()
            self._blur_shader.set_uniform("u_texture", 0)
            self._blur_shader.set_uniform("u_texel_size", (1.0 / self.screen_size[0], 1.0 / self.screen_size[1]))
            self._blur_shader.set_uniform("u_horizontal", i % 2 == 0)
            gl.glActiveTexture(gl.GL_TEXTURE0)
            gl.glBindTexture(gl.GL_TEXTURE_2D, last_tex)
            self._draw_quad()
            last_tex = target_tex

        # Composite
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, self._fbo_b)
        gl.glViewport(0, 0, *self.screen_size)
        self._shaders[EffectType.BLOOM].use()
        self._shaders[EffectType.BLOOM].set_uniform("u_scene", 0)
        self._shaders[EffectType.BLOOM].set_uniform("u_bloom", 1)
        self._shaders[EffectType.BLOOM].set_uniform("u_exposure", self.color_grading.exposure)
        self._shaders[EffectType.BLOOM].set_uniform("u_bloom_intensity", self.bloom.intensity)
        self._shaders[EffectType.BLOOM].set_uniform("u_gamma", self.color_grading.gamma)
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, scene_tex)
        gl.glActiveTexture(gl.GL_TEXTURE1)
        gl.glBindTexture(gl.GL_TEXTURE_2D, last_tex)
        self._draw_quad()

        return self._tex_b

    def _apply_effect(self, effect: EffectType, input_tex: int, time: float,
                      uniform_fn) -> int:
        from OpenGL import GL as gl

        target_fbo = self._fbo_b if not self._pingpong else self._fbo_a
        target_tex = self._tex_b if not self._pingpong else self._tex_a
        self._pingpong = not self._pingpong

        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, target_fbo)
        gl.glViewport(0, 0, *self.screen_size)

        shader = self._shaders[effect]
        shader.use()
        uniform_fn(shader, time)
        shader.set_uniform("u_scene", 0)
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, input_tex)
        self._draw_quad()

        return target_tex

    def _crt_uniforms(self, shader: ShaderProgram, time: float) -> None:
        shader.set_uniform("u_time", time)
        shader.set_uniform("u_scanline_intensity", self.crt.scanline_intensity)
        shader.set_uniform("u_curvature", self.crt.curvature)
        shader.set_uniform("u_chromatic_aberration", self.crt.chromatic_aberration)
        shader.set_uniform("u_screen_size", self.screen_size)

    def _vignette_uniforms(self, shader: ShaderProgram, time: float) -> None:
        shader.set_uniform("u_intensity", self.vignette.intensity)
        shader.set_uniform("u_radius", self.vignette.radius)
        shader.set_uniform("u_softness", self.vignette.softness)
        shader.set_uniform("u_center", self.vignette.center)

    def _color_grading_uniforms(self, shader: ShaderProgram, time: float) -> None:
        c = self.color_grading
        shader.set_uniform("u_contrast", c.contrast)
        shader.set_uniform("u_saturation", c.saturation)
        shader.set_uniform("u_gamma", c.gamma)
        shader.set_uniform("u_exposure", c.exposure)
        shader.set_uniform("u_lift", c.lift)
        shader.set_uniform("u_gain", c.gain)
        shader.set_uniform("u_lut_intensity", c.lut_intensity)

    def _draw_quad(self) -> None:
        from OpenGL import GL as gl
        gl.glBegin(gl.GL_TRIANGLE_STRIP)
        gl.glVertex2f(-1, -1); gl.glTexCoord2f(0, 0)
        gl.glVertex2f(1, -1);  gl.glTexCoord2f(1, 0)
        gl.glVertex2f(-1, 1);  gl.glTexCoord2f(0, 1)
        gl.glVertex2f(1, 1);   gl.glTexCoord2f(1, 1)
        gl.glEnd()

    def dispose(self) -> None:
        from OpenGL import GL as gl
        for shader in self._shaders.values():
            shader.dispose()
        self._bright_shader.dispose()
        self._blur_shader.dispose()
        if self._fbo_a:
            gl.glDeleteFramebuffers(1, [self._fbo_a])
        if self._fbo_b:
            gl.glDeleteFramebuffers(1, [self._fbo_b])
        for tex in [self._tex_a, self._tex_b] + self._bloom_tex:
            if tex:
                gl.glDeleteTextures(1, [tex])