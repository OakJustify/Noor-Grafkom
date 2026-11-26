"""Core Shader Infrastructure — F5: Shader program, uniforms, base classes.

Provides:
- ShaderProgram: compile, link, uniform management
- UniformSpec: typed uniform descriptors
- ShaderRegistry: central shader management
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from OpenGL import GL as gl
else:
    gl = None  # type: ignore


@dataclass
class UniformSpec:
    """Uniform type specification for validation."""
    name: str
    type_: str  # 'float', 'vec2', 'vec3', 'vec4', 'mat3', 'mat4', 'int', 'sampler2D'
    count: int = 1


class ShaderProgram:
    """OpenGL shader program with uniform caching."""

    def __init__(self, vertex_src: str, fragment_src: str):
        self.vertex_src = vertex_src
        self.fragment_src = fragment_src
        self._program: int = 0
        self._uniform_cache: dict[str, int] = {}
        self._compiled = False

    def compile(self) -> bool:
        """Compile and link shader program."""
        from OpenGL import GL as gl

        if self._compiled:
            return True

        vert = self._compile_shader(gl.GL_VERTEX_SHADER, self.vertex_src)
        frag = self._compile_shader(gl.GL_FRAGMENT_SHADER, self.fragment_src)

        if not vert or not frag:
            return False

        self._program = gl.glCreateProgram()
        gl.glAttachShader(self._program, vert)
        gl.glAttachShader(self._program, frag)
        gl.glLinkProgram(self._program)

        # Check link status
        success = gl.glGetProgramiv(self._program, gl.GL_LINK_STATUS)
        if not success:
            log = gl.glGetProgramInfoLog(self._program).decode()
            print(f"Shader link error: {log}")
            gl.glDeleteProgram(self._program)
            self._program = 0
            return False

        # Cache uniform locations
        num_uniforms = gl.glGetProgramiv(self._program, gl.GL_ACTIVE_UNIFORMS)
        for i in range(num_uniforms):
            name, size, type_ = gl.glGetActiveUniform(self._program, i)
            name = name.decode()
            # Handle arrays: strip [0]
            if '[' in name:
                base = name.split('[')[0]
                self._uniform_cache[base] = gl.glGetUniformLocation(self._program, base)
            else:
                self._uniform_cache[name] = gl.glGetUniformLocation(self._program, name)

        gl.glDeleteShader(vert)
        gl.glDeleteShader(frag)
        self._compiled = True
        return True

    def _compile_shader(self, type_: int, src: str) -> int:
        from OpenGL import GL as gl
        shader = gl.glCreateShader(type_)
        gl.glShaderSource(shader, src)
        gl.glCompileShader(shader)
        success = gl.glGetShaderiv(shader, gl.GL_COMPILE_STATUS)
        if not success:
            log = gl.glGetShaderInfoLog(shader).decode()
            print(f"Shader compile error ({type_}): {log}")
            gl.glDeleteShader(shader)
            return 0
        return shader

    def use(self) -> None:
        """Bind this program."""
        from OpenGL import GL as gl
        if self._compiled:
            gl.glUseProgram(self._program)

    def set_uniform(self, name: str, value: Any) -> bool:
        """Set uniform by name with automatic type dispatch."""
        from OpenGL import GL as gl

        if not self._compiled:
            return False

        loc = self._uniform_cache.get(name)
        if loc == -1 or loc is None:
            return False

        gl.glUseProgram(self._program)

        # Dispatch by type
        if isinstance(value, (int, bool)):
            gl.glUniform1i(loc, int(value))
        elif isinstance(value, float):
            gl.glUniform1f(loc, value)
        elif isinstance(value, (tuple, list)):
            n = len(value)
            if n == 2:
                gl.glUniform2f(loc, *value)
            elif n == 3:
                gl.glUniform3f(loc, *value)
            elif n == 4:
                gl.glUniform4f(loc, *value)
            elif n == 9:  # mat3
                gl.glUniformMatrix3fv(loc, 1, False, value)
            elif n == 16:  # mat4
                gl.glUniformMatrix4fv(loc, 1, False, value)
            else:
                return False
        else:
            return False

        return True

    def get_uniform_location(self, name: str) -> int:
        return self._uniform_cache.get(name, -1)

    def dispose(self) -> None:
        from OpenGL import GL as gl
        if self._program:
            gl.glDeleteProgram(self._program)
            self._program = 0
        self._uniform_cache.clear()
        self._compiled = False

    @property
    def program_id(self) -> int:
        return self._program

    @property
    def is_compiled(self) -> bool:
        return self._compiled


class ShaderRegistry:
    """Central registry for shader programs."""

    def __init__(self):
        self._shaders: dict[str, ShaderProgram] = {}

    def register(self, name: str, shader: ShaderProgram) -> bool:
        if name in self._shaders:
            return False
        self._shaders[name] = shader
        return True

    def get(self, name: str) -> ShaderProgram | None:
        return self._shaders.get(name)

    def compile_all(self) -> bool:
        ok = True
        for name, shader in self._shaders.items():
            if not shader.compile():
                print(f"Failed to compile shader: {name}")
                ok = False
        return ok

    def dispose_all(self) -> None:
        for shader in self._shaders.values():
            shader.dispose()
        self._shaders.clear()


# Global registry instance
_shader_registry = ShaderRegistry()


def get_registry() -> ShaderRegistry:
    return _shader_registry


def create_shader(vertex_src: str, fragment_src: str) -> ShaderProgram:
    return ShaderProgram(vertex_src, fragment_src)