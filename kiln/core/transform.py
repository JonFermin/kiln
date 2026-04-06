"""3D transform types: Vec3 and Transform3D with matrix math."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Vec3:
    """Immutable 3D vector."""

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def to_array(self) -> np.ndarray:
        return np.array([self.x, self.y, self.z], dtype=np.float32)

    def __add__(self, other: Vec3) -> Vec3:
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __mul__(self, scalar: float) -> Vec3:
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)

    def __neg__(self) -> Vec3:
        return Vec3(-self.x, -self.y, -self.z)


@dataclass(frozen=True)
class Transform3D:
    """Immutable 3D transform: position, rotation (Euler XYZ degrees), scale."""

    position: Vec3 = Vec3()
    rotation: Vec3 = Vec3()  # Euler XYZ in degrees
    scale: Vec3 = Vec3(1.0, 1.0, 1.0)

    def to_matrix(self) -> np.ndarray:
        """Build a 4x4 TRS transformation matrix (Translation * Rotation * Scale)."""
        # Scale matrix
        s = np.diag([self.scale.x, self.scale.y, self.scale.z, 1.0]).astype(np.float64)

        # Rotation matrices (XYZ order)
        rx = math.radians(self.rotation.x)
        ry = math.radians(self.rotation.y)
        rz = math.radians(self.rotation.z)

        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)

        rot_x = np.array([
            [1, 0, 0, 0],
            [0, cx, -sx, 0],
            [0, sx, cx, 0],
            [0, 0, 0, 1],
        ], dtype=np.float64)

        rot_y = np.array([
            [cy, 0, sy, 0],
            [0, 1, 0, 0],
            [-sy, 0, cy, 0],
            [0, 0, 0, 1],
        ], dtype=np.float64)

        rot_z = np.array([
            [cz, -sz, 0, 0],
            [sz, cz, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
        ], dtype=np.float64)

        r = rot_z @ rot_y @ rot_x

        # Translation matrix
        t = np.eye(4, dtype=np.float64)
        t[0, 3] = self.position.x
        t[1, 3] = self.position.y
        t[2, 3] = self.position.z

        return t @ r @ s
