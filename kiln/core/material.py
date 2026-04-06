"""PBR material definitions aligned with glTF 2.0 metallic-roughness model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Color:
    """sRGB color with alpha. Values in [0, 1]."""

    r: float = 0.8
    g: float = 0.8
    b: float = 0.8
    a: float = 1.0

    def to_tuple(self) -> tuple[float, float, float, float]:
        return (self.r, self.g, self.b, self.a)

    def to_rgb(self) -> tuple[float, float, float]:
        return (self.r, self.g, self.b)


@dataclass(frozen=True)
class TextureRef:
    """Reference to a texture file. Path is relative to the asset definition."""

    path: str
    tiling: tuple[float, float] = (1.0, 1.0)
    offset: tuple[float, float] = (0.0, 0.0)


@dataclass(frozen=True)
class PBRMaterial:
    """PBR material definition mapping 1:1 to glTF 2.0 metallic-roughness.

    Colors are specified in sRGB space. Backends are responsible for
    converting to linear space if their rendering pipeline requires it.
    """

    name: str
    base_color: Color = Color()
    base_color_texture: Optional[TextureRef] = None
    metallic: float = 0.0
    roughness: float = 0.5
    metallic_roughness_texture: Optional[TextureRef] = None  # G=roughness, B=metallic
    normal_texture: Optional[TextureRef] = None
    normal_scale: float = 1.0
    emissive_color: Color = Color(0.0, 0.0, 0.0)
    emissive_texture: Optional[TextureRef] = None
    occlusion_texture: Optional[TextureRef] = None
    alpha_mode: str = "OPAQUE"  # OPAQUE | MASK | BLEND
    alpha_cutoff: float = 0.5
