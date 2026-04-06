"""High-level builder API for defining assets."""

from __future__ import annotations

from typing import Optional

from kiln.core.material import PBRMaterial
from kiln.core.primitives import Primitive
from kiln.core.transform import Transform3D
from kiln.core.tree import Asset, AssetNode


def asset(name: str) -> Asset:
    """Create a new asset with an empty root node."""
    return Asset(name=name, root=AssetNode(name=name))


def node(
    name: str,
    primitive: Optional[Primitive] = None,
    material: Optional[PBRMaterial] = None,
    transform: Optional[Transform3D] = None,
    children: Optional[list[AssetNode]] = None,
) -> AssetNode:
    """Create an asset node."""
    return AssetNode(
        name=name,
        primitive=primitive,
        material=material,
        transform=transform or Transform3D(),
        children=children or [],
    )
