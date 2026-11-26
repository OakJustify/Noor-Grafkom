"""Lighting Shaders — F5: 2D dynamic lighting with normal maps.

Provides:
- PointLight: position, radius, color, falloff
- LightingSystem: manages light list, renders to light buffer
- LightShader: deferred lighting composition
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pygame
    from OpenGL import GL as gl
else:
    pygame = None  # type: ignore
    gl = None  # type: ignore

from .core import ShaderProgram, UniformSpec


# GLSL Sources
LIGHT_VERTEX = """#version 330 core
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

LIGHT_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_normal_map;
uniform sampler2D u_diffuse_map;
uniform sampler2D u_specular_map;
uniform vec2 u_screen_size;
uniform float u_time;

#define MAX_LIGHTS 32
uniform int u_light_count;
uniform vec3 u_lights[MAX_LIGHTS];       // x=pos.x, y=pos.y, z=radius
uniform vec4 u_light_colors[MAX_LIGHTS]; // rgb=color, a=intensity
uniform vec2 u_light_falloff[MAX_LIGHTS]; // x=constant, y=quadratic

vec3 sample_normal(vec2 uv) {
    vec3 n = texture(u_normal_map, uv).rgb;
    return normalize(n * 2.0 - 1.0);
}

float attenuation(float dist, vec2 falloff) {
    return 1.0 / (falloff.x + falloff.y * dist * dist);
}

