"""Particle Shaders — F5: GPU particle systems with compute-style simulation.

Provides:
- ParticleShader: point sprite rendering with size/color over lifetime
- ParticleEmitter: CPU-side emitter configuration
- ParticleSystem: GPU buffer management, simulation, rendering
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from OpenGL import GL as gl
else:
    gl = None  # type: ignore

from .core import ShaderProgram


# GLSL Sources
PARTICLE_VERTEX = """#version 330 core
layout(location = 0) in vec2 a_position;     // Quad corner (-1,-1 to 1,1)
layout(location = 1) in vec2 a_texcoord;     // Quad UV
layout(location = 2) in vec3 a_particle_pos; // Instance: world position
layout(location = 3) in vec4 a_particle_color; // Instance: color (rgba)
layout(location = 4) in float a_particle_size; // Instance: size
layout(location = 5) in float a_particle_rotation; // Instance: rotation
layout(location = 6) in vec2 a_particle_velocity; // Instance: velocity (for stretch)
layout(location = 7) in float a_particle_life; // Instance: normalized life [0,1]

out vec2 v_texcoord;
out vec4 v_color;
out float v_life;

uniform mat3 u_projection;
uniform vec2 u_screen_size;
uniform float u_time;
uniform float u_stretch_factor;

void main() {
    // Particle center in screen space
    vec3 pos_proj = u_projection * vec3(a_particle_pos, 1.0);
    vec2 center = pos_proj.xy;
    
    // Velocity-based stretch
    vec2 vel_dir = normalize(a_particle_velocity);
    float speed = length(a_particle_velocity);
    float stretch = 1.0 + speed * u_stretch_factor;
    
    // Rotate quad
    float c = cos(a_particle_rotation);
    float s = sin(a_particle_rotation);
    mat2 rot = mat2(c, -s, s, c);
    
    // Base quad size
    vec2 quad_size = vec2(a_particle_size) * vec2(stretch, 1.0 / stretch);
    vec2 corner = rot * (a_position * quad_size);
    
    // Screen space position
    vec2 screen_pos = center + corner;
    vec3 final_pos = u_projection * vec3(screen_pos, 1.0);
    
    gl_Position = vec4(final_pos.xy, 0.0, 1.0);
    v_texcoord = a_texcoord;
    v_color = a_particle_color;
    v_life = a_particle_life;
}
"""

PARTICLE_FRAGMENT = """#version 330 core
in vec2 v_texcoord;
in vec4 v_color;
in float v_life;
out vec4 fragColor;

uniform sampler2D u_atlas;
uniform int u_atlas_rows;
uniform int u_atlas_cols;
uniform float u_softness;

void main() {
    // Atlas sampling
    vec2 atlas_size = vec2(float(u_atlas_cols), float(u_atlas_rows));
    vec2 frame_uv = v_texcoord / atlas_size;
    int frame_x = int(v_texcoord.x * float(u_atlas_cols));
    int frame_y = int(v_texcoord.y * float(u_atlas_rows));
    vec2 atlas_uv = (vec2(frame_x, frame_y) + v_texcoord) / atlas_size;
    
    vec4 tex = texture(u_atlas, atlas_uv);
    
    // Soft particle (fade edges)
    float dist = length(v_texcoord - 0.5) * 2.0;
    float alpha = smoothstep(1.0, 1.0 - u_softness, dist);
    
    // Life-based fade
    alpha *= smoothstep(0.0, 0.1, v_life) * smoothstep(1.0, 0.9, v_life);
    
    fragColor = vec4(v_color.rgb * tex.rgb, v_color.a * tex.a * alpha);
}
"""


PARTICLE_UPDATE_VERTEX = """#version 330 core
// Transform feedback vertex shader for GPU particle simulation
layout(location = 0) in vec3 a_position;
layout(location = 1) in vec4 a_color;
layout(location = 2) in float a_size;
layout(location = 3) in float a_rotation;
layout(location = 4) in vec2 a_velocity;
layout(location = 5) in float a_life;
layout(location = 6) in float a_max_life;
layout(location = 7) in vec2 a_acceleration;
layout(location = 8) in float a_spin;
layout(location = 9) in uint a_flags; // bit 0: alive, bit 1: emitter

out vec3 v_position;
out vec4 v_color;
out float v_size;
out float v_rotation;
out vec2 v_velocity;
out float v_life;
out float v_max_life;
out vec2 v_acceleration;
out float v_spin;
out uint v_flags;

