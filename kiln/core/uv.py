"""UV projection strategies for mapping 2D texture coordinates onto 3D geometry."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

import numpy as np


class UVMethod(Enum):
    """Supported UV projection methods."""

    PLANAR_X = "planar_x"  # Project onto YZ plane
    PLANAR_Y = "planar_y"  # Project onto XZ plane
    PLANAR_Z = "planar_z"  # Project onto XY plane
    CYLINDRICAL = "cylindrical"  # Wrap around Y axis
    SPHERICAL = "spherical"  # Spherical coordinates
    BOX = "box"  # Best-axis per face


@dataclass(frozen=True)
class UVProjection:
    """UV projection configuration attached to a primitive."""

    method: UVMethod
    scale: tuple[float, float] = (1.0, 1.0)
    offset: tuple[float, float] = (0.0, 0.0)
    rotation: float = 0.0  # degrees

    def project(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Compute UV coordinates from vertex positions and normals.

        Args:
            vertices: (N, 3) array of vertex positions.
            normals: (N, 3) array of vertex normals (used for box projection).

        Returns:
            (N, 2) array of UV coordinates.
        """
        method_map = {
            UVMethod.PLANAR_X: self._planar_x,
            UVMethod.PLANAR_Y: self._planar_y,
            UVMethod.PLANAR_Z: self._planar_z,
            UVMethod.CYLINDRICAL: self._cylindrical,
            UVMethod.SPHERICAL: self._spherical,
            UVMethod.BOX: self._box,
        }
        raw_uvs = method_map[self.method](vertices, normals)
        return self._apply_transform(raw_uvs)

    def _apply_transform(self, uvs: np.ndarray) -> np.ndarray:
        """Apply scale, rotation, and offset to UV coordinates."""
        if self.rotation != 0.0:
            angle = math.radians(self.rotation)
            cos_a, sin_a = math.cos(angle), math.sin(angle)
            centered = uvs - 0.5
            rotated = np.column_stack([
                centered[:, 0] * cos_a - centered[:, 1] * sin_a,
                centered[:, 0] * sin_a + centered[:, 1] * cos_a,
            ])
            uvs = rotated + 0.5

        uvs[:, 0] = uvs[:, 0] * self.scale[0] + self.offset[0]
        uvs[:, 1] = uvs[:, 1] * self.scale[1] + self.offset[1]
        return uvs

    def _planar_x(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Project onto YZ plane (looking along X axis)."""
        return _normalize_to_01(vertices[:, [1, 2]])

    def _planar_y(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Project onto XZ plane (looking along Y axis)."""
        return _normalize_to_01(vertices[:, [0, 2]])

    def _planar_z(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Project onto XY plane (looking along Z axis)."""
        return _normalize_to_01(vertices[:, [0, 1]])

    def _cylindrical(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Cylindrical projection around Y axis. U = angle, V = height."""
        x, y, z = vertices[:, 0], vertices[:, 1], vertices[:, 2]
        u = (np.arctan2(x, z) / (2.0 * math.pi)) + 0.5
        v = _normalize_range(y)
        return np.column_stack([u, v])

    def _spherical(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Spherical projection. U = longitude, V = latitude."""
        x, y, z = vertices[:, 0], vertices[:, 1], vertices[:, 2]
        length = np.sqrt(x**2 + y**2 + z**2)
        length = np.maximum(length, 1e-10)
        u = (np.arctan2(x, z) / (2.0 * math.pi)) + 0.5
        v = np.arcsin(np.clip(y / length, -1.0, 1.0)) / math.pi + 0.5
        return np.column_stack([u, v])

    def _box(self, vertices: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Box projection: choose best planar axis per vertex based on normal.

        Deterministic tie-breaking: X > Y > Z priority.
        """
        abs_normals = np.abs(normals)
        uvs = np.zeros((len(vertices), 2), dtype=np.float64)

        # Determine dominant axis per vertex
        max_axis = np.argmax(abs_normals, axis=1)

        # X-dominant: project onto YZ
        mask = max_axis == 0
        if np.any(mask):
            uvs[mask] = _normalize_to_01(vertices[mask][:, [1, 2]])

        # Y-dominant: project onto XZ
        mask = max_axis == 1
        if np.any(mask):
            uvs[mask] = _normalize_to_01(vertices[mask][:, [0, 2]])

        # Z-dominant: project onto XY
        mask = max_axis == 2
        if np.any(mask):
            uvs[mask] = _normalize_to_01(vertices[mask][:, [0, 1]])

        return uvs


def _normalize_to_01(coords: np.ndarray) -> np.ndarray:
    """Normalize 2D coordinates to [0, 1] range based on min/max."""
    if len(coords) == 0:
        return coords
    result = np.copy(coords).astype(np.float64)
    for i in range(2):
        col = result[:, i]
        cmin, cmax = col.min(), col.max()
        span = cmax - cmin
        if span > 1e-10:
            result[:, i] = (col - cmin) / span
        else:
            result[:, i] = 0.5
    return result


def _normalize_range(values: np.ndarray) -> np.ndarray:
    """Normalize 1D array to [0, 1]."""
    vmin, vmax = values.min(), values.max()
    span = vmax - vmin
    if span > 1e-10:
        return (values - vmin) / span
    return np.full_like(values, 0.5)
