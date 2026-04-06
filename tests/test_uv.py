"""Tests for UV projection methods."""

import math

import numpy as np
import pytest

from kiln.core.uv import UVMethod, UVProjection


def _unit_cube_verts_and_normals():
    """Simple cube vertices and normals for testing."""
    # 8 corners of a unit cube centered at origin
    verts = np.array([
        [-0.5, -0.5, -0.5],
        [0.5, -0.5, -0.5],
        [0.5, 0.5, -0.5],
        [-0.5, 0.5, -0.5],
        [-0.5, -0.5, 0.5],
        [0.5, -0.5, 0.5],
        [0.5, 0.5, 0.5],
        [-0.5, 0.5, 0.5],
    ], dtype=np.float32)
    # Normals pointing outward from center
    normals = verts / np.linalg.norm(verts, axis=1, keepdims=True)
    return verts, normals


class TestPlanarProjection:
    def test_planar_y_gives_xz(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.PLANAR_Y)
        uvs = proj.project(verts, normals)
        assert uvs.shape == (8, 2)
        # UVs should be in [0, 1]
        assert uvs.min() >= -1e-6
        assert uvs.max() <= 1.0 + 1e-6

    def test_planar_z_gives_xy(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.PLANAR_Z)
        uvs = proj.project(verts, normals)
        assert uvs.shape == (8, 2)
        assert uvs.min() >= -1e-6
        assert uvs.max() <= 1.0 + 1e-6

    def test_planar_x_gives_yz(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.PLANAR_X)
        uvs = proj.project(verts, normals)
        assert uvs.shape == (8, 2)


class TestCylindricalProjection:
    def test_output_shape(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.CYLINDRICAL)
        uvs = proj.project(verts, normals)
        assert uvs.shape == (8, 2)

    def test_u_wraps_around(self):
        # Vertices at known angles
        verts = np.array([
            [0, 0, 1],   # angle = 0
            [1, 0, 0],   # angle = pi/2
            [0, 0, -1],  # angle = pi
            [-1, 0, 0],  # angle = 3pi/2
        ], dtype=np.float32)
        normals = verts / np.linalg.norm(verts, axis=1, keepdims=True)
        proj = UVProjection(method=UVMethod.CYLINDRICAL)
        uvs = proj.project(verts, normals)
        # U values should increase with angle
        assert uvs[0, 0] == pytest.approx(0.5, abs=1e-5)  # angle=0 -> u=0.5
        assert uvs[1, 0] == pytest.approx(0.75, abs=1e-5)  # angle=pi/2 -> u=0.75


class TestSphericalProjection:
    def test_output_shape(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.SPHERICAL)
        uvs = proj.project(verts, normals)
        assert uvs.shape == (8, 2)

    def test_poles(self):
        verts = np.array([
            [0, 1, 0],   # top pole
            [0, -1, 0],  # bottom pole
        ], dtype=np.float32)
        normals = np.array([[0, 1, 0], [0, -1, 0]], dtype=np.float32)
        proj = UVProjection(method=UVMethod.SPHERICAL)
        uvs = proj.project(verts, normals)
        assert uvs[0, 1] == pytest.approx(1.0, abs=1e-5)  # top -> v=1
        assert uvs[1, 1] == pytest.approx(0.0, abs=1e-5)  # bottom -> v=0


class TestBoxProjection:
    def test_output_shape(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.BOX)
        uvs = proj.project(verts, normals)
        assert uvs.shape == (8, 2)

    def test_uvs_in_range(self):
        verts, normals = _unit_cube_verts_and_normals()
        proj = UVProjection(method=UVMethod.BOX)
        uvs = proj.project(verts, normals)
        assert uvs.min() >= -1e-6
        assert uvs.max() <= 1.0 + 1e-6


class TestUVTransform:
    def test_scale(self):
        verts = np.array([[0, 0, 0], [1, 0, 1]], dtype=np.float32)
        normals = np.array([[0, 1, 0], [0, 1, 0]], dtype=np.float32)
        proj = UVProjection(method=UVMethod.PLANAR_Y, scale=(2.0, 3.0))
        uvs = proj.project(verts, normals)
        # After normalization to [0,1], scale should multiply
        assert uvs[:, 0].max() <= 2.0 + 1e-6
        assert uvs[:, 1].max() <= 3.0 + 1e-6

    def test_offset(self):
        verts = np.array([[0, 0, 0], [1, 0, 1]], dtype=np.float32)
        normals = np.array([[0, 1, 0], [0, 1, 0]], dtype=np.float32)
        proj = UVProjection(method=UVMethod.PLANAR_Y, offset=(0.5, 0.5))
        uvs = proj.project(verts, normals)
        assert uvs[:, 0].min() >= 0.5 - 1e-6
        assert uvs[:, 1].min() >= 0.5 - 1e-6