uniform float u_dt;
uniform float u_time;
uniform vec2 u_gravity;
uniform vec2 u_wind;
uniform float u_drag;

void main() {
    uint alive = a_flags & 1u;
    if (alive == 0u) {
        // Dead particle - pass through unchanged
        v_position = a_position;
        v_color = a_color;
        v_size = a_size;
        v_rotation = a_rotation;
        v_velocity = a_velocity;
        v_life = a_life;
        v_max_life = a_max_life;
        v_acceleration = a_acceleration;
        v_spin = a_spin;
        v_flags = a_flags;
        return;
    }

    // Physics update
    vec2 accel = a_acceleration + u_gravity + u_wind;
    vec2 new_vel = a_velocity + accel * u_dt;
    new_vel *= (1.0 - u_drag * u_dt);
    vec3 new_pos = a_position + vec3(new_vel * u_dt, 0.0);
    
    float new_life = a_life + u_dt;
    float life_ratio = new_life / a_max_life;
    
    uint new_flags = alive;
    if (life_ratio >= 1.0) {
        new_flags = 0u; // Mark dead
        new_life = a_max_life;
    }
    
    v_position = new_pos;
    v_velocity = new_vel;
    v_life = new_life;
    v_max_life = a_max_life;
    v_rotation = a_rotation + a_spin * u_dt;
    v_size = a_size;
    v_color = a_color;
    v_acceleration = a_acceleration;
    v_spin = a_spin;
    v_flags = new_flags;
}
"""


@dataclass
class ParticleEmitterConfig:
    """Configuration for a particle emitter."""
    # Emission
    rate: float = 100.0           # Particles per second
    burst: int = 0                # Burst count on trigger
    burst_interval: float = 0.0   # Auto-burst interval (0 = manual)

    # Initial properties
    position: tuple[float, float] = (0.0, 0.0)
    position_var: tuple[float, float] = (0.0, 0.0)
    velocity: tuple[float, float] = (0.0, -50.0)
    velocity_var: tuple[float, float] = (20.0, 20.0)
    size: float = 16.0
    size_var: float = 4.0
    color: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)
    color_var: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    rotation: float = 0.0
    rotation_var: float = 3.14159
    spin: float = 0.0
    spin_var: float = 2.0
    life: float = 2.0
    life_var: float = 0.5

    # Physics
    gravity: tuple[float, float] = (0.0, -200.0)
    wind: tuple[float, float] = (0.0, 0.0)
    drag: float = 0.1
    stretch_factor: float = 0.01

    # Atlas
    atlas_rows: int = 1
    atlas_cols: int = 1
    animate_frames: bool = False
    frame_rate: float = 10.0


class ParticleSystem:
    """GPU-accelerated particle system with transform feedback."""

    def __init__(self, max_particles: int = 8192):
        self.max_particles = max_particles
        self._render_shader: ShaderProgram | None = None
        self._update_shader: ShaderProgram | None = None
        self._vao: int = 0
        self._vbo_pos: int = 0
        self._vbo_color: int = 0
        self._vbo_size: int = 0
        self._vbo_rot: int = 0
        self._vbo_vel: int = 0
        self._vbo_life: int = 0
        self._vbo_max_life: int = 0
        self._vbo_accel: int = 0
        self._vbo_spin: int = 0
        self._vbo_flags: int = 0
        self._tfo: int = 0  # Transform feedback object
        self._tbo: list[int] = [0, 0]  # Ping-pong transform feedback buffers
        self._quad_vbo: int = 0
        self._atlas_tex: int = 0
        self._particle_count = 0
        self._emitters: list[ParticleEmitterConfig] = []
        self._emission_accumulator = 0.0
        self._initialized = False

    def initialize(self, atlas_texture: int) -> bool:
        from .core import ShaderProgram
        from OpenGL import GL as gl

        self._atlas_tex = atlas_texture

        # Render shader
        self._render_shader = ShaderProgram(PARTICLE_VERTEX, PARTICLE_FRAGMENT)
        # Update shader (transform feedback)
        self._update_shader = ShaderProgram(PARTICLE_UPDATE_VERTEX, "")

        if not self._render_shader.compile():
            return False

        # For transform feedback, we need a different approach
        # Simplified: CPU-side simulation, GPU rendering
        self._create_buffers()
        self._initialized = True
        return True

    def _create_buffers(self) -> None:
        from OpenGL import GL as gl
        import array

        n = self.max_particles

        # Quad VBO (shared)
        quad_data = array.array('f', [
            -0.5, -0.5,  0.0, 0.0,
             0.5, -0.5,  1.0, 0.0,
            -0.5,  0.5,  0.0, 1.0,
             0.5,  0.5,  1.0, 1.0,
        ])
        self._quad_vbo = gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._quad_vbo)
        gl.glBufferData(gl.GL_ARRAY_BUFFER, quad_data.tobytes(), gl.GL_STATIC_DRAW)

        # Instance VBOs
        self._vbo_pos = gl.glGenBuffers(1)
        self._vbo_color = gl.glGenBuffers(1)
        self._vbo_size = gl.glGenBuffers(1)
        self._vbo_rot = gl.glGenBuffers(1)
        self._vbo_vel = gl.glGenBuffers(1)
        self._vbo_life = gl.glGenBuffers(1)
        self._vbo_max_life = gl.glGenBuffers(1)
        self._vbo_accel = gl.glGenBuffers(1)
        self._vbo_spin = gl.glGenBuffers(1)
        self._vbo_flags = gl.glGenBuffers(1)

        # Initialize with zeros
        zero3 = array.array('f', [0.0] * (n * 3))
        zero4 = array.array('f', [0.0] * (n * 4))
        zero1 = array.array('f', [0.0] * n)
        zero2 = array.array('f', [0.0] * (n * 2))
        zero1u = array.array('I', [0] * n)

        for vbo, data in [
            (self._vbo_pos, zero3), (self._vbo_color, zero4),
            (self._vbo_size, zero1), (self._vbo_rot, zero1),
            (self._vbo_vel, zero2), (self._vbo_life, zero1),
            (self._vbo_max_life, zero1), (self._vbo_accel, zero2),
            (self._vbo_spin, zero1), (self._vbo_flags, zero1u),
        ]:
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER, vbo)
            gl.glBufferData(gl.GL_ARRAY_BUFFER, data.tobytes(), gl.GL_DYNAMIC_DRAW)

        # VAO
        self._vao = gl.glGenVertexArrays(1)
        gl.glBindVertexArray(self._vao)

        # Quad attributes (divisor 0)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._quad_vbo)
        gl.glEnableVertexAttribArray(0)
        gl.glVertexAttribPointer(0, 2, gl.GL_FLOAT, False, 16, 0)
        gl.glEnableVertexAttribArray(1)
        gl.glVertexAttribPointer(1, 2, gl.GL_FLOAT, False, 16, 8)

        # Instance attributes (divisor 1)
        def setup_instanced(vbo, index, size, type_=gl.GL_FLOAT, stride=0, offset=0):
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER, vbo)
            gl.glEnableVertexAttribArray(index)
            gl.glVertexAttribPointer(index, size, type_, False, stride, offset)
            gl.glVertexAttribDivisor(index, 1)

        setup_instanced(self._vbo_pos, 2, 3)
        setup_instanced(self._vbo_color, 3, 4)
        setup_instanced(self._vbo_size, 4, 1)
        setup_instanced(self._vbo_rot, 5, 1)
        setup_instanced(self._vbo_vel, 6, 2)
        setup_instanced(self._vbo_life, 7, 1)

        gl.glBindVertexArray(0)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, 0)

    def add_emitter(self, config: ParticleEmitterConfig) -> int:
        self._emitters.append(config)
        return len(self._emitters) - 1

    def remove_emitter(self, index: int) -> bool:
        if 0 <= index < len(self._emitters):
            self._emitters.pop(index)
            return True
        return False

    def update(self, dt: float) -> None:
        """CPU-side particle simulation (simplified)."""
        import random
        from OpenGL import GL as gl
        import array

        if not self._initialized:
            return

        # Spawn new particles
        for emitter in self._emitters:
            self._emission_accumulator += emitter.rate * dt
            spawn_count = int(self._emission_accumulator)
            self._emission_accumulator -= spawn_count

            if spawn_count > 0 and self._particle_count + spawn_count <= self.max_particles:
                self._spawn_particles(emitter, spawn_count)

        # Update existing particles (read back, update, upload)
        # This is simplified - real implementation would use transform feedback
        self._simulate_particles(dt)

    def _spawn_particles(self, emitter: ParticleEmitterConfig, count: int) -> None:
        import random
        from OpenGL import GL as gl
        import array

        start = self._particle_count
        end = start + count

        # Generate particle data
        pos_data = array.array('f', [0.0] * (count * 3))
        color_data = array.array('f', [0.0] * (count * 4))
        size_data = array.array('f', [0.0] * count)
        rot_data = array.array('f', [0.0] * count)
        vel_data = array.array('f', [0.0] * (count * 2))
        life_data = array.array('f', [0.0] * count)
        max_life_data = array.array('f', [0.0] * count)
        accel_data = array.array('f', [0.0] * (count * 2))
        spin_data = array.array('f', [0.0] * count)
        flags_data = array.array('I', [1] * count)  # Alive

        for i in range(count):
            base = i * 3
            base2 = i * 2
            base4 = i * 4

            # Position
            pos_data[base] = emitter.position[0] + random.uniform(-emitter.position_var[0], emitter.position_var[0])
            pos_data[base + 1] = emitter.position[1] + random.uniform(-emitter.position_var[1], emitter.position_var[1])
            pos_data[base + 2] = 0.0

            # Color
            color_data[base4] = emitter.color[0] + random.uniform(-emitter.color_var[0], emitter.color_var[0])
            color_data[base4 + 1] = emitter.color[1] + random.uniform(-emitter.color_var[1], emitter.color_var[1])
            color_data[base4 + 2] = emitter.color[2] + random.uniform(-emitter.color_var[2], emitter.color_var[2])
            color_data[base4 + 3] = emitter.color[3] + random.uniform(-emitter.color_var[3], emitter.color_var[3])

            # Size
            size_data[i] = max(0.1, emitter.size + random.uniform(-emitter.size_var, emitter.size_var))

            # Rotation
            rot_data[i] = emitter.rotation + random.uniform(-emitter.rotation_var, emitter.rotation_var)

            # Velocity
            vel_data[base2] = emitter.velocity[0] + random.uniform(-emitter.velocity_var[0], emitter.velocity_var[0])
            vel_data[base2 + 1] = emitter.velocity[1] + random.uniform(-emitter.velocity_var[1], emitter.velocity_var[1])

            # Life
            life_data[i] = 0.0
            max_life_data[i] = max(0.01, emitter.life + random.uniform(-emitter.life_var, emitter.life_var))

            # Acceleration
            accel_data[base2] = emitter.gravity[0]
            accel_data[base2 + 1] = emitter.gravity[1]

            # Spin
            spin_data[i] = emitter.spin + random.uniform(-emitter.spin_var, emitter.spin_var)

        # Upload to buffers at offset
        self._upload_buffer_range(self._vbo_pos, start * 3, pos_data)
        self._upload_buffer_range(self._vbo_color, start * 4, color_data)
        self._upload_buffer_range(self._vbo_size, start, size_data)
        self._upload_buffer_range(self._vbo_rot, start, rot_data)
        self._upload_buffer_range(self._vbo_vel, start * 2, vel_data)
        self._upload_buffer_range(self._vbo_life, start, life_data)
        self._upload_buffer_range(self._vbo_max_life, start, max_life_data)
        self._upload_buffer_range(self._vbo_accel, start * 2, accel_data)
        self._upload_buffer_range(self._vbo_spin, start, spin_data)
        self._upload_buffer_range(self._vbo_flags, start, flags_data)

        self._particle_count = end

    def _upload_buffer_range(self, vbo: int, offset: int, data: array.array) -> None:
        from OpenGL import GL as gl
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, vbo)
        gl.glBufferSubData(gl.GL_ARRAY_BUFFER, offset * data.itemsize, data.tobytes())

    def _simulate_particles(self, dt: float) -> None:
        """Read back, simulate, upload. Slow but works without transform feedback."""
        from OpenGL import GL as gl
        import array

        if self._particle_count == 0:
            return

        # Read back data
        n = self._particle_count
        pos_data = array.array('f', [0.0] * (n * 3))
        vel_data = array.array('f', [0.0] * (n * 2))
        life_data = array.array('f', [0.0] * n)
        max_life_data = array.array('f', [0.0] * n)
        rot_data = array.array('f', [0.0] * n)
        spin_data = array.array('f', [0.0] * n)
        flags_data = array.array('I', [0] * n)
        accel_data = array.array('f', [0.0] * (n * 2))

        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_pos)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, pos_data.tobytes(), pos_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_vel)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, vel_data.tobytes(), vel_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_life)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, life_data.tobytes(), life_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_max_life)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, max_life_data.tobytes(), max_life_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_rot)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, rot_data.tobytes(), rot_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_spin)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, spin_data.tobytes(), spin_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_flags)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, flags_data.tobytes(), flags_data)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self._vbo_accel)
        gl.glGetBufferSubData(gl.GL_ARRAY_BUFFER, 0, accel_data.tobytes(), accel_data)

        # Simulate
        alive_count = 0
        for i in range(n):
            if flags_data[i] == 0:
                continue

            base = i * 3
            base2 = i * 2

            # Physics
            vel_data[base2] += accel_data[base2] * dt
            vel_data[base2 + 1] += accel_data[base2 + 1] * dt
            vel_data[base2] *= (1.0 - 0.1 * dt)  # drag
            vel_data[base2 + 1] *= (1.0 - 0.1 * dt)

            pos_data[base] += vel_data[base2] * dt
            pos_data[base + 1] += vel_data[base2 + 1] * dt

            life_data[i] += dt
            if life_data[i] >= max_life_data[i]:
                flags_data[i] = 0
                continue

            rot_data[i] += spin_data[i] * dt
            alive_count += 1

        # Compact dead particles (simple swap with last alive)
        write_idx = 0
        for read_idx in range(n):
            if flags_data[read_idx] == 0:
                continue
            if read_idx != write_idx:
                # Swap all attributes
                for buf, data, stride in [
                    (self._vbo_pos, pos_data, 3),
                    (self._vbo_vel, vel_data, 2),
                    (self._vbo_life, life_data, 1),
                    (self._vbo_max_life, max_life_data, 1),
                    (self._vbo_rot, rot_data, 1),
                    (self._vbo_spin, spin_data, 1),
                    (self._vbo_flags, flags_data, 1),
                    (self._vbo_accel, accel_data, 2),
                ]:
                    src = read_idx * stride
                    dst = write_idx * stride
                    for s in range(stride):
                        data[dst + s] = data[src + s]
            write_idx += 1

        self._particle_count = alive_count

        # Upload updated data
        self._upload_buffer_range(self._vbo_pos, 0, pos_data[:alive_count * 3])
        self._upload_buffer_range(self._vbo_vel, 0, vel_data[:alive_count * 2])
        self._upload_buffer_range(self._vbo_life, 0, life_data[:alive_count])
        self._upload_buffer_range(self._vbo_rot, 0, rot_data[:alive_count])
        self._upload_buffer_range(self._vbo_spin, 0, spin_data[:alive_count])
        self._upload_buffer_range(self._vbo_flags, 0, flags_data[:alive_count])

    def render(self, projection: list[float], screen_size: tuple[int, int],
               time: float = 0.0) -> None:
        if not self._initialized or self._particle_count == 0:
            return

        from OpenGL import GL as gl

        self._render_shader.use()
        self._render_shader.set_uniform("u_projection", projection)
        self._render_shader.set_uniform("u_screen_size", screen_size)
        self._render_shader.set_uniform("u_time", time)
        self._render_shader.set_uniform("u_stretch_factor", 0.01)
        self._render_shader.set_uniform("u_atlas_rows", 1)
        self._render_shader.set_uniform("u_atlas_cols", 1)
        self._render_shader.set_uniform("u_softness", 0.1)

        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, self._atlas_tex)
        self._render_shader.set_uniform("u_atlas", 0)

        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        gl.glDisable(gl.GL_DEPTH_TEST)

        gl.glBindVertexArray(self._vao)
        gl.glDrawArraysInstanced(gl.GL_TRIANGLE_STRIP, 0, 4, self._particle_count)
        gl.glBindVertexArray(0)

        gl.glEnable(gl.GL_DEPTH_TEST)

    def dispose(self) -> None:
        from OpenGL import GL as gl
        if self._render_shader:
            self._render_shader.dispose()
        if self._update_shader:
            self._update_shader.dispose()
        for vbo in [self._vbo_pos, self._vbo_color, self._vbo_size, self._vbo_rot,
                    self._vbo_vel, self._vbo_life, self._vbo_max_life, self._vbo_accel,
                    self._vbo_spin, self._vbo_flags, self._quad_vbo]:
            if vbo:
                gl.glDeleteBuffers(1, [vbo])
        if self._vao:
            gl.glDeleteVertexArrays(1, [self._vao])
        if self._tfo:
            gl.glDeleteTransformFeedbacks(1, [self._tfo])
        for tbo in self._tbo:
            if tbo:
                gl.glDeleteBuffers(1, [tbo])


def create_particle_shader() -> ShaderProgram:
    from .core import ShaderProgram
    return ShaderProgram(PARTICLE_VERTEX, PARTICLE_FRAGMENT)