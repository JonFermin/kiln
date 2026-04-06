"""MeshData: the concrete mesh output from resolving a primitive."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MeshData:
    """Resolved mesh geometry ready for backend consumption or export.

    All arrays use consistent indexing: vertices, normals, and uvs share
    the same vertex indices. Indices are triangle indices into those arrays.
    """

    vertices: np.ndarray  # (N, 3) float32
    normals: np.ndarray  # (N, 3) float32
    uvs: np.ndarray  # (N, 2) float32
    indices: np.ndarray  # (M, 3) uint32 - triangle face indices

    def vertex_count(self) -> int:
        return len(self.vertices)

    def triangle_count(self) -> int:
        return len(self.indices)

    def transform(self, matrix: np.ndarray) -> MeshData:
        """Return a new MeshData with vertices and normals transformed by a 4x4 matrix."""
        # Transform vertices (position)
        ones = np.ones((len(self.vertices), 1), dtype=np.float64)
        verts_h = np.hstack([self.vertices.astype(np.float64), ones])
        transformed_verts = (matrix @ verts_h.T).T[:, :3]

        # Transform normals (direction only, use inverse-transpose of upper-left 3x3)
        normal_matrix = np.linalg.inv(matrix[:3, :3]).T
        transformed_normals = (normal_matrix @ self.normals.astype(np.float64).T).T
        # Re-normalize
        lengths = np.linalg.norm(transformed_normals, axis=1, keepdims=True)
        lengths = np.maximum(lengths, 1e-10)
        transformed_normals = transformed_normals / lengths

        return MeshData(
            vertices=transformed_verts.astype(np.float32),
            normals=transformed_normals.astype(np.float32),
            uvs=self.uvs.copy(),
            indices=self.indices.copy(),
        )
