"""Shader Submodules — F5: Lighting, Parallax, Effects, Particles, Core.

Export all shader systems for easy importing:
    from src.shaders import (
        LightingSystem, PointLight,
        ParallaxSystem, ParallaxLayer,
        EffectChain, BloomConfig, CRTConfig, VignetteConfig, ColorGradingConfig,
        ParticleSystem, ParticleEmitterConfig,
        ShaderProgram, ShaderRegistry, get_registry,
    )
"""

# Core infrastructure
from .core import (
    ShaderProgram,
    ShaderRegistry,
    UniformSpec,
    get_registry,
    create_shader,
)

# Lighting
from .lighting import (
    PointLight,
    LightingSystem,
    create_light_shader,
)

# Parallax
from .parallax import (
    ParallaxLayer,
    ParallaxSystem,
    create_parallax_shader,
    create_parallax_composite_shader,
)

# Post-process Effects
from .effects import (
    EffectType,
    EffectConfig,
    BloomConfig,
    CRTConfig,
    VignetteConfig,
    ColorGradingConfig,
    EffectChain,
)

# Particles
from .particles import (
    ParticleEmitterConfig,
    ParticleSystem,
    create_particle_shader,
)

__all__ = [
    # Core
    "ShaderProgram",
    "ShaderRegistry",
    "UniformSpec",
    "get_registry",
    "create_shader",

    # Lighting
    "PointLight",
    "LightingSystem",
    "create_light_shader",

    # Parallax
    "ParallaxLayer",
    "ParallaxSystem",
    "create_parallax_shader",
    "create_parallax_composite_shader",

    # Effects
    "EffectType",
    "EffectConfig",
    "BloomConfig",
    "CRTConfig",
    "VignetteConfig",
    "ColorGradingConfig",
    "EffectChain",

    # Particles
    "ParticleEmitterConfig",
    "ParticleSystem",
    "create_particle_shader",
]