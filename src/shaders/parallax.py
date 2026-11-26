"""Parallax Shaders — F5: Multi-layer parallax with depth distortion.

Provides:
- ParallaxLayer: depth, speed factor, texture
- ParallaxSystem: manages layers, renders with camera offset
- ParallaxShader: vertex displacement for depth effect
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pygame
    from OpenGL import GL as gl
else:
    pygame = None  # type: ignore
    gl = None  # type: ignore

from .core import ShaderProgram


# GLSL Sources
PARALLAX_VERTEX = """#version 330 core
layout(location = 0) in vec2 a_position;
layout(location = 1) in vec2 a_texcoord;

out vec2 v_texcoord;
out float v_depth;

uniform mat3 u_projection;
uniform vec2 u_camera_pos;
uniform float u_layer_depth;
uniform float u_parallax_strength;

void main() {
    vec2 parallax_offset = u_camera_pos * u_layer_depth * u_parallax_strength;
    vec2 world_pos = a_position + parallax_offset;
    vec3 pos = u_projection * vec3(world_pos, 1.0);
    gl_Position = vec4(pos.xy, 0.0, 1.0);
    v_texcoord = a_texcoord;
    v_depth = u_layer_depth;
}
"""

PARALLAX_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
in float v_depth;
out vec4 fragColor;

uniform sampler2D u_texture;
uniform vec4 u_tint;
uniform float u_time;
uniform float v_depth;

void main() {
    vec4 tex = texture(u_texture, v_texcoord);
    
    // Depth-based atmospheric perspective
    float haze = smoothstep(0.0, 1.0, v_depth);
    vec3 atmosphere = mix(vec3(0.1, 0.15, 0.25), vec3(0.4, 0.5, 0.7), haze);
    
    // Subtle time-based distortion for far layers
    float distortion = sin(v_texcoord.x * 10.0 + u_time * 0.5) * 
                       cos(v_texcoord.y * 8.0 + u_time * 0.3) * 
                       (1.0 - v_depth) * 0.002;
    
    vec2 distorted_uv = v_texcoord + vec2(distortion, distortion * 0.5);
    vec4 distorted_tex = texture(u_texture, distorted_uv);
    
    vec3 color = mix(tex.rgb, distorted_tex.rgb, 0.3);
    color = mix(color, atmosphere, haze * 0.4);
    
    fragColor = vec4(color * u_tint.rgb, tex.a * u_tint.a);
}
"""


PARALLAX_COMPOSITE_VERTEX = """#version 330 core
layout(location = 0) in vec2 a_position;
layout(location = 1) in vec2 a_texcoord;

out vec2 v_texcoord;

uniform mat3 u_projection;

void main() {
    vec3 pos = u_projection * vec3(a_position, 1.0);
    gl_Position = vec4(pos.xy, 0.0, 1.0);
    v_texcoord = a_texcoord;
}
"""

PARALLAX_COMPOSITE_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_layer0;
uniform sampler2D u_layer1;
uniform sampler2D u_layer2;
uniform sampler2D u_layer3;
uniform sampler2D u_layer4;
uniform sampler2D u_layer5;
uniform int u_layer_count;
uniform float u_time;