void main() {
    vec3 normal = sample_normal(v_texcoord);
    vec3 diffuse = texture(u_diffuse_map, v_texcoord).rgb;
    float specular = texture(u_specular_map, v_texcoord).r;

    vec3 color = vec3(0.0);
    vec2 frag_pos = v_texcoord * u_screen_size;

    for (int i = 0; i < u_light_count; i++) {
        vec2 light_pos = u_lights[i].xy;
        float radius = u_lights[i].z;
        vec3 light_color = u_light_colors[i].rgb;
        float intensity = u_light_colors[i].a;
        vec2 falloff = u_light_falloff[i];

        vec2 to_light = light_pos - frag_pos;
        float dist = length(to_light);
        if (dist > radius) continue;

        float atten = attenuation(dist, falloff) * intensity;
        vec3 light_dir = normalize(vec3(to_light, radius * 0.5));
        float diff = max(dot(normal, light_dir), 0.0);
        float spec = pow(max(dot(reflect(-light_dir, normal), vec3(0,0,1)), 0.0), 32.0);

        color += light_color * (diffuse * diff + specular * spec) * atten;
    }

    // Ambient
    color += diffuse * 0.15;

    fragColor = vec4(color, 1.0);
}
"""


@dataclass
class PointLight:
    """2D point light with quadratic falloff."""
    x: float = 0.0
    y: float = 0.0
    radius: float = 200.0
    r: float = 1.0
    g: float = 1.0
    b: float = 1.0
    intensity: float = 1.0
    constant_falloff: float = 0.5
    quadratic_falloff: float = 0.002

    def to_uniforms(self, index: int) -> dict[str, Any]:
        return {
            f"u_lights[{index}]": (self.x, self.y, self.radius),
            f"u_light_colors[{index}]": (self.r, self.g, self.b, self.intensity),
            f"u_light_falloff[{index}]": (self.constant_falloff, self.quadratic_falloff),
        }


class LightingSystem:
    """Manages dynamic lights and renders lighting pass."""

    def __init__(self, screen_size: tuple[int, int], max_lights: int = 32):
        self.screen_size = screen_size
        self.max_lights = max_lights
        self.lights: list[PointLight] = []
        self._shader: ShaderProgram | None = None
        self._fbo: int = 0
        self._color_tex: int = 0
        self._normal_tex: int = 0
        self._specular_tex: int = 0

    def initialize(self) -> bool:
        """Create shader and framebuffers."""
        from ..shaders import ShaderProgram
        from OpenGL import GL as gl

        self._shader = ShaderProgram(LIGHT_VERTEX, LIGHT_FRAGMENT)
        if not self._shader.compile():
            return False

        # Create light accumulation FBO
        self._fbo = gl.glGenFramebuffers(1)
        self._color_tex = gl.glGenTextures(1)
        self._normal_tex = gl.glGenTextures(1)
        self._specular_tex = gl.glGenTextures(1)

        w, h = self.screen_size
        for tex in (self._color_tex, self._normal_tex, self._specular_tex):
            gl.glBindTexture(gl.GL_TEXTURE_2D, tex)
            gl.glTexImage2D(gl.GL_TEXTURE_2D, 0, gl.GL_RGBA8, w, h, 0,
                           gl.GL_RGBA, gl.GL_UNSIGNED_BYTE, None)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
            gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)

        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, self._fbo)
        gl.glFramebufferTexture2D(gl.GL_FRAMEBUFFER, gl.GL_COLOR_ATTACHMENT0,
                                  gl.GL_TEXTURE_2D, self._color_tex, 0)
        status = gl.glCheckFramebufferStatus(gl.GL_FRAMEBUFFER)
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)

        return status == gl.GL_FRAMEBUFFER_COMPLETE

    def add_light(self, light: PointLight) -> int:
        """Add light, return index. Returns -1 if at max."""
        if len(self.lights) >= self.max_lights:
            return -1
        self.lights.append(light)
        return len(self.lights) - 1

    def remove_light(self, index: int) -> bool:
        if 0 <= index < len(self.lights):
            self.lights.pop(index)
            return True
        return False

    def clear_lights(self) -> None:
        self.lights.clear()

    def render(self, projection: list[float],
               diffuse_tex: int, normal_tex: int, specular_tex: int) -> int:
        """Render lighting pass, returns color texture ID."""
        if not self._shader or not self._shader._compiled:
            return 0

        from OpenGL import GL as gl

        # Bind light FBO
        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, self._fbo)
        gl.glViewport(0, 0, *self.screen_size)
        gl.glClearColor(0, 0, 0, 1)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)

        self._shader.use()

        # Set uniforms
        self._shader.set_uniform("u_projection", projection)
        self._shader.set_uniform("u_screen_size", self.screen_size)
        self._shader.set_uniform("u_light_count", len(self.lights))

        # Bind textures
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, normal_tex)
        self._shader.set_uniform("u_normal_map", 0)

        gl.glActiveTexture(gl.GL_TEXTURE1)
        gl.glBindTexture(gl.GL_TEXTURE_2D, diffuse_tex)
        self._shader.set_uniform("u_diffuse_map", 1)

        gl.glActiveTexture(gl.GL_TEXTURE2)
        gl.glBindTexture(gl.GL_TEXTURE_2D, specular_tex)
        self._shader.set_uniform("u_specular_map", 2)

        # Upload lights
        for i, light in enumerate(self.lights):
            for name, val in light.to_uniforms(i).items():
                self._shader.set_uniform(name, val)

        # Draw fullscreen quad
        self._draw_quad()

        gl.glBindFramebuffer(gl.GL_FRAMEBUFFER, 0)
        return self._color_tex

    def _draw_quad(self) -> None:
        """Draw fullscreen quad (assumes VAO bound externally or use immediate)."""
        from OpenGL import GL as gl
        gl.glBegin(gl.GL_TRIANGLE_STRIP)
        gl.glVertex2f(-1, -1); gl.glTexCoord2f(0, 0)
        gl.glVertex2f(1, -1);  gl.glTexCoord2f(1, 0)
        gl.glVertex2f(-1, 1);  gl.glTexCoord2f(0, 1)
        gl.glVertex2f(1, 1);   gl.glTexCoord2f(1, 1)
        gl.glEnd()

    def dispose(self) -> None:
        from OpenGL import GL as gl
        if self._shader:
            self._shader.dispose()
        if self._fbo:
            gl.glDeleteFramebuffers(1, [self._fbo])
        for tex in (self._color_tex, self._normal_tex, self._specular_tex):
            if tex:
                gl.glDeleteTextures(1, [tex])


def create_light_shader() -> ShaderProgram:
    """Factory for light composition shader."""
    from ..shaders import ShaderProgram
    return ShaderProgram(LIGHT_VERTEX, LIGHT_FRAGMENT)