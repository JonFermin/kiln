"""Kiln core: the shared asset model."""

from kiln.core.builder import asset, node
from kiln.core.export.gltf import export_glb
from kiln.core.material import Color, PBRMaterial, TextureRef
from kiln.core.mesh import MeshData
from kiln.core.primitives import Box, Cylinder, Plane, Primitive, Sphere, Wedge, generate
from kiln.core.transform import Transform3D, Vec3
from kiln.core.tree import Asset, AssetNode, ResolvedMesh, resolve
from kiln.core.uv import UVMethod, UVProjection

__all__ = [
    "Asset",
    "AssetNode",
    "Box",
    "Color",
    "Cylinder",
    "MeshData",
    "PBRMaterial",
    "Plane",
    "Primitive",
    "ResolvedMesh",
    "Sphere",
    "TextureRef",
    "Transform3D",
    "UVMethod",
    "UVProjection",
    "Vec3",
    "Wedge",
    "asset",
    "export_glb",
    "generate",
    "node",
    "resolve",
]