void main() {
    vec3 color = vec3(0.0);
    float alpha = 0.0;
    
    // Sample layers back-to-front
    if (u_layer_count > 0) {
        vec4 l0 = texture(u_layer0, v_texcoord);
        color = l0.rgb;
        alpha = l0.a;
    }
    if (u_layer_count > 1) {
        vec4 l1 = texture(u_layer1, v_texcoord);
        color = mix(color, l1.rgb, l1.a);
        alpha = max(alpha, l1.a);
    }
    if (u_layer_count > 2) {
        vec4 l2 = texture(u_layer2, v_texcoord);
        color = mix(color, l2.rgb, l2.a);
        alpha = max(alpha, l2.a);
    }
    if (u_layer_count > 3) {
        vec4 l3 = texture(u_layer3, v_texcoord);
        color = mix(color, l3.rgb, l3.a);
        alpha = max(alpha, l3.a);
    }
    if (u_layer_count > 4) {
        vec4 l4 = texture(u_layer4, v_texcoord);
        color = mix(color, l4.rgb, l4.a);
        alpha = max(alpha, l4.a);
    }
    if (u_layer_count > 5) {
        vec4 l5 = texture(u_layer5, v_texcoord);
        color = mix(color, l5.rgb, l5.a);
        alpha = max(alpha, l5.a);
    }
    
    // Vignette
    float vignette = 1.0 - length(v_texcoord - 0.5) * 1.2;
    color *= vignette;
    
    fragColor = vec4(color, alpha);
}
"""


@dataclass
class ParallaxLayer:
    """Single parallax layer with depth and texture."""
    texture_id: int = 0
    depth: float = 0.5          # 0.0 = far (bg), 1.0 = near (fg)
    speed_factor: float = 1.0   # Camera movement multiplier
    tint: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)
    scale: tuple[float, float] = (1.0, 1.0)
    offset: tuple[float, float] = (0.0, 0.0)
    repeat: bool = True


class ParallaxSystem:
    """Manages parallax layers and renders them."""

    def __init__(self, screen_size: tuple[int, int], max_layers: int = 6):
        self.screen_size = screen_size
        self.max_layers = max_layers
        self.layers: list[ParallaxLayer] = []
        self._layer_shader: ShaderProgram | None = None
        self._composite_shader: ShaderProgram | None = None
        self._fbo: int = 0
        self._layer_textures: list[int] = []

    def initialize(self) -> bool:
        from .core import ShaderProgram
        from OpenGL import GL as gl

        self._layer_shader = ShaderProgram(PARALLAX_VERTEX, PARALLAX_FRAGMENT)
        self._composite_shader = ShaderProgram(PARALLAX_COMPOSITE_VERTEX, PARALLAX_COMPOSITE_FRAGMENT)

        if not self._layer_shader.compile() or not self._composite_shader.compile():
            return False

        # Create layer render textures
        w, h = self.screen_size
        self._layer_textures = gl.glGenTextures(self.max_layers)
        for tex in self._layer_textures:
            gl.glBindTexture(gl.GL_TEXTURE_2D, tex)
            gl.glTexImage2D(gl.GL_TEXTURE_2D, 0, gl.GL_RGBA8, w, h, 0,
                           gl.GL_RGBA, gl.GL_UNSIGNED_BYTE, None)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)
            wrap = gl.GL_REPEAT if True else gl.GL_CLAMP_TO_EDGE
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, wrap)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, wrap)

        # Composite FBO
        self._fbo = gl.glGenFramebuffers(1)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, self._fbo)
        # We'll attach layer 0 as color attachment for composite
        gl.glFramebufferTexture2D(gl.GL_FRAMEBUFFER, gl.GL_COLOR_ATTACHMENT0,
                                  gl.GL_TEXTURE_2D, self._layer_textures[0], 0)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)

        return True

    def add_layer(self, layer: ParallaxLayer) -> int:
        if len(self.layers) >= self.max_layers:
            return -1
        self.layers.append(layer)
        return len(self.layers) - 1

    def remove_layer(self, index: int) -> bool:
        if 0 <= index < len(self.layers):
            self.layers.pop(index)
            return True
        return False

    def render(self, projection: list[float], camera_pos: tuple[float, float],
               time: float = 0.0) -> int:
        """Render all parallax layers, returns composite texture ID."""
        if not self._layer_shader or not self._composite_shader:
            return 0

        from OpenGL import GL as gl

        # Render each layer to its texture
        for i, layer in enumerate(self.layers):
            if i >= self.max_layers:
                break

            gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, self._fbo)
            gl.glFramebufferTexture2D(gl.GL_FRAMEBUFFER, gl.GL_COLOR_ATTACHMENT0,
                                      gl.GL_TEXTURE_2D, self._layer_textures[i], 0)
            gl.glViewport(0, 0, *self.screen_size)
            gl.glClearColor(0, 0, 0, 0)
            gl.glClear(gl.GL_COLOR_BUFFER_BIT)

            self._layer_shader.use()
            self._layer_shader.set_uniform("u_projection", projection)
            self._layer_shader.set_uniform("u_camera_pos", camera_pos)
            self._layer_shader.set_uniform("u_layer_depth", layer.depth)
            self._layer_shader.set_uniform("u_parallax_strength", layer.speed_factor)
            self._layer_shader.set_uniform("u_tint", layer.tint)
            self._layer_shader.set_uniform("u_time", time)

            gl.glActiveTexture(gl.GL_TEXTURE0)
            gl.glBindTexture(gl.GL_TEXTURE_2D, layer.texture_id)
            self._layer_shader.set_uniform("u_texture", 0)

            self._draw_quad()

        # Composite pass
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)  # Render to screen or target
        gl.glViewport(0, 0, *self.screen_size)

        self._composite_shader.use()
        self._composite_shader.set_uniform("u_projection", projection)
        self._composite_shader.set_uniform("u_layer_count", len(self.layers))
        self._composite_shader.set_uniform("u_time", time)

        for i in range(min(len(self.layers), 6)):
            gl.glActiveTexture(gl.GL_TEXTURE0 + i)
            gl.glBindTexture(gl.GL_TEXTURE_2D, self._layer_textures[i])
            self._composite_shader.set_uniform(f"u_layer{i}", i)

        self._draw_quad()

        return self._layer_textures[0] if self._layer_textures else 0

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
        if self._layer_shader:
            self._layer_shader.dispose()
        if self._composite_shader:
            self._composite_shader.dispose()
        if self._fbo:
            gl.glDeleteFramebuffers(1, [self._fbo])
        if self._layer_textures:
            gl.glDeleteTextures(len(self._layer_textures), self._layer_textures)


def create_parallax_shader() -> ShaderProgram:
    from .core import ShaderProgram
    return ShaderProgram(PARALLAX_VERTEX, PARALLAX_FRAGMENT)


def create_parallax_composite_shader() -> ShaderProgram:
    from .core import ShaderProgram
    return ShaderProgram(PARALLAX_COMPOSITE_VERTEX, PARALLAX_COMPOSITE_FRAGMENT)