"""Asset tree: the scene graph for parametric assets."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from kiln.core.material import PBRMaterial
from kiln.core.mesh import MeshData
from kiln.core.primitives import Primitive, generate
from kiln.core.transform import Transform3D


@dataclass
class AssetNode:
    """A node in the asset tree.

    Leaf nodes have a primitive and material. Internal nodes are groups/transforms.
    """

    name: str
    primitive: Optional[Primitive] = None
    material: Optional[PBRMaterial] = None
    transform: Transform3D = field(default_factory=Transform3D)
    children: list[AssetNode] = field(default_factory=list)

    def add(self, child: AssetNode) -> AssetNode:
        """Add a child node. Returns self for chaining."""
        self.children.append(child)
        return self


@dataclass
class Asset:
    """Top-level asset definition."""

    name: str
    root: AssetNode
    metadata: dict = field(default_factory=dict)


@dataclass
class ResolvedMesh:
    """A resolved leaf: mesh data in world space paired with its material."""

    name: str
    mesh: MeshData
    material: Optional[PBRMaterial]


def resolve(asset: Asset) -> list[ResolvedMesh]:
    """Walk the asset tree and resolve each leaf primitive into world-space mesh data."""
    results: list[ResolvedMesh] = []
    _resolve_node(asset.root, np.eye(4, dtype=np.float64), results)
    return results


def _resolve_node(
    node: AssetNode,
    parent_matrix: np.ndarray,
    results: list[ResolvedMesh],
) -> None:
    world_matrix = parent_matrix @ node.transform.to_matrix()

    if node.primitive is not None:
        mesh = generate(node.primitive)
        transformed = mesh.transform(world_matrix)
        results.append(ResolvedMesh(
            name=node.name,
            mesh=transformed,
            material=node.material,
        ))

    for child in node.children:
        _resolve_node(child, world_matrix, results)
